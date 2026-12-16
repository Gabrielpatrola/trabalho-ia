"""Conferência da entrega original. Roda em CPU e não treina nem altera o projeto."""

import csv
import datetime
import json
import re
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from xml.etree import ElementTree as XML
from zipfile import ZipFile

import joblib
import numpy as np
import torch
from PIL import Image
from scipy.sparse.csgraph import connected_components
from torch.nn import functional as F

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "resultados"
ZIP = ROOT / "dados/brutos/rsdd20210130_dataset.zip"
if not __debug__:
    raise RuntimeError("Execute Python sem -O para habilitar todas as verificações.")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def ler(path):
    return json.loads(path.read_text(encoding="utf-8"))


def tabela(path):
    return list(csv.DictReader(StringIO(path.read_text(encoding="utf-8-sig"))))


def amostras():
    assert digest(ZIP) == "1b4492cfe5a68ca171517c7544911326870a99159f7fafad5071fa1b75e4d7e3"
    manifesto = ROOT / "dados/manifesto.csv"
    assert digest(manifesto) == "eb4756e85d021516ddd41a6a4807e0a119e9dbe7cd151793da1a2a58d33e3e49"
    m = tabela(manifesto)
    assert len(m) == len({r["point_id"] for r in m}) == 1600
    with ZipFile(ZIP) as z:

        def registros(nome):
            return csv.DictReader(StringIO(z.read(nome).decode("utf-8-sig")))

        pts = {r["PointId"]: r for r in registros("points.csv")}
        datas = {i: set() for i in pts}
        for r in registros("imgs.csv"):
            datas[r["PointId"]].add(datetime.date(*[int(r[k]) for k in ("Year", "Month", "Day")]))
        assert len(pts) == 1600 and all(len(s) == 4 for s in datas.values())
        pix = {}
        hashes = set()
        for i, ds in datas.items():
            for dia in ds:
                sid = f"{int(i):05d}-{dia:%d-%m-%Y}"
                raw = z.read(f"Snaps/{sid}.png")
                with Image.open(BytesIO(raw)) as im:
                    assert im.mode == "RGB" and im.size == (20, 20)
                    arr = np.array(im)
                hashes.add(sha256(arr.tobytes()).hexdigest())
                if dia == max(ds):
                    pix[sid] = arr
        assert len(hashes) == 6400
        for r in m:
            i = r["point_id"]
            p = pts[i]
            d = max(datas[i])
            sid = f"{int(i):05d}-{d:%d-%m-%Y}"
            assert r["sample_id"] == sid and r["date"] == d.isoformat()
            assert r["original_class"] == p["Class"] and r["label"] == {"0": "0", "2": "1"}[p["Class"]]
            assert r["image_hash"] == sha256(pix[sid].tobytes()).hexdigest()
            assert r["image_path"] == f"dados/brutos/Snaps/{sid}.png"
            if r["split"] == "teste":
                assert (ROOT / r["image_path"]).read_bytes() == z.read(f"Snaps/{sid}.png")
    print(
        "Dados conferidos no ZIP oficial. 6.400 RGB distintos e 1.600 últimas datas com rótulo correto."
    )
    # Recalcula a distância de todos os pares e os componentes sem usar o DBSCAN.
    lat, lon = np.radians(
        np.array([[float(pts[r["point_id"]][k]) for k in ("Latitude", "Longitude")] for r in m])
    ).T
    a = (
        np.sin((lat[:, None] - lat) / 2) ** 2
        + np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2
    )
    km = 2 * 6371.0088 * np.arcsin(np.sqrt(a))
    numero, rot = connected_components(km <= 1.0, directed=False)
    pares = {(int(k), r["spatial_group_id"]) for k, r in zip(rot, m)}
    assert len(pares) == len({g for _, g in pares}) == numero == 1149
    split = np.array([r["split"] for r in m])
    minimo = km[split[:, None] != split].min()
    assert minimo > 1
    for s, esperado in {"treino": [560, 559], "validacao": [121, 122], "teste": [119, 119]}.items():
        assert np.bincount([int(r["label"]) for r in m if r["split"] == s]).tolist() == esperado
    print(f"Divisão conferida. {numero} grupos, distância mínima entre partições de {minimo:.6f} km.")
    return m, pix


def recalcular(i, rgb, estado):
    if i == "A":
        canais = rgb.reshape(len(rgb), 400, 3)
        hist = np.array(
            [np.concatenate([np.bincount(v // 16, minlength=16) for v in am.T]) for am in canais]
        )
        dados = np.column_stack([hist / 400, canais.mean(1) / 255, canais.std(1) / 255])
        return estado.predict_proba(dados)
    # Inferência diretamente com os tensores do checkpoint, sem importar o modelo ou a aplicação.
    with torch.inference_mode():
        x = torch.tensor(rgb, dtype=torch.float32).permute(0, 3, 1, 2).contiguous() / 255
        camadas = sorted(int(k.split(".")[0]) for k in estado if k.endswith(".weight"))
        for k in camadas[:-1]:
            x = F.conv2d(x, estado[f"{k}.weight"], estado[f"{k}.bias"], padding=1)
            x = F.max_pool2d(F.relu(x), 2)
        k = camadas[-1]
        logits = F.linear(x.mean((2, 3)), estado[f"{k}.weight"], estado[f"{k}.bias"])
        return logits.softmax(1).numpy()


def validar():
    torch.set_num_threads(2)
    m, pix = amostras()
    sel = ler(R / "selecao.json")
    assert sel["sha256_config"] == digest(ROOT / "config.json")
    teste = tabela(R / "teste.csv")
    assert {r["modelo"] for r in teste} == set("ABD") and len(teste) == 714
    assert digest(R / "teste.csv") == ler(R / "avaliacao.json")["previsoes"]
    metricas = {(r["modelo"], r["split"]): r for r in tabela(R / "metricas.csv")}
    assert len(metricas) == 7
    total = 0
    f1val = {}
    tempos = []
    for i in "ABCD":
        arq = ROOT / "modelos" / ("A.joblib" if i == "A" else i + ".pt")
        meta = ler(R / f"{i}.json")
        assert digest(arq) == sel["checkpoints"][i] == meta["sha256_checkpoint"]
        tempos.append(meta["segundos"])
        if i == "A":
            # Só desserializa o arquivo da execução conhecida.
            assert digest(arq) == "df6d1226140a221bb457666c5acdc31493b9d938de6db05656dd72e33fea3f87"
            estado = joblib.load(arq)
            assert len(estado.estimators_) == 200 and estado.n_features_in_ == 54
        else:
            ck = torch.load(arq, weights_only=True, map_location="cpu")
            estado = ck["pesos"]
            assert ck["config"] == ler(ROOT / "config.json")
            assert sum(v.numel() for v in estado.values()) == meta["parametros"]
            h = tabela(R / f"historico_{i}.csv")
            assert [int(e["epoca"]) for e in h] == list(range(1, 31))
            melhor = max(h, key=lambda e: (float(e["f1_macro"]), -float(e["perda_validacao"])))
            assert int(melhor["epoca"]) == ck["epoca"] == meta["melhor_epoca"]
            assert abs(float(melhor["f1_macro"]) - sel["f1_macro_validacao"][i]) < 1e-12
        for parte in ["validacao"] if i == "C" else ["validacao", "teste"]:
            dados = [r for r in m if r["split"] == parte]
            linhas = (
                tabela(R / f"validacao_{i}.csv")
                if parte == "validacao"
                else [r for r in teste if r["modelo"] == i]
            )
            assert len(linhas) == len(dados)
            for x, y in zip(dados, linhas):
                assert x["label"] == y["real"] and y["modelo"] == i
                assert all(x[k] == y[k] for k in ("sample_id", "point_id", "date"))
            real = np.array([int(x["label"]) for x in dados])
            s = recalcular(i, np.stack([pix[x["sample_id"]] for x in dados]), estado)
            ref = np.array([[float(y["score_0"]), float(y["score_1"])] for y in linhas])
            np.testing.assert_allclose(s, ref, atol=1e-6, rtol=1e-5)
            pred = s.argmax(1)
            np.testing.assert_array_equal(pred, [int(y["prevista"]) for y in linhas])
            mat = np.bincount(real * 2 + pred, minlength=4).reshape(2, 2)
            f1 = (2 * mat.diagonal() / (mat.sum(0) + mat.sum(1))).mean()
            linha = metricas[i, parte]
            np.testing.assert_array_equal(
                mat.flatten(), [int(linha[k]) for k in ("vn", "fp", "fn", "vp")]
            )
            assert abs(f1 - float(linha["f1_macro"])) < 1e-12
            assert abs((pred == real).mean() - float(linha["acuracia"])) < 1e-12
            if parte == "validacao":
                f1val[i] = f1
            total += len(dados)
            print(
                f"{i} {parte:10s} | {len(dados)} classes reproduzidas | acertos {mat.trace()} | F1 macro {f1:.6f} | maior diferença de escore {abs(s - ref).max():.2g}"
            )
    assert (
        sel["principal"] == max("BCD", key=f1val.get) == "D"
        and sel["dois_blocos"] == max("BC", key=f1val.get) == "B"
    )
    print(
        f"Conferência aprovada para {total} classificações. Tempos originais somados dos quatro ajustes: {sum(tempos):.3f} s."
    )
    with ZipFile(ROOT / "apresentacao/RSDD.pptx") as z:
        assert z.testzip() is None
        for tipo in ["slides/slide", "notesSlides/notesSlide"]:
            assert len([s for s in z.namelist() if re.fullmatch(f"ppt/{tipo}" + r"\d+\.xml", s)]) == 11
        for n in range(1, 11):
            notas = XML.fromstring(z.read(f"ppt/notesSlides/notesSlide{n}.xml"))
            [corpo] = [sp for sp in notas.findall(".//{*}sp") if sp.find('.//{*}ph[@type="body"]') is not None]
            textos = [e.text for e in corpo.findall(".//{*}t") if e.text]
            assert textos[0] == "Fontes" and len(textos) >= 3 and "Fala" not in textos
        refs = XML.fromstring(z.read("ppt/slides/slide11.xml"))
        assert "Referências" in {e.text for e in refs.findall(".//{*}t")}
        notas = XML.fromstring(z.read("ppt/notesSlides/notesSlide11.xml"))
        assert not any(e.text in ("Fala", "Fontes") for e in notas.findall(".//{*}t"))
    print("PPTX íntegro, 10 slides com fontes e um de referências.")


if __name__ == "__main__":
    validar()
