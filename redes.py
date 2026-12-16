"""O único dado de entrada das redes e do extrator de cor é um lote de pixels RGB."""
import numpy as np
import torch
from torch import nn


def tensor(rgb, pre):
    if (rgb.dtype != np.uint8 or rgb.ndim != 4 or
            rgb.shape[1:] != (pre["altura"], pre["largura"], 3)):
        raise ValueError("Use um lote de recortes RGB uint8 de 20 × 20 pixels")
    return torch.from_numpy(rgb).permute(0, 3, 1, 2).contiguous().float() / pre["escala"]


def cores(rgb, bins):
    """16 frequências por canal, depois médias e desvios populacionais na escala 0–1."""
    canais = rgb.reshape(len(rgb), -1, 3)
    h = np.stack([np.concatenate([np.histogram(c, bins=bins, range=(0,256))[0]
                                   for c in img.T]) for img in canais])
    return np.column_stack((h / canais.shape[1], canais.mean(1) / 255, canais.std(1) / 255))


def criar_rede(cfg, id_modelo):
    parametros = cfg["cnn"]
    canais = cfg["experimentos"][id_modelo]["canais"]
    camadas = []
    entrada = 3
    for saida in canais:
        camadas.extend([nn.Conv2d(entrada, saida, parametros["kernel"], padding=parametros["padding"]),
                        nn.ReLU(), nn.MaxPool2d(parametros["pool"])])
        entrada = saida
    return nn.Sequential(*camadas, nn.AdaptiveAvgPool2d(1), nn.Flatten(),
                         nn.Dropout(parametros["dropout"]), nn.Linear(entrada, len(cfg["classes"])))
