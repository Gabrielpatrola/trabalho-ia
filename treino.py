"""Ajuste restrito a treino e validação. Não lê recortes de teste."""
import argparse
import os
import platform
import random
import time
import joblib
import numpy as np
import pandas as pd
from PIL import Image
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
import torch
from torch import nn
from comum import CONFIG, MANIFESTO, MODELOS, RAIZ, RESULTADOS, gravar, ler, sha
from redes import cores, criar_rede, tensor


def dispositivo():
    if os.getenv("RSDD_DEVICE"):
        return os.environ["RSDD_DEVICE"]
    if torch.cuda.is_available():
        return "cuda"
    return "mps" if torch.backends.mps.is_available() else "cpu"


def lote(df):
    imagens = []
    for path in df.image_path:
        with Image.open(RAIZ / path) as img:
            imagens.append(np.array(img))
    return np.stack(imagens)


def assinatura():
    return {arq.name:sha(arq) for arq in [MANIFESTO, CONFIG, RAIZ/"redes.py", RAIZ/"treino.py"]}


def arquivo(i):
    return MODELOS / ("A.joblib" if i == "A" else f"{i}.pt")


def valido(i):
    meta = RESULTADOS/f"{i}.json"
    if not meta.exists() or not arquivo(i).exists():
        return False
    info = ler(meta)
    return (info["entradas"] == assinatura() and info["sha256_checkpoint"] == sha(arquivo(i))
            and all((RESULTADOS/k).exists() and sha(RESULTADOS/k) == v for k,v in info["saidas"].items()))


def previsoes(df, s, i):
    v = df[["sample_id","point_id","date"]].copy()
    v["real"] = df.label
    v["prevista"] = s.argmax(1)
    v[["score_0","score_1"]] = s
    v["modelo"] = i
    return v


def ajustar(i, treino, validacao, cfg, piloto=False):
    seed = cfg["semente"]
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(min(os.cpu_count() or 1, 4))
    dev = "cpu" if i == "A" else dispositivo()
    exp, hp = cfg["experimentos"][i], cfg["cnn"]
    xt, xv = lote(treino), lote(validacao)
    yt, yv = treino.label.to_numpy(), validacao.label.to_numpy()
    parametros, epoca, historico = None, None, []
    inicio = time.perf_counter()
    if i == "A":
        clf = RandomForestClassifier(n_estimators=exp["arvores"], min_samples_leaf=exp["min_samples_leaf"],
                                     random_state=seed, n_jobs=min(exp["jobs"], os.cpu_count() or 1))
        clf.fit(cores(xt, exp["bins"]), yt)
        duracao = time.perf_counter() - inicio
        s = clf.predict_proba(cores(xv, exp["bins"]))
        joblib.dump(clf, arquivo(i), compress=3)
        np.testing.assert_allclose(s, joblib.load(arquivo(i)).predict_proba(cores(xv, exp["bins"])), atol=1e-12)
    else:
        xt, xv = (tensor(a, cfg["preprocessamento"]) for a in (xt, xv))
        y = torch.tensor(yt, dtype=torch.long)
        yval = torch.tensor(yv, dtype=torch.long)
        rede = criar_rede(cfg, i).to(dev)
        # Validação em CPU, igual à aplicação, inclusive durante a seleção.
        val = criar_rede(cfg, i).eval()
        parametros = sum(p.numel() for p in rede.parameters())
        otim = torch.optim.Adam(rede.parameters(), lr=exp["lr"])
        perda = nn.CrossEntropyLoss()
        gerador = torch.Generator().manual_seed(seed)
        melhor = (-1., -float("inf"))
        for e in range(1, (1 if piloto else hp["epocas"]) + 1):
            t0 = time.perf_counter()
            rede.train()
            total = 0.
            for ids in torch.randperm(len(xt), generator=gerador).split(hp["lote"]):
                otim.zero_grad(set_to_none=True)
                loss = perda(rede(xt[ids].to(dev)), y[ids].to(dev))
                loss.backward()
                otim.step()
                total += loss.item() * len(ids)
            val.load_state_dict(rede.state_dict())
            with torch.inference_mode():
                logits = val(xv)
                lv = perda(logits, yval).item()
                escores = logits.softmax(1).numpy()
            f1 = float(f1_score(yv, escores.argmax(1), average="macro", zero_division=0))
            historico.append(dict(epoca=e, perda_treino=total/len(xt), perda_validacao=lv,
                                  f1_macro=f1, segundos=time.perf_counter()-t0))
            if (f1,-lv) > melhor:
                epoca, melhor, s = e, (f1,-lv), escores.copy()
                if not piloto:
                    torch.save(dict(modelo=i, config=cfg, epoca=e, f1_macro_val=f1, perda_val=lv,
                                    entradas=assinatura(), pesos=val.state_dict()), arquivo(i))
            if e - epoca >= hp["paciencia"]:
                break
        duracao = time.perf_counter() - inicio
        if piloto:
            dados = dict(modelo=i, dispositivo=dev, segundos=duracao, amostras=len(xt), epocas=1,
                         estimativa_90_epocas_s=90*duracao, entradas=assinatura(),
                         observacao="Inclui inicialização. Pesos descartados. Não compõe as métricas.")
            gravar(RESULTADOS/"piloto.json", dados)
            print(dados)
            return
        # Os escores s são os originais, medidos antes da gravação.
        val.load_state_dict(torch.load(arquivo(i), map_location="cpu", weights_only=True)["pesos"])
        with torch.inference_mode():
            np.testing.assert_allclose(s, val(xv).softmax(1).numpy(), rtol=1e-5, atol=1e-6)
    csv = RESULTADOS/f"validacao_{i}.csv"
    previsoes(validacao, s, i).to_csv(csv, index=False, float_format="%.17g")
    saidas = {csv.name:sha(csv)}
    if historico:
        hist = RESULTADOS/f"historico_{i}.csv"
        pd.DataFrame(historico).to_csv(hist, index=False)
        saidas[hist.name] = sha(hist)
    info = dict(modelo=i, dispositivo=dev, sistema=platform.platform(), python=platform.python_version(),
                torch=str(torch.__version__), sklearn=sklearn.__version__, parametros=parametros,
                epocas=len(historico) or None, melhor_epoca=epoca, segundos=duracao,
                f1_macro_val=float(f1_score(yv, s.argmax(1), average="macro",zero_division=0)),
                entradas=assinatura(), sha256_checkpoint=sha(arquivo(i)), saidas=saidas)
    gravar(RESULTADOS/f"{i}.json", info)
    print(i, dev, duracao, epoca, info["f1_macro_val"], flush=True)


def treinar(ids="ABCD", piloto=False):
    if sha(MANIFESTO) != ler(RESULTADOS/"auditoria.json")["sha256_manifesto"]:
        raise ValueError("Manifesto alterado desde a auditoria")
    df = pd.read_csv(MANIFESTO)
    for i in ("B" if piloto else ids):
        if not piloto and valido(i):
            print(f"{i} reutilizado")
            continue
        ajustar(i, df[df.split == "treino"], df[df.split == "validacao"], ler(CONFIG), piloto)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("modelos", nargs="*", choices=list("ABCD"))
    p.add_argument("--piloto", action="store_true")
    args = p.parse_args()
    treinar(args.modelos or "ABCD", args.piloto)
