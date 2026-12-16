"""Seleção pela validação, congelamento em disco e avaliação restrita ao trio definido."""
import argparse
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

from comum import CONFIG, MANIFESTO, RESULTADOS, RAIZ, gravar, ler, sha
from redes import cores
from treino import arquivo, lote, previsoes, valido
from inferencia import carregar, prever_lote

SELECAO = RESULTADOS/"selecao.json"
TESTE = RESULTADOS/"teste.csv"


def resumir(df, split):
    real, prevista = df.real, df.prevista
    i = df.modelo.iloc[0]
    info = ler(RESULTADOS/f"{i}.json")
    p, r, f, n = precision_recall_fscore_support(real, prevista, labels=[0,1], average=None, zero_division=0)
    tn, fp, fn, tp = confusion_matrix(real, prevista, labels=[0,1]).ravel().tolist()
    linha = dict(modelo=i, split=split, acuracia=float(accuracy_score(real, prevista)),
                 f1_macro=float(f.mean()), vn=tn, fp=fp, fn=fn, vp=tp)
    for j in (0,1):
        linha.update({f"precisao_{j}":float(p[j]),f"recall_{j}":float(r[j]),
                      f"f1_{j}":float(f[j]),f"suporte_{j}":int(n[j])})
    for chave in ["parametros","epocas","melhor_epoca","segundos","dispositivo","sha256_checkpoint"]:
        linha[chave] = info[chave]
    linha["sha256_manifesto"] = sha(MANIFESTO)
    return linha


def escores(i, rgb):
    if i == "A":
        rf = joblib.load(arquivo(i))
        assert list(rf.classes_) == [0, 1]
        return rf.predict_proba(cores(rgb, ler(CONFIG)["experimentos"][i]["bins"]))
    return prever_lote(carregar(i), rgb)


def congelar():
    validacao = pd.read_csv(MANIFESTO).query('split == "validacao"')
    rgb = lote(validacao)
    linhas = []
    diferencas = {}
    for i in "ABCD":
        if not valido(i):
            raise ValueError(f"Execução inválida ou ausente: {i}. Execute treino.py")
        df = pd.read_csv(RESULTADOS/f"validacao_{i}.csv")
        np.testing.assert_array_equal(df.sample_id, validacao.sample_id)
        np.testing.assert_array_equal(df.real, validacao.label)
        antes = df[["score_0","score_1"]].to_numpy()
        depois = escores(i,rgb)
        np.testing.assert_allclose(depois, antes, rtol=1e-5, atol=1e-6)
        np.testing.assert_array_equal(depois.argmax(1), df.prevista)
        diferencas[i] = float(abs(antes-depois).max())
        linhas.append(resumir(df,"validacao"))
    f1 = {m["modelo"]:m["f1_macro"] for m in linhas}
    melhor2 = max("BC", key=f1.get)
    cfg = ler(CONFIG)
    selecao = dict(criterio=cfg["selecao"], checkpoint=cfg["checkpoint"], f1_macro_validacao=f1,
        dois_blocos=melhor2, principal=max("BCD",key=f1.get), teste=["A",melhor2,"D"],
        classes=cfg["classes"], decisao=cfg["decisao"], sha256_manifesto=sha(MANIFESTO),
        sha256_config=sha(CONFIG), checkpoints={m["modelo"]:m["sha256_checkpoint"] for m in linhas})
    gravar(RESULTADOS/"recarga.json", dict(amostras=len(rgb), maximo_absoluto=diferencas, atol=1e-6, rtol=1e-5))
    gravar(RESULTADOS/"metricas_validacao.json",linhas)
    pd.DataFrame(linhas).to_csv(RESULTADOS/"metricas_validacao.csv", index=False)
    gravar(SELECAO, selecao)
    print("Seleção salva antes do teste:", f1, "principal", selecao["principal"])


def avaliar():
    s = ler(SELECAO)
    if (s["sha256_manifesto"] != sha(MANIFESTO) or s["sha256_config"] != sha(CONFIG)
            or any(not valido(i) or sha(arquivo(i)) != s["checkpoints"][i] for i in "ABCD")):
        raise ValueError("Escolhas desatualizadas. Refaça a seleção pela validação.")
    caminho = RESULTADOS/"avaliacao.json"
    origem = {p.name:sha(p) for p in (SELECAO, RAIZ/"inferencia.py", RAIZ/"avaliacao.py")}
    registro = ler(caminho) if caminho.exists() else {}
    if TESTE.exists() and registro.get("origem") == origem and registro.get("previsoes") == sha(TESTE):
        print("Previsões do teste reutilizadas")
    else:
        teste = pd.read_csv(MANIFESTO).query('split == "teste"')
        rgb = lote(teste)
        saida = pd.concat([previsoes(teste, escores(i, rgb), i) for i in s["teste"]])
        saida.to_csv(TESTE, index=False, float_format="%.17g")
    pred = pd.read_csv(TESTE)
    linhas = [resumir(g,"teste") for _,g in pred.groupby("modelo", sort=False)]
    gravar(caminho, dict(origem=origem, previsoes=sha(TESTE), classes=s["classes"],
                         matriz="Linhas reais 0/1 e colunas previstas 0/1: [[vn,fp],[fn,vp]]",
                         resultados=linhas))
    pd.DataFrame(linhas).to_csv(RESULTADOS/"metricas_teste.csv", index=False)
    todos = pd.DataFrame(ler(RESULTADOS/"metricas_validacao.json") + linhas)
    todos.to_csv(RESULTADOS/"metricas.csv", index=False)
    print(todos.iloc[:,:8].to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("etapa", choices=["selecao","teste"])
    args = p.parse_args()
    (congelar if args.etapa=="selecao" else avaliar)()
