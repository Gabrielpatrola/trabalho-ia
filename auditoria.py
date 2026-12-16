"""Audita sem ajustar modelos, reescrever a seleção ou substituir medições."""
import argparse
import json

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import haversine_distances
from scipy.sparse.csgraph import connected_components

from aquisicao import ZIP, conferir_extracao
from comum import BRUTOS, RAIZ, CONFIG, MANIFESTO, RESULTADOS, ler, sha
from preparacao import RAIO_TERRA, conferir


def exigir(ok, assunto):
    if not ok:
        raise ValueError(f"Inconsistência em {assunto}. Preserve os registros e confira a origem.")


def verificar_vinculos():
    """Inclui a cadeia de arquivos fora da assinatura do ajuste. Não lê o CSV como preditor."""
    from treino import valido, arquivo
    sel = ler(RESULTADOS/"selecao.json")
    reg = ler(RESULTADOS/"avaliacao.json")
    exigir(sha(CONFIG) == sel["sha256_config"] and sha(MANIFESTO) == sel["sha256_manifesto"],
           "manifesto/configuração")
    exigir(reg["origem"] == {p.name: sha(p) for p in
           (RESULTADOS/"selecao.json", RAIZ/"inferencia.py", RAIZ/"avaliacao.py")}, "origem do teste")
    exigir(sha(RESULTADOS/"teste.csv") == reg["previsoes"], "previsões do teste")
    for i in "ABCD":
        exigir(valido(i) and sha(arquivo(i)) == sel["checkpoints"][i], f"arquivos de {i}")
    f = {i: ler(RESULTADOS/f"{i}.json")["f1_macro_val"] for i in "ABCD"}
    exigir(sel["f1_macro_validacao"]==f and sel["principal"]==max("BCD",key=f.get)
           and sel["dois_blocos"]==max("BC",key=f.get)
           and sel["teste"]==["A",sel["dois_blocos"],"D"], "seleção pela validação")
    return sel


def auditar():
    sel = verificar_vinculos()
    total = conferir_extracao()
    m = pd.read_csv(MANIFESTO)
    p = pd.read_csv(BRUTOS/"points.csv").set_index("PointId")
    imgs = pd.read_csv(BRUTOS/"imgs.csv")
    id_cena = "ImageId (Earth Explorer)"
    imgs["date"] = pd.to_datetime(imgs[["Year","Month","Day"]]).dt.strftime("%Y-%m-%d")
    exigir(imgs.groupby(id_cena).date.nunique().max()==1 and not imgs[id_cena].isna().any(),
           "datas dos identificadores de cena")
    finais = imgs.sort_values(["Year","Month","Day"]).drop_duplicates("PointId",keep="last")
    dados = m.merge(finais, left_on=["point_id","date"], right_on=["PointId","date"], validate="1:1")
    exigir(len(dados)==len(m)==len(p) and p.index.is_unique, "junção por ponto e data máxima")
    orig = p.loc[dados.point_id]
    exigir(np.array_equal(dados[["latitude","longitude"]].to_numpy(),
                          orig[["Latitude","Longitude"]].to_numpy()), "coordenadas")
    exigir(np.array_equal(orig.Class,dados.original_class) and
           np.array_equal(orig.Class.map({0:0,2:1}),dados.label), "rótulos")
    minimos = conferir(dados)
    km = haversine_distances(np.radians(dados[["latitude","longitude"]].to_numpy()))*RAIO_TERRA
    n, grupos = connected_components(km<=1, directed=False)
    gravados = dados.spatial_group_id.to_numpy()
    exigir(np.array_equal(grupos[:,None]==grupos,gravados[:,None]==gravados), "componentes conexos")
    treino = set(dados.loc[dados.split=="treino",id_cena])
    teste = dados.loc[dados.split=="teste",id_cena]
    ids = {str(k):v for k,v in dados.groupby("label").point_id.agg(["min","max"]).to_dict("index").items()}
    # Quantifica o risco de usar o sufixo DD-MM-AAAA como chave de ordenação.
    por_nome = pd.to_datetime(imgs.date).dt.strftime("%d-%m-%Y").groupby(imgs.PointId).max()
    corretas = pd.to_datetime(dados.set_index("point_id").date).dt.strftime("%d-%m-%Y")
    return dict(sha256_zip=sha(ZIP), sha256_manifesto=sha(MANIFESTO), arquivos_iguais_ao_zip=total,
        imagens=len(imgs), imagens_finais=len(dados), datas_finais=dados.date.nunique(),
        escolhas_incorretas_por_ordem_alfabetica=int((por_nome.loc[corretas.index]!=corretas).sum()),
        faixa_point_id=ids, grupos=n, menor_distancia_km=minimos,
        maior_distancia_interna_km=float(km[grupos[:,None]==grupos].max()),
        campo_cena=id_cena, ids_cena_totais=dados[id_cena].nunique(), ids_cena_treino=len(treino),
        ids_cena_teste=teste.nunique(), ids_cena_teste_e_treino=len(treino & set(teste)),
        recortes_teste_com_id_cena_no_treino=int(teste.isin(treino).sum()), recortes_teste=len(teste),
        sha256_selecao=sha(RESULTADOS/"selecao.json"), principal=sel["principal"],
        sha256_previsoes_teste=sha(RESULTADOS/"teste.csv"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--conferir", action="store_true", help="compara com a auditoria da entrega")
    op = parser.parse_args()
    rel = auditar()
    if op.conferir:
        esperado = ler(RAIZ/"docs"/"auditoria_revisao.json")
        for campo in ("menor_distancia_km","maior_distancia_interna_km"):
            a, b = rel[campo], esperado[campo]
            if isinstance(a,dict):
                exigir(a.keys()==b.keys() and all(abs(a[k]-b[k])<1e-8 for k in a),campo)
            else:
                exigir(abs(a-b)<1e-8,campo)
        exigir(all(v==esperado[k] for k,v in rel.items() if "distancia" not in k), "auditoria arquivada")
    print(json.dumps(rel,ensure_ascii=False,indent=2))
