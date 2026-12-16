"""Monta o pacote de fontes da revisão SBC sem incluir compilações anteriores."""

import argparse
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

RAIZ = Path(__file__).resolve().parents[1]
ARTIGO = RAIZ / "artigo"
PADRAO = RAIZ / "output/fontes/Artigo-RSDD-SBC-revisado.zip"


def fontes():
    nomes = {"main.tex", "referencias.bib", "sbc-template.sty", "sbc.bst", "README.md", "compilar.sh"}
    texto = (ARTIGO / "main.tex").read_text(encoding="utf-8")
    fragmentos = set(re.findall(r"\\input\{([^}]+)\}", texto))
    if fragmentos != {"particoes.tex", "validacao.tex", "teste.tex", "casos.tex"}:
        raise ValueError(f"Fragmentos inesperados na revisão SBC: {fragmentos}")
    for nome in sorted(fragmentos):
        texto += "\n" + (ARTIGO / nome).read_text(encoding="utf-8")
    imagens = set(re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", texto))
    if len(imagens) != 9 or not all(re.fullmatch(r"figuras/[\w-]+\.png", n) for n in imagens):
        raise ValueError(f"Esperados os nove PNGs da revisão SBC: {imagens}")
    arquivos = [ARTIGO / n for n in sorted(nomes | fragmentos | imagens)]
    for arquivo in arquivos:
        if not arquivo.is_file():
            raise FileNotFoundError(arquivo)
    return arquivos


def empacotar(destino):
    arquivos = fontes()
    destino.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(destino, "x", ZIP_DEFLATED) as pacote:
        for item in arquivos:
            pacote.write(item, item.relative_to(RAIZ))
    with ZipFile(destino) as pacote:
        if pacote.testzip() or len(pacote.namelist()) != len(arquivos):
            raise ValueError("Falha de integridade no ZIP")
        for item in arquivos:
            if pacote.read(item.relative_to(RAIZ).as_posix()) != item.read_bytes():
                raise ValueError(f"Conteúdo divergente: {item}")
    print(f"{len(arquivos)} arquivos conferidos em {destino}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, default=PADRAO, help="novo ZIP, sem sobrescrever")
    args = parser.parse_args()
    if args.saida.exists():
        parser.error("O pacote já existe. Escolha outro arquivo com --saida.")
    empacotar(args.saida)
