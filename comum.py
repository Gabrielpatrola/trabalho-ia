"""Caminhos e serialização compartilhados. Execute os comandos na raiz do projeto."""
import hashlib
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
DADOS = RAIZ / "dados"
BRUTOS = DADOS / "brutos"
MANIFESTO = DADOS / "manifesto.csv"
RESULTADOS = RAIZ / "resultados"
MODELOS = RAIZ / "modelos"
FIGURAS = RAIZ / "figuras"
CONFIG = RAIZ / "config.json"
for pasta in (BRUTOS, RESULTADOS, MODELOS, FIGURAS):
    pasta.mkdir(exist_ok=True, parents=True)


def sha(arquivo):
    return hashlib.sha256(Path(arquivo).read_bytes()).hexdigest()


def gravar(path, dados):
    path.write_text(json.dumps(dados, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf8")


def ler(path):
    obj = json.loads(path.read_text(encoding="utf8"))
    if path == CONFIG:
        validar_protocolo(obj)
    return obj


def validar_protocolo(cfg):
    """Campos declarativos da tarefa não são opções de outros algoritmos."""
    fixos = {
        "classes": ["Conservada", "Desmatada"],
        "classe_positiva": 1, "classe_ponto_para_rotulo": {"0": 0, "2": 1},
        "preprocessamento": {"modo":"RGB", "largura":20, "altura":20, "escala":255, "aumento":False},
        "decisao": "argmax na ordem 0, 1",
        "checkpoint": "Maior F1 macro de validação, menor perda de validação e depois época mais antiga.",
        "selecao": "Maior F1 macro de validação. Empate entre configurações favorece a primeira letra."
    }
    indevidos = [k for k,valor in fixos.items() if cfg.get(k)!=valor]
    for campo, esperado in (("otimizador","Adam"),("perda","CrossEntropyLoss")):
        if cfg["cnn"].get(campo)!=esperado:
            indevidos.append(campo)
    if indevidos:
        raise ValueError("Protocolo não implementado para " + ", ".join(indevidos))
