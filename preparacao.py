"""Auditoria da release, seleção cronológica e separação por componentes espaciais."""
from collections import Counter
from hashlib import sha256
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.cluster import DBSCAN
from sklearn.metrics.pairwise import haversine_distances

from aquisicao import ZIP, HASH, URL, conferir_extracao
from comum import BRUTOS, MANIFESTO, RAIZ, RESULTADOS, FIGURAS, gravar, sha

RAIO_TERRA = 6371.0088
PARTES = np.array(["treino", "validacao", "teste"])
SEMENTE = 42
CANDIDATAS = 10000


def conferir(df):
    for campo in ("point_id", "spatial_group_id", "image_hash"):
        if (df.groupby(campo).split.nunique() > 1).any():
            raise ValueError(f"{campo} atravessa partições")
    if set(df.split) != set(PARTES) or not df.groupby("split").label.nunique().eq(2).all():
        raise ValueError("Há partição ausente ou incompleta")
    coords = np.radians(df[["latitude", "longitude"]].to_numpy())
    dist = haversine_distances(coords) * RAIO_TERRA
    partes = df.split.to_numpy()
    minimos = {}
    for i, a in enumerate(PARTES):
        for b in PARTES[i+1:]:
            menor = float(dist[partes == a][:, partes == b].min())
            if menor <= 1:
                raise ValueError(f"Par de pontos muito próximo: {menor} km")
            minimos[f"{a}-{b}"] = menor
    return minimos


def separar(df):
    coords = np.radians(df[["latitude", "longitude"]].to_numpy())
    grupos = DBSCAN(eps=1 / RAIO_TERRA, min_samples=1, metric="haversine",
                    algorithm="ball_tree").fit_predict(coords)
    df["spatial_group_id"] = grupos
    classes = pd.crosstab(grupos, df.label).to_numpy()
    proporcoes = np.array([.70, .15, .15])
    alvo = proporcoes[:, None] * classes.sum(axis=0)
    rng = np.random.default_rng(SEMENTE)
    melhor = np.inf
    # Sorteia partições inteiras por grupo. Desempate pela primeira sorteada.
    for _ in range(CANDIDATAS):
        op = rng.choice(3, size=len(classes), p=proporcoes)
        contagem = np.stack([np.bincount(op, weights=v, minlength=3) for v in classes.T], axis=1)
        custo = ((contagem - alvo)**2).sum()
        if custo < melhor and contagem.min() > 0:
            melhor, escolha = custo, op
    df["split"] = PARTES[escolha[grupos]]
    return float(melhor)


def preparar(destino=MANIFESTO, relatorio=RESULTADOS/"auditoria.json", painel_png=FIGURAS/"auditoria.png"):
    conferir_extracao()
    pontos = pd.read_csv(BRUTOS / "points.csv")
    imgs = pd.read_csv(BRUTOS / "imgs.csv")
    bandas = pd.read_csv(BRUTOS / "bands.csv", nrows=0)
    if "Class" in imgs or "Class" in bandas or not pontos.PointId.is_unique:
        raise ValueError("Esquema ou IDs inesperados")
    if pontos.Class.value_counts().to_dict() != {0:800, 2:800}:
        raise ValueError("Distribuição de pontos divergente")
    imgs["date"] = pd.to_datetime(imgs[["Year", "Month", "Day"]], errors="raise")
    if (len(imgs) != 6400 or set(pontos.PointId) != set(imgs.PointId)
            or not imgs.groupby("PointId").date.nunique().eq(4).all()):
        raise ValueError("Séries incompletas ou duplicadas")
    imgs["sample_id"] = imgs.PointId.map("{:05d}".format) + "-" + imgs.date.dt.strftime("%d-%m-%Y")
    esperadas = set(imgs.sample_id + ".png")
    presentes = {p.name for p in (BRUTOS/"Snaps").glob("[0-9]*.png")}
    if esperadas != presentes:
        raise ValueError(f"Ausentes: {esperadas-presentes}. Extras: {presentes-esperadas}")
    hashes, vermelhos, molduras = [], 0, 0
    uniformes = []
    for nome in imgs.sample_id:
        arquivo = BRUTOS/"Snaps"/(nome+".png")
        with Image.open(arquivo) as im:
            if im.format != "PNG" or im.size != (20,20) or im.mode != "RGB":
                raise ValueError(f"Imagem incompatível: {arquivo}")
            im.verify()
        with Image.open(arquivo) as im:
            a = np.asarray(im)
            hashes.append(sha256(a.tobytes()).hexdigest())
            vermelhos += int(((a == [255, 0, 0]).all(2)).any())
            borda = np.concatenate([a[0], a[-1], a[:,0], a[:,-1]])
            molduras += int(np.all(borda == borda[0]))
            if np.all(a == a[0,0]):
                uniformes.append(dict(sample_id=nome, rgb=a[0,0].tolist()))
    imgs["image_hash"] = hashes
    fim = imgs.loc[imgs.groupby("PointId").date.idxmax()].copy()
    df = fim.merge(pontos, on="PointId", validate="one_to_one").sort_values("PointId", ignore_index=True)
    df = df.rename(columns={"PointId":"point_id", "Class":"original_class",
                            "Latitude":"latitude", "Longitude":"longitude"})
    df["label"] = df.original_class.map({0:0, 2:1})
    df["image_path"] = "dados/brutos/Snaps/" + df.sample_id + ".png"
    df["date"] = df.date.dt.strftime("%Y-%m-%d")
    custo = separar(df)
    minimos = conferir(df)
    campos = "sample_id image_path point_id date original_class label latitude longitude spatial_group_id split image_hash"
    df = df[campos.split()]
    df.to_csv(destino, index=False)
    partes = {}
    for nome in PARTES:
        fatia = df.loc[df.split == nome]
        partes[str(nome)] = {"total":len(fatia), "conservada":int((fatia.label == 0).sum()),
                             "desmatada":int(fatia.label.sum()), "grupos":int(fatia.spatial_group_id.nunique())}
    amostra = df.sample(24, random_state=SEMENTE)
    painel = Image.new("RGB", (6*153+3,4*153+3), "white")
    for i, p in enumerate(amostra.image_path):
        with Image.open(RAIZ/p) as im:
            painel.paste(im.resize((150,150), Image.Resampling.NEAREST), (3+153*(i%6), 3+153*(i//6)))
    painel.save(painel_png)
    rel = dict(release="1.0", url=URL, bytes=ZIP.stat().st_size, sha256_zip=HASH,
        colunas={"points":pontos.columns.tolist(),"imgs":imgs.columns[:6].tolist(),"bands":bandas.columns.tolist()},
        pontos=len(pontos), imagens=len(imgs), datas_por_ponto=4, ausentes=0, corrompidas=0,
        formato="PNG RGB 20 × 20", imagens_com_vermelho_puro=vermelhos, borda_uniforme=molduras,
        constantes=uniformes, constantes_selecionadas=sum(u["sample_id"] in set(df.sample_id) for u in uniformes),
        painel="24 recortes com semente 42. Sem moldura ou marca sistemática visível. Sem correção.",
        duplicatas_pixels_todas=len(hashes)-len(set(hashes)), duplicatas_pixels_finais=int(df.image_hash.duplicated().sum()),
        duplicatas_cruzadas=0, pares_cruzados_ate_1km=0, pontos_e_grupos_cruzados=0,
        classes_originais=pontos.Class.value_counts().to_dict(), selecionadas=len(df), exclusoes=0,
        datas_finais=dict(sorted(Counter(df.date).items())), grupo="DBSCAN haversine, 1 km, min_samples=1",
        raio_terra_km=RAIO_TERRA, grupos=df.spatial_group_id.nunique(), maior_grupo=int(df.spatial_group_id.value_counts().max()),
        semente=SEMENTE, candidatas=CANDIDATAS, sorteio="PCG64 por grupo, p=(0.70,0.15,0.15)",
        criterio="Soma dos desvios quadráticos das seis contagens por classe e partição. Primeiro mínimo.",
        custo=custo, particoes=partes, minimos_km=minimos, sha256_manifesto=sha(destino),
        painel_por_linha=amostra.sample_id.tolist())
    gravar(relatorio, rel)
    print(partes, minimos, sha(destino))


if __name__ == "__main__":
    import argparse
    from tempfile import TemporaryDirectory
    from pathlib import Path
    parser = argparse.ArgumentParser()
    parser.add_argument("--conferir", action="store_true", help="reconstrói e compara sem alterar a entrega")
    if parser.parse_args().conferir:
        with TemporaryDirectory() as temp:
            pasta = Path(temp)
            preparar(pasta/"manifesto.csv", pasta/"auditoria.json", pasta/"amostra.png")
            if sha(pasta/"manifesto.csv") != sha(MANIFESTO):
                raise ValueError("O manifesto reconstruído diverge do arquivado")
            print("Manifesto reproduzido byte a byte.")
    else:
        preparar()
