"""Verificações independentes sobre os arquivos salvos e a inferência em CPU."""
import hashlib
import numpy as np
import pandas as pd
import torch
from PIL import Image
from sklearn.neighbors import BallTree
from comum import BRUTOS, CONFIG, MANIFESTO, RAIZ, RESULTADOS, ler, sha
from inferencia import carregar, prever
from redes import cores, tensor
from treino import lote
from avaliacao import escores


def test_origem_e_particoes():
    m = pd.read_csv(MANIFESTO)
    assert len(m)==1600 and sha(MANIFESTO)==ler(RESULTADOS/"selecao.json")["sha256_manifesto"]
    for col in ["point_id", "sample_id", "image_path", "image_hash"]:
        assert m[col].is_unique
    pontos = pd.read_csv(BRUTOS/"points.csv").set_index("PointId")
    imgs = pd.read_csv(BRUTOS/"imgs.csv")
    assert set(m.point_id) == set(pontos.index) == set(imgs.PointId)
    # Ordenação numérica independente de pd.to_datetime/idxmax da preparação.
    finais = imgs.sort_values(["Year","Month","Day"]).groupby("PointId").last()
    for r in m.itertuples():
        o = finais.loc[r.point_id]
        assert r.date == f"{o.Year:04d}-{o.Month:02d}-{o.Day:02d}"
        assert r.sample_id == f"{r.point_id:05d}-{o.Day:02d}-{o.Month:02d}-{o.Year:04d}"
        assert r.image_path == f"dados/brutos/Snaps/{r.sample_id}.png"
        assert r.original_class == pontos.loc[r.point_id,"Class"]
        assert r.label == {0:0,2:1}[r.original_class]
        with Image.open(RAIZ/r.image_path) as img:
            assert img.mode=="RGB" and img.size==(20,20)
            assert hashlib.sha256(img.tobytes()).hexdigest()==r.image_hash
    assert m.groupby("spatial_group_id").split.nunique().max()==1
    assert set(m.split)=={"treino","validacao","teste"}
    assert (pd.crosstab(m.split,m.label)>0).all().all()
    xy=np.radians(m[["latitude","longitude"]].to_numpy())
    vizinhos=BallTree(xy,metric="haversine").query_radius(xy,r=1/6371.0088)
    grupos=m.spatial_group_id.to_numpy()
    for i, ids in enumerate(vizinhos):
        assert (grupos[ids]==grupos[i]).all()


def test_selecao_pesos_e_rgb():
    cfg=ler(CONFIG)
    sel=ler(RESULTADOS/"selecao.json")
    from auditoria import verificar_vinculos
    from treino import arquivo
    assert verificar_vinculos()==sel
    f=sel["f1_macro_validacao"]
    assert sel["principal"] == max("BCD",key=f.get)
    assert sel["teste"] == ["A",max("BC",key=f.get),"D"]
    df=pd.read_csv(MANIFESTO).query("split=='validacao'")
    rgb=lote(df)
    mudado=df.assign(label=1-df.label, point_id=0, latitude=0, longitude=0, date="2000-01-01")
    np.testing.assert_array_equal(rgb,lote(mudado))
    cor=cores(rgb,16)
    assert cor.shape==(len(df),54)
    np.testing.assert_allclose(cor[:,:48].reshape(-1,3,16).sum(2),1)
    x=tensor(rgb,cfg["preprocessamento"])
    assert x.shape==(len(df),3,20,20)
    np.testing.assert_allclose(x.numpy(),rgb.transpose(0,3,1,2)/255,atol=1e-7)
    for i in "ABCD":
        original=pd.read_csv(RESULTADOS/f"validacao_{i}.csv")
        depois=escores(i,rgb)
        np.testing.assert_allclose(depois,original[["score_0","score_1"]],atol=1e-6,rtol=1e-5)
        if i!="A":
            hist=pd.read_csv(RESULTADOS/f"historico_{i}.csv")
            melhor=hist.sort_values(["f1_macro","perda_validacao","epoca"],ascending=[False,True,True]).iloc[0]
            meta=ler(RESULTADOS/f"{i}.json")
            ck=torch.load(arquivo(i),map_location="cpu",weights_only=True)
            assert ck["config"]==cfg and ck["entradas"]==meta["entradas"] and ck["modelo"]==i
            assert sum(p.numel() for p in ck["pesos"].values())==meta["parametros"]
            assert melhor.epoca==meta["melhor_epoca"]==ck["epoca"]
            assert np.isclose(melhor.perda_validacao,ck["perda_val"])
            assert np.isclose(melhor.f1_macro,ck["f1_macro_val"])
            assert abs(melhor.f1_macro-f[i])<1e-12


def test_metricas_das_previsoes():
    met=pd.read_csv(RESULTADOS/"metricas.csv")
    m=pd.read_csv(MANIFESTO)
    teste=pd.read_csv(RESULTADOS/"teste.csv")
    sel=ler(RESULTADOS/"selecao.json")
    assert sha(RESULTADOS/"teste.csv")==ler(RESULTADOS/"avaliacao.json")["previsoes"]
    assert list(teste.modelo.unique())==sel["teste"]
    assert len(met)==7
    assert not met.duplicated(["split","modelo"]).any()
    assert set(met.query('split=="validacao"').modelo)==set("ABCD")
    assert set(met.query('split=="teste"').modelo)==set(sel["teste"])
    # O artigo lê os CSVs separados, o relatório lê JSON e os slides usam a tabela conjunta.
    for parte, itens in [("teste", ler(RESULTADOS/"avaliacao.json")["resultados"]),
                         ("validacao", ler(RESULTADOS/"metricas_validacao.json"))]:
        combinado=met[met.split==parte].reset_index(drop=True)
        for fonte in (pd.DataFrame(itens), pd.read_csv(RESULTADOS/f"metricas_{parte}.csv")):
            pd.testing.assert_frame_equal(combinado, fonte, check_dtype=False, rtol=1e-12, atol=1e-12)
    rgb_teste=lote(m[m.split=="teste"])
    for r in met.itertuples():
        df=teste[teste.modelo==r.modelo] if r.split=="teste" else pd.read_csv(RESULTADOS/f"validacao_{r.modelo}.csv")
        ref=m[m.split==r.split]
        for col in ["sample_id","point_id","date"]:
            np.testing.assert_array_equal(df[col],ref[col])
        np.testing.assert_array_equal(df.real,ref.label)
        s=df[["score_0","score_1"]].to_numpy()
        if r.split=="teste":
            np.testing.assert_allclose(escores(r.modelo,rgb_teste),s,rtol=1e-5,atol=1e-6)
        assert (s>=0).all() and (s<=1).all()
        np.testing.assert_allclose(s.sum(1),1,atol=1e-6)
        np.testing.assert_array_equal(df.prevista,s.argmax(1))
        matriz=np.bincount(2*df.real+df.prevista,minlength=4).reshape(2,2)
        np.testing.assert_array_equal(matriz.ravel(),[r.vn,r.fp,r.fn,r.vp])
        assert abs(r.acuracia-np.trace(matriz)/len(df))<1e-12
        f=[]
        for j in (0,1):
            assert matriz[j].sum()==getattr(r,f"suporte_{j}")
            p=matriz[j,j]/max(1,matriz[:,j].sum())
            rec=matriz[j,j]/matriz[j].sum()
            f.append(2*p*rec/(p+rec) if p+rec else 0)
            np.testing.assert_allclose([p,rec,f[j]],[getattr(r,f"{k}_{j}") for k in ("precisao","recall","f1")])
        assert abs(r.f1_macro-np.mean(f))<1e-12
        if r.split=="validacao":
            assert abs(r.f1_macro-sel["f1_macro_validacao"][r.modelo])<1e-12


def test_inferencia_individual():
    torch.set_num_threads(2)
    modelo=carregar()
    m=pd.read_csv(MANIFESTO).set_index("sample_id")
    t=pd.read_csv(RESULTADOS/"teste.csv")
    for r in t[t.modelo==modelo.id].itertuples():
        with Image.open(RAIZ/m.loc[r.sample_id,"image_path"]) as img:
            saida=prever(modelo,img)
        assert saida.argmax()==r.prevista
        np.testing.assert_allclose(saida,[r.score_0,r.score_1],atol=1e-6,rtol=1e-5)

def test_opcoes_nao_implementadas():
    import pytest
    from comum import validar_protocolo
    cfg = ler(CONFIG)
    cfg["preprocessamento"]["aumento"] = True
    with pytest.raises(ValueError,match="preprocessamento"):
        validar_protocolo(cfg)
