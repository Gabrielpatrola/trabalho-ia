"""Confere a revisão SBC com os registros arquivados e, opcionalmente, duas compilações."""

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import unicodedata
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from empacotar_artigo import ARTIGO, RAIZ, empacotar, fontes

if not __debug__:
    raise RuntimeError("Execute sem -O para manter todas as conferências.")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--compilar", action="store_true", help="testar fontes e ZIP em diretórios temporários"
)
parser.add_argument(
    "--only-cached",
    action="store_true",
    help="usar somente TECTONIC_CACHE_DIR ou o cache local tmp/tex-cache",
)
op = parser.parse_args()
if op.only_cached and not op.compilar:
    parser.error("--only-cached requer --compilar")
art = ARTIGO
pdf = RAIZ / "output/pdf/artigo.pdf"
m = RAIZ / "dados/manifesto.csv"
r = RAIZ / "resultados"
pg = [
    unicodedata.normalize("NFKC", s)
    for s in subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"]).decode().split("\f")
    if s.strip()
]


def simple(s):
    return " ".join(s.split())


def check(i, s):
    assert simple(s) in simple(pg[i - 1]), (i, s)


def ls(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fmt(x):
    return f"{x:.4f}".replace(".", ",")


def pct(x):
    return f"{100 * x:.2f}%".replace(".", ",")


assert len(pg) == 8
meta = json.loads((r / "selecao.json").read_text())
for sp, lb in [("treino", "Treino"), ("validacao", "Validação"), ("teste", "Teste")]:
    t = [a for a in ls(m) if a["split"] == sp]
    row = [
        lb,
        len({a["spatial_group_id"] for a in t}),
        sum(a["label"] == "0" for a in t),
        sum(a["label"] == "1" for a in t),
        f"{len(t):,}".replace(",", "."),
    ]
    check(3, " ".join(map(str, row)))
for sp in ("validacao", "teste"):
    for i in "ABCD" if sp == "validacao" else meta["teste"]:
        rows = (
            ls(r / f"validacao_{i}.csv")
            if sp == "validacao"
            else [s for s in ls(r / "teste.csv") if s["modelo"] == i]
        )
        q = Counter(s["real"] + s["prevista"] for s in rows)
        tn, fp, fn, tp = [q[k] for k in ["00", "01", "10", "11"]]
        f1 = tn / (2 * tn + fp + fn) + tp / (2 * tp + fp + fn)
        acc = (tn + tp) / len(rows)
        if sp == "validacao":
            info = json.loads((r / f"{i}.json").read_text())
            cfg = json.loads((RAIZ / "config.json").read_text())["experimentos"][i]
            label = (
                "A. Random Forest – – –"
                if i == "A"
                else f"{i}. CNN ({len(cfg['canais'])} blocos) "
                + str(cfg["lr"]).replace(".", ",")
                + " "
                + f"{info['parametros']:,}".replace(",", ".")
                + " "
                + str(info["melhor_epoca"])
            )
            check(5, f"{label} {pct(acc)} {fmt(f1)}")
        else:
            check(
                6,
                f"{i} {tn} {fp} {fn} {tp} {tn + tp} {pct(acc)} {pct(tp / (tp + fp))} {pct(tp / (tp + fn))} {fmt(f1)}",
            )
            if i == "D":
                for key in ["00", "11", "01", "10"]:
                    a = min(
                        (s for s in rows if s["real"] + s["prevista"] == key),
                        key=lambda s: int(s["point_id"]),
                    )
                    check(6, f"{a['point_id']} ({fmt(float(a['score_1']))})")
                check(8, f"{tn + tp} acertos em {len(rows)} ({pct(acc)}) e F1 macro de {fmt(f1)}")
a, b = pg[0].split("Resumo.")
a = a.split("Abstract.")[1]
b = b.split("1. Introdução")[0]
for x in (a, b):
    print("Resumo/abstract", len(x.strip().splitlines()), "linhas")
    assert len(x.strip().splitlines()) <= 10
    assert all(
        str(k) in x.replace(",", "").replace(".", "") for k in (1600, 238, 198, 209, 187, 8781, 229)
    )
for i, s in [
    (2, "6.400"),
    (2, "1.228"),
    (2, "1.600"),
    (2, "800 por classe"),
    (3, "2,934"),
    (3, "1,017"),
    (3, "1.149"),
    (3, "10.000"),
    (5, "0,8971 para 0,8543"),
    (6, "9,24"),
    (6, "22/238"),
    (6, "179 acertos e 21 erros"),
    (6, "28 dos 29"),
    (7, "90 imagens de origem"),
    (7, "83 também"),
    (7, "229 dos 238"),
    (7, pct(229 / 238)),
    (7, "2190061"),
]:
    check(i, s)
tex = (art / "main.tex").read_text()
bib = (art / "referencias.bib").read_text(encoding="utf-8")
refs = set(re.findall(r"\\ref\{([^}]+)\}", tex))
citas = set(re.findall(r"\\cite\{([^}]+)\}", tex))
assert refs == set(re.findall(r"\\label\{((?:tab|fig):[^}]+)\}", tex))
assert (
    citas == set(re.findall(r"@\w+\{(\w+),", bib)) == {"rsdd", "codigo", "dados", "breiman", "karasiak"}
)
assert len(fontes()) == 19
for tipo, ambiente, prefixo, n in [("Figura", "figure", "fig:", 6), ("Tabela", "table", "tab:", 3)]:
    assert tex.count(r"\begin{" + ambiente + "}") == sum(k.startswith(prefixo) for k in refs) == n
    assert re.findall(r"^\s*" + tipo + r" (\d+)\.", "\n".join(pg), re.MULTILINE) == list(
        map(str, range(1, n + 1))
    )


def links(arquivo):
    linhas = subprocess.check_output(["pdfinfo", "-url", arquivo], text=True).splitlines()[1:]
    return {(int(t.split()[0]), t.split()[-1]) for t in linhas}


alvos = links(pdf)
assert {url for _, url in alvos} == set(re.findall(r"\\(?:url|href)\{(https://[^}]+)\}", tex + bib))
assert len(alvos) == 7 and (6, "https://gabrielpatrola.github.io/trabalho-ia/") in alvos
assert not any("??" in s or "\ufffd" in s for s in pg)
print(
    "OK: 8 páginas, 6 figuras, 9 PNGs, 3 tabelas, 4 escores, 2 resumos, 9 referências internas, 5 itens bibliográficos e 7 destinos."
)


def renderizar(arquivo):
    return subprocess.check_output(["pdftoppm", "-scale-to", "1000", arquivo])


def conferir_compilacao(pasta, ambiente, original):
    comando = ["bash", "artigo/compilar.sh"]
    if op.only_cached:
        comando.append("--only-cached")
    subprocess.run(comando, cwd=pasta, env=ambiente, check=True)
    d = pasta / "tmp/latex"
    aux = (d / "main.aux").read_text(encoding="utf-8")
    assert refs == set(re.findall(r"\\newlabel\{((?:tab|fig):[^}]+)\}", aux))
    assert citas == set(re.findall(r"\\bibcite\{([^}]+)\}", aux))
    for nome in ("main.log", "main.blg"):
        assert not re.search(
            r"warning:|warning--|overfull|underfull|undefined|Missing character|^!|[0-9] error message",
            (d / nome).read_text(encoding="utf-8"),
            re.MULTILINE | re.IGNORECASE,
        ), nome
    novo = pasta / "output/pdf/artigo.pdf"
    assert links(novo) == alvos
    assert renderizar(novo) == original, f"Divergência visual em {pasta.name}"


if op.compilar:
    with TemporaryDirectory() as temporario:
        base = Path(temporario)
        env = os.environ.copy()
        env["TECTONIC_CACHE_DIR"] = str(
            Path(
                env.get(
                    "TECTONIC_CACHE_DIR",
                    RAIZ / "tmp/tex-cache" if op.only_cached else base / "tex-cache",
                )
            ).resolve()
        )
        shutil.copytree(art, base / "projeto/artigo")
        pacote = base / "artigo.zip"
        empacotar(pacote)
        with ZipFile(pacote) as z:
            z.extractall(base / "pacote")
        original = renderizar(pdf)
        for subdir in ("projeto", "pacote"):
            conferir_compilacao(base / subdir, env, original)
        print(
            "OK: fontes e pacote recompilados, logs sem avisos, links e páginas renderizadas iguais ao PDF arquivado."
        )
