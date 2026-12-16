"""Figuras do experimento, geradas a partir das previsões e históricos."""
import os
from comum import RAIZ, MANIFESTO, RESULTADOS, FIGURAS, ler
os.environ.setdefault("MPLCONFIGDIR", str(RAIZ/"tmp"/"matplotlib"))
os.environ.setdefault("XDG_CACHE_HOME", str(RAIZ/"tmp"/"cache"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter
from PIL import Image
import numpy as np
import pandas as pd

TINTA = "#183343"
VERDE = "#086750"
LARANJA = "#ae4b22"
AZUL = "#376f9a"
plt.rcParams.update({"font.size":11, "text.color":TINTA, "axes.labelcolor":TINTA,
                     "axes.edgecolor":"#c0d0cd", "xtick.color":TINTA, "ytick.color":TINTA,
                     "axes.spines.top":False, "axes.spines.right":False,
                     "axes.titleweight":"bold", "figure.dpi":110})


def salvar(fig, nome):
    fig.savefig(FIGURAS/f"{nome}.png", dpi=190, bbox_inches="tight", pad_inches=.12, facecolor="white")
    plt.close(fig)


def matrizes():
    met = pd.read_csv(RESULTADOS/"metricas_teste.csv")
    mapa = LinearSegmentedColormap.from_list("floresta",["#f2f6f5","#0c6355"])
    fig, axs = plt.subplots(1,len(met),figsize=(12,3.45), layout="constrained")
    rotulos = ["Conservada","Desmatada"]
    for ax, m in zip(axs,met.itertuples()):
        matriz = np.array([[m.vn,m.fp],[m.fn,m.vp]])
        ax.imshow(matriz,cmap=mapa,vmin=0,vmax=max(met.suporte_0.max(),met.suporte_1.max()))
        for (i,j), v in np.ndenumerate(matriz):
            ax.text(j,i,v,ha="center",va="center",color="white" if v>70 else TINTA,
                    weight="bold",fontsize=20)
        ax.set_xticks([0,1],rotulos,fontsize=10)
        ax.set_yticks([0,1],rotulos,fontsize=10)
        ax.set_xlabel("Classe prevista",labelpad=8)
        ax.set_ylabel("Classe real",labelpad=6)
        nome = {"A":"Random Forest","B":"CNN de 2 blocos","C":"CNN de 2 blocos","D":"CNN de 3 blocos"}[m.modelo]
        ax.set_title(f"{m.modelo}  ·  {nome}",pad=10,fontsize=13)
    salvar(fig,"matrizes")


def curvas():
    fig, axs = plt.subplots(1,2,figsize=(11.2,3.6), layout="constrained")
    for i, cor, texto in zip("BCD",[AZUL,LARANJA,VERDE],["B  ·  2 blocos","C  ·  LR menor","D  ·  3 blocos"]):
        h = pd.read_csv(RESULTADOS/f"historico_{i}.csv")
        ep = ler(RESULTADOS/f"{i}.json")["melhor_epoca"]
        for ax,campo in zip(axs,["f1_macro","perda_validacao"]):
            ax.plot(h.epoca,h[campo],color=cor,label=texto,lw=2)
            ax.scatter(ep,h.loc[h.epoca==ep,campo],color=cor,s=60,edgecolors="white",zorder=5)
    for ax,titulo in zip(axs,["F1 macro na validação","Entropia cruzada na validação"]):
        ax.set_title(titulo, loc="left",pad=12)
        ax.grid(axis="y",alpha=.24)
        ax.set_xlabel("Época")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f"{v:.2f}".replace(".",",")))
    axs[0].legend(frameon=False,fontsize=9,loc="lower right")
    salvar(fig,"curvas")


def galeria():
    escolha = ler(RESULTADOS/"selecao.json")["principal"]
    dados = pd.read_csv(RESULTADOS/"teste.csv")
    dados = dados[dados.modelo == escolha].sort_values("point_id")
    caminhos = pd.read_csv(MANIFESTO).set_index("sample_id").image_path
    tipos = [(0,0,"Conservada correta"), (1,1,"Desmatada correta"),
             (0,1,"Falso positivo"), (1,0,"Falso negativo")]
    fig, axs = plt.subplots(3,4,figsize=(11,8.8))
    fig.subplots_adjust(wspace=.15, hspace=.35,top=.90,bottom=.09,left=.04,right=.96)
    selecao = []
    for j,(real,prev,titulo) in enumerate(tipos):
        cor = VERDE if real == prev else LARANJA
        casos = dados[(dados.real == real)&(dados.prevista == prev)].head(3)
        for ax in axs[:,j]:
            ax.set_axis_off()
        if casos.empty:
            axs[0,j].text(.5,.5,"Sem ocorrências",ha="center",va="center")
        axs[0,j].set_title(titulo,color=cor,fontsize=13,pad=12)
        for ax,m in zip(axs[:,j],casos.itertuples()):
            selecao.append(m.sample_id)
            with Image.open(RAIZ/caminhos[m.sample_id]) as img:
                ax.imshow(img,interpolation="nearest")
            legenda = f"Ponto {m.point_id:05d}  ·  {m.score_1:.3f}".replace(".",",")
            ax.text(.5,-.12,legenda,ha="center",transform=ax.transAxes,fontsize=11)
    dados.set_index("sample_id").loc[selecao].to_csv(RESULTADOS/"galeria.csv")
    fig.text(.5,.008,"Os valores representam o escore de Desmatada. Em cada coluna, os três menores IDs disponíveis.",
             ha="center",fontsize=11)
    salvar(fig,"galeria")


def gerar():
    matrizes()
    curvas()
    galeria()


if __name__ == "__main__":
    gerar()
