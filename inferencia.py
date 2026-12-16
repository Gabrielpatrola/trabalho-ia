"""Inferência local em CPU. Compartilhada pela avaliação, CLI e pelo Streamlit."""
from dataclasses import dataclass
from pathlib import Path
import numpy as np
import torch
from PIL import Image
from comum import MODELOS, RESULTADOS, ler, sha
from redes import criar_rede, tensor


@dataclass
class Modelo:
    id: str
    nome: str
    rede: torch.nn.Module
    config: dict


def carregar(id_modelo=None):
    if id_modelo is None:
        selecao = ler(RESULTADOS / "selecao.json")
        id_modelo = selecao["principal"]
        esperado = selecao["checkpoints"][id_modelo]
    else:
        if id_modelo not in ("B","C","D"):
            raise ValueError("CNN desconhecida")
        esperado = ler(RESULTADOS / f"{id_modelo}.json")["sha256_checkpoint"]
    path = MODELOS / f"{id_modelo}.pt"
    if sha(path) != esperado:
        raise ValueError(f"Integridade dos pesos de {id_modelo} não confere.")
    ck = torch.load(path, map_location="cpu", weights_only=True)
    cfg = ck["config"]
    rede = criar_rede(cfg, id_modelo)
    rede.load_state_dict(ck["pesos"])
    return Modelo(id_modelo, cfg["experimentos"][id_modelo]["nome"], rede.eval(), cfg)


@torch.inference_mode()
def prever_lote(modelo, rgb):
    x = tensor(rgb, modelo.config["preprocessamento"])
    return modelo.rede(x).softmax(1).numpy()


def prever(modelo, imagem):
    if imagem.mode != "RGB" or imagem.size != (20,20):
        raise ValueError("A entrada deve ser RGB de 20 × 20 pixels")
    return prever_lote(modelo, np.array(imagem)[None])[0]


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("png", type=Path)
    parser.add_argument("--modelo", choices=list("BCD"))
    args = parser.parse_args()
    m = carregar(args.modelo)
    with Image.open(args.png) as img:
        scores = prever(m, img)
    print(m.nome, m.config["classes"][scores.argmax()], scores.tolist())
