"""Fluxo reexecutável. A verificação rápida não altera os pesos nem mede desempenho."""
import argparse
import subprocess
import sys
import shutil
import tempfile
from comum import RAIZ, RESULTADOS, MANIFESTO, CONFIG, ler


def executar(*args):
    print(">", *args, flush=True)
    subprocess.run([sys.executable, *args], cwd=RAIZ, check=True)


def verificar():
    import numpy as np
    import pandas as pd
    from PIL import Image
    from inferencia import carregar, prever
    from auditoria import verificar_vinculos
    verificar_vinculos()
    m = carregar()
    dados = pd.read_csv(MANIFESTO).set_index("sample_id")
    t = pd.read_csv(RESULTADOS/"teste.csv")
    row = t[t.modelo == m.id].iloc[0]
    with Image.open(RAIZ/dados.loc[row.sample_id,"image_path"]) as imagem:
        s = prever(m, imagem)
    np.testing.assert_allclose(s,[row.score_0,row.score_1],atol=1e-6,rtol=1e-5)
    print("Verificação rápida sem treino ou nova avaliação. Recarga e inferência conferidas:", m.nome)


def reproduzir():
    """Isola um novo treino para preservar os arquivos que fundamentam a apresentação."""
    raiz = RAIZ/"reproducoes"
    raiz.mkdir(exist_ok=True)
    destino = tempfile.mkdtemp(prefix="rsdd-",dir=raiz)
    from pathlib import Path
    from aquisicao import ZIP
    destino = Path(destino)
    for arquivo in [*RAIZ.glob("*.py"), RAIZ/"requirements.txt", RAIZ/"config.json"]:
        shutil.copy2(arquivo, destino)
    for pasta in ("tests", ".streamlit"):
        shutil.copytree(RAIZ/pasta, destino/pasta, ignore=shutil.ignore_patterns("__pycache__"))
    if ZIP.exists():
        (destino/"dados"/"brutos").mkdir(parents=True)
        shutil.copy2(ZIP, destino/"dados"/"brutos"/ZIP.name)
    print("Nova execução isolada em",destino,flush=True)
    subprocess.run([sys.executable,"pipeline.py"],cwd=destino,check=True)


def main():
    parser = argparse.ArgumentParser()
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--nova-execucao", action="store_true", help="treina em nova pasta, preservando a entrega")
    grupo.add_argument("--rapido", action="store_true", help="verifica pesos e uma inferência existentes")
    args = parser.parse_args()
    ler(CONFIG)  # rejeita alternativas apenas declaradas no JSON
    if args.nova_execucao:
        reproduzir()
        return
    if args.rapido:
        verificar()
        return
    executar("aquisicao.py")
    # Uma avaliação já concluída é evidência. Falhas de integridade interrompem
    # a conferência em vez de provocar um novo ajuste sobre seus arquivos.
    if (RESULTADOS/"avaliacao.json").exists() or (RAIZ/"docs/auditoria_revisao.json").exists():
        verificar()
        executar("preparacao.py","--conferir")
        executar("auditoria.py", *(["--conferir"] if (RAIZ/"docs/auditoria_revisao.json").exists() else []))
        executar("-m","pytest","-q")
        return
    executar("preparacao.py")
    from treino import valido, assinatura
    piloto = RESULTADOS/"piloto.json"
    if (not valido("B") and (not piloto.exists() or ler(piloto)["entradas"] != assinatura())):
        executar("treino.py","--piloto")
    executar("treino.py","A","B")
    executar("treino.py","C","D")
    executar("avaliacao.py","selecao")
    executar("avaliacao.py","teste")
    executar("graficos.py")
    executar("-m","pytest","-q")


if __name__=="__main__":
    main()
