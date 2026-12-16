"""Reconfere o RSDD local com a biblioteca padrão do Python 3.10 ou superior.

Leitura apenas. O teste de viabilidade usa a contagem de classes de cada
componente e não grava uma nova divisão. Execute com os brutos já extraídos.
"""

import csv
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

RSDD = Path(__file__).resolve().parents[1]


def ler(arquivo):
    with (RSDD / arquivo).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def associar_origens():
    """Usa apenas a data final de cada ponto, conforme o manifesto auditado."""
    imagens = ler("dados/brutos/imgs.csv")
    chaves = {}
    for r in imagens:
        data = f"{int(r['Year']):04}-{int(r['Month']):02}-{int(r['Day']):02}"
        chave = (int(r["PointId"]), data)
        if chave in chaves:
            raise ValueError(f"Par de ponto e data duplicado {chave}")
        chaves[chave] = r["ImageId (Earth Explorer)"]

    pontos = ler("dados/manifesto.csv")
    assert len(chaves) == 6400 and len(pontos) == 1600
    assert len({r["point_id"] for r in pontos}) == len(pontos)
    for r in pontos:
        r["origem"] = chaves[int(r["point_id"]), r["date"]]
    return pontos


def medir_sobreposicao(pontos):
    cenas = {parte: set() for parte in ("treino", "validacao", "teste")}
    for r in pontos:
        cenas[r["split"]].add(r["origem"])
    print("Origens finais por partição", {k: len(v) for k, v in cenas.items()})
    for a, b in combinations(cenas, 2):
        comuns = cenas[a] & cenas[b]
        n = sum(r["split"] == b and r["origem"] in comuns for r in pontos)
        print(a, b, "em comum", len(comuns), "recortes da segunda com origem na primeira", n)

    teste = [r for r in pontos if r["split"] == "teste"]
    sem_treino = cenas["teste"] - cenas["treino"]
    for titulo, origens in [
        ("com treino", cenas["treino"]),
        ("sem treino", sem_treino),
        ("sem treino nem validação", sem_treino - cenas["validacao"]),
    ]:
        grupo = [r for r in teste if r["origem"] in origens]
        n = len({r["origem"] for r in grupo})
        print(titulo, n, "origens", len(grupo), "pontos", Counter(r["label"] for r in grupo))
    return teste


def comparar_modelos(teste):
    previsoes = ler("resultados/teste.csv")
    referencia = {r["sample_id"]: r["label"] for r in teste}
    acertos = {}
    for modelo in "ABD":
        linhas = [p for p in previsoes if p["modelo"] == modelo]
        assert len(linhas) == len(teste) == 238
        assert {r["sample_id"]: r["real"] for r in linhas} == referencia
        acertos[modelo] = {p["sample_id"] for p in linhas if p["real"] == p["prevista"]}

    for a, b in combinations(acertos, 2):
        x, y = acertos[a], acertos[b]
        print(
            a,
            b,
            "só primeiro, só segundo, ambos certos, ambos errados",
            len(x - y),
            len(y - x),
            len(x & y),
            len(teste) - len(x | y),
        )
    for modelo in acertos:
        matriz = Counter((r["real"], r["prevista"]) for r in previsoes if r["modelo"] == modelo)
        vn, fp, fn, vp = [matriz[i, j] for i in "01" for j in "01"]
        f1_macro = vn / (2 * vn + fp + fn) + vp / (2 * vp + fp + fn)
        print(modelo, [vn, fp, fn, vp], "acurácia", (vn + vp) / len(teste), "F1 macro", f1_macro)

    erros = Counter(r["origem"] for r in teste if r["sample_id"] not in acertos["D"])
    print("D, origens com erro", len(erros), "erros por origem", erros.most_common(5))
    for limiar in (0.8, 0.9, 0.95):
        fortes = [
            r
            for r in previsoes
            if r["modelo"] == "D" and max(float(r["score_0"]), float(r["score_1"])) >= limiar
        ]
        falhas = sum(r["real"] != r["prevista"] for r in fortes)
        print("D, escore pelo menos", limiar, "quantidade", len(fortes), "erros", falhas)


def agrupar(pontos):
    """Une componentes de 1 km que têm uma origem em comum, inclusive por cadeia."""
    pai = {}

    def raiz(x):
        pai.setdefault(x, x)
        while pai[x] != x:
            pai[x] = pai[pai[x]]
            x = pai[x]
        return x

    for r in pontos:
        grupo = ("grupo", r["spatial_group_id"])
        origem = ("origem", r["origem"])
        pai[raiz(grupo)] = raiz(origem)

    unidos = defaultdict(list)
    for r in pontos:
        unidos[raiz(("origem", r["origem"]))].append(r)

    componentes = []
    for grupo in unidos.values():
        classes = Counter(r["label"] for r in grupo)
        origens = {r["origem"] for r in grupo}
        componentes.append((len(grupo), classes["0"], classes["1"], len(origens)))
    assert sum(x[3] for x in componentes) == len({r["origem"] for r in pontos})
    return sorted(componentes, reverse=True)


def reservar(itens, meta=120, quantidade=17):
    """Busca por programação dinâmica, sem repetir componentes ou usar previsões.

    A chave de cada estado contém número de conservadas, de desmatadas e de
    componentes. A primeira combinação encontrada é suficiente para mostrar
    viabilidade. Uma falha na busca sequencial não provaria impossibilidade.
    """
    alvo = (meta, meta, quantidade)
    possiveis = {(0, 0, 0): ()}
    for k, (_, a, b, _) in itens.items():
        for (x, y, z), lista in list(possiveis.items()):
            if x + a <= meta and y + b <= meta and z < quantidade:
                possiveis.setdefault((x + a, y + b, z + 1), lista + (k,))
        if alvo in possiveis:
            return possiveis[alvo]
    raise ValueError("Busca sequencial inconclusiva")


def conferir_viabilidade(pontos):
    grupos = agrupar(pontos)
    mistos = sum(min(a, b) > 0 for _, a, b, _ in grupos)
    print("Regra de 1 km OU origem comum, componentes", len(grupos), "com as duas classes", mistos)
    print("Maiores (total, conservada, desmatada, origens)", grupos[:8])
    print("Componentes de um ponto", sum(n == 1 for n, *_ in grupos))
    print("Recortes nos cinco maiores", sum(n for n, *_ in grupos[:5]))

    restantes = dict(enumerate(grupos))
    for nome in ("reserva 1", "reserva 2", "restante"):
        ids = reservar(restantes) if nome != "restante" else list(restantes)
        partes = [restantes.pop(k) for k in ids]
        totais = tuple(map(sum, zip(*partes)))
        print(nome, len(ids), "componentes. Totais (recortes, conservada, desmatada, origens)", totais)
        assert totais[1:3] == ((560, 560) if nome == "restante" else (120, 120))


def main():
    if not __debug__:
        raise RuntimeError("Use o Python sem a opção -O para manter as verificações.")
    pontos = associar_origens()
    teste = medir_sobreposicao(pontos)
    comparar_modelos(teste)
    print("Estudo de viabilidade, sem divisão gravada, treinamento ou avaliação de novos modelos.")
    conferir_viabilidade(pontos)


if __name__ == "__main__":
    main()
