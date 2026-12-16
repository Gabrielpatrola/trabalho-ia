"""Baixa a release fixa e extrai somente os três CSVs e recortes esperados."""
import re
import urllib.request
from zipfile import ZipFile
from comum import BRUTOS, sha

ZIP = BRUTOS / "rsdd20210130_dataset.zip"
URL = f"https://github.com/demusis/srdesmatamentos/releases/download/1.0/{ZIP.name}"
HASH = "1b4492cfe5a68ca171517c7544911326870a99159f7fafad5071fa1b75e4d7e3"


def conferir_extracao():
    """Evita atribuir o hash da release a CSVs ou PNGs locais divergentes."""
    if sha(ZIP) != HASH:
        raise ValueError("SHA-256 incorreto. Execute aquisicao.py")
    with ZipFile(ZIP) as z:
        arquivos = [n for n in z.namelist() if n in ("points.csv","imgs.csv","bands.csv")
                    or (n.startswith("Snaps/") and n.endswith(".png"))]
        for n in arquivos:
            caminho = BRUTOS/n
            if not caminho.is_file() or caminho.read_bytes() != z.read(n):
                raise ValueError(f"Arquivo diferente da release ou ausente: {n}. Execute aquisicao.py")
    return len(arquivos)


def baixar():
    if not ZIP.exists() or sha(ZIP) != HASH:
        tmp = ZIP.with_suffix(".part")
        with urllib.request.urlopen(URL, timeout=90) as resposta:
            tmp.write_bytes(resposta.read())
        if sha(tmp) != HASH:
            raise ValueError(f"SHA-256 inesperado: {sha(tmp)}")
        tmp.replace(ZIP)
    (BRUTOS / "Snaps").mkdir(exist_ok=True)
    with ZipFile(ZIP) as pacote:
        usados = set()
        for item in pacote.infolist():
            nome = item.filename
            if nome not in ("points.csv", "imgs.csv", "bands.csv") and not re.fullmatch(
                r"Snaps/\d{5}-\d{2}-\d{2}-\d{4}\.png", nome
            ):
                continue
            if nome in usados:
                raise ValueError(f"Entrada duplicada no ZIP: {nome}")
            usados.add(nome)
            destino = BRUTOS / nome
            conteudo = pacote.read(item)
            if not destino.exists() or destino.read_bytes() != conteudo:
                destino.write_bytes(conteudo)
        print(f"RSDD 1.0 | {ZIP.stat().st_size} bytes | {sha(ZIP)} | {len(usados)} arquivos")


if __name__ == "__main__":
    baixar()
