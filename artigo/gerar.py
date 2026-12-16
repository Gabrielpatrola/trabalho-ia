"""Gera as linhas das tabelas e os arquivos das figuras da execução arquivada."""
import csv
from hashlib import sha256
import json
import os
from pathlib import Path

a = Path(__file__).resolve().parent
raiz = a.parent
r = raiz/"resultados"
fig = a/"figuras"
fig.mkdir(exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR",str(raiz/"tmp"/"matplotlib"))
os.environ.setdefault("XDG_CACHE_HOME",str(raiz/"tmp"/"cache"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from PIL import Image


def linhas(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def ler(path):
    return json.loads(path.read_text(encoding="utf8"))


def br(x, n=4):
    return f"{float(x):.{n}f}".replace(".",",")


def tabela(nome, dados):
    (a/(nome+".tex")).write_text("".join(" & ".join(map(str,linha))+r" \\"+"\n" for linha in dados)+("\\bottomrule\n" if nome != "casos" else ""), encoding="utf8")


sel=ler(r/"selecao.json")
if sel["principal"]!="D" or sel["teste"]!=["A","B","D"] or sha256((r/"teste.csv").read_bytes()).hexdigest()!="bf39a0866f2e2bc814dfa51f5eb6d9145a197f3e29c2cfa1cc1f0b7b8ea3ed09":
    raise ValueError("Execução diferente da discutida no texto. Reveja os números e os exemplos.")
div=ler(r/"auditoria.json")["particoes"]
tabela("particoes",[[nome, d["grupos"],d["conservada"],d["desmatada"],f'{d["total"]:,}'.replace(",",".")]
                    for nome,d in zip(["Treino","Validação","Teste"],(div[k] for k in ["treino","validacao","teste"]))])
cfg=ler(raiz/"config.json")["experimentos"]
nomes={"A":"A. Random Forest","B":"B. CNN (2 blocos)","C":"C. CNN (2 blocos)","D":"D. CNN (3 blocos)"}
val=[]
for m in linhas(r/"metricas_validacao.csv"):
    i=m["modelo"]
    lr=str(cfg[i]["lr"]).replace(".",",") if i!="A" else "--"
    n=f'{int(float(m["parametros"])):,}'.replace(",",".") if i!="A" else "--"
    ep=int(float(m["melhor_epoca"])) if i!="A" else "--"
    val.append([nomes[i],lr,n,ep,br(100*float(m["acuracia"]),2)+r"\%",br(m["f1_macro"])])
tabela("validacao",val)
teste=[]
for m in linhas(r/"metricas_teste.csv"):
    teste.append([m["modelo"],m["vn"],m["fp"],m["fn"],m["vp"],int(m["vn"])+int(m["vp"])]+
                 [br(100*float(m[k]),2)+r"\%" for k in ("acuracia","precisao_1","recall_1")]+[br(m["f1_macro"])])
tabela("teste",teste)
dados=[m for m in linhas(r/"teste.csv") if m["modelo"]==sel["principal"]]
dados.sort(key=lambda d:int(d["point_id"]))
galeria=[[],[],[]]
for classe,descricao in zip(["00","11","01","10"],["Conservada","Desmatada","Falso positivo","Falso negativo"]):
    m=next(d for d in dados if d["real"]+d["prevista"]==classe)
    ponto=m["point_id"]
    png=fig/f"p{ponto}.png"
    with Image.open(raiz/"dados"/"brutos"/"Snaps"/(m["sample_id"]+".png")) as im:
        im.resize((400,400),Image.Resampling.NEAREST).save(png)
    galeria[0].append(r"\includegraphics[width=2.85cm]{figuras/"+png.name+"}")
    galeria[1].append(descricao)
    galeria[2].append(f'{ponto} ({br(m["score_1"])})')
tabela("casos",galeria)

# Figuras construídas a partir dos exemplos, dos pesos e dos registros arquivados.
import datetime
import math
import sys
import numpy as np
import torch
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from scipy.sparse.csgraph import minimum_spanning_tree
from sklearn.metrics.pairwise import haversine_distances
sys.path.insert(0,str(raiz))
from inferencia import carregar
from redes import tensor, cores

tinta="#172e3f"
azul="#2248b4"
verde="#09765c"
laranja="#ae4819"
cores_rede={'A':verde,'B':'#434e66','C':laranja,'D':'#153eb6'}
plt.rcParams.update({"font.size":9.3,"font.family":"DejaVu Sans","axes.spines.top":False,
    "axes.spines.right":False,"text.color":tinta,"axes.labelcolor":tinta,"xtick.color":tinta,
    "ytick.color":tinta,"axes.edgecolor":"#96aab4","axes.titleweight":"bold","axes.titlesize":10,
    "xtick.labelsize":8.7,"ytick.labelsize":8.7,"legend.fontsize":8.6,"axes.axisbelow":True})
def salvar(f,nome):
    f.savefig(fig/(nome+".png"),dpi=300,bbox_inches="tight",pad_inches=.04,facecolor="white")
    plt.close(f)

def painel(ax, titulo):
    ax.set_title(titulo,loc='left',pad=6)

def imagem(nome):
    with Image.open(raiz/'dados'/'brutos'/'Snaps'/(nome+'.png')) as im:
        assert im.mode=='RGB' and im.size==(20,20)
        return np.asarray(im).copy()

def recorte(ax, amostra):
    ax.imshow(imagem(amostra),interpolation='nearest')
    ax.set_axis_off()

amostras=linhas(raiz/'dados'/'manifesto.csv')
por_id={int(x['point_id']):x for x in amostras}
imgs=linhas(raiz/'dados'/'brutos'/'imgs.csv')
datas={}
for row in imgs:
    dia=datetime.date(*(int(row[k]) for k in ('Year','Month','Day')))
    datas[(int(row["PointId"]),dia)]=row["ImageId (Earth Explorer)"]
serie=sorted(dia for pid,dia in datas if pid==14)
assert len(serie)==4 and por_id[14]['date']==serie[-1].isoformat()
# Quatro capturas do mesmo ponto do conjunto de treino. A data final é destacada.
f,axs=plt.subplots(1,4,figsize=(5.86,1.55))
f.subplots_adjust(left=.005,right=.995,bottom=.15,top=.99,wspace=.095)
for j,(ax,dia) in enumerate(zip(axs,serie)):
    recorte(ax,f'00014-{dia:%d-%m-%Y}')
    ax.text(.5,-.065,dia.strftime('%d/%m/%Y'),ha='center',va='top',transform=ax.transAxes,
            color=azul if j==3 else tinta,weight='bold' if j==3 else 'normal',fontsize=10)
salvar(f,'serie')

# Distribuição em graus e maior grupo em coordenadas locais aproximadas.
f,(ax,bx)=plt.subplots(1,2,figsize=(5.92,2.86),gridspec_kw={"width_ratios":[1.26,1]})
f.subplots_adjust(left=.08,right=.99,bottom=.22,top=.86,wspace=.4)
painel(ax,'a) Pontos em Mato Grosso')
painel(bx,'b) Maior grupo')
lat,lon=np.array([(float(r['latitude']),float(r['longitude'])) for r in amostras]).T
grupos=np.array([int(r["spatial_group_id"]) for r in amostras])
maior=int(np.bincount(grupos).argmax())
g=(grupos==maior)
ax.set_xlim(-62,-50)
ax.set_ylim(-18,-8.5)
ax.set_xticks([-61,-58,-55,-52])
ax.set_yticks([-17,-15,-13,-11,-9])
ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")
ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:str(int(-v))+"°O"))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:str(int(-v))+"°S"))
ax.grid(alpha=.3)
ax.set_aspect(1/math.cos(math.radians(np.mean(lat))))
for sp,nome,cor,mar,tam in [('treino','Treino',verde,'o',5),('validacao','Validação',laranja,'^',10),('teste','Teste',azul,'s',7)]:
    mask=[row['split']==sp for row in amostras]
    ax.scatter(lon[mask],lat[mask],s=tam,marker=mar,c=cor,alpha=.8,linewidths=0,label=nome)
ax.scatter(lon[g].mean(),lat[g].mean(),s=95,facecolors='none',edgecolors=tinta,linewidths=1.15)
assert g.sum()==13 and {m['split'] for m,mask in zip(amostras,g) if mask}=={'treino'}
terra=6371.0088
xy=np.radians(np.column_stack((lat[g],lon[g])))
dist=haversine_distances(xy)*terra
arv=minimum_spanning_tree(dist).tocoo()
assert arv.data.max()<=1 and len(arv.data)==12
x=terra*(xy[:,1]-xy[:,1].mean())*np.cos(xy[:,0].mean())
y=terra*(xy[:,0]-xy[:,0].mean())
for i,j in zip(arv.row,arv.col):
    bx.plot([x[i],x[j]],[y[i],y[j]],color='#335568',lw=1.25,zorder=1)
bx.scatter(x,y,s=32,color=verde,edgecolors='white',linewidths=.6,zorder=2)
bx.set(ylim=(-2.12,1.34),xlabel='Leste (km)',ylabel='Norte (km)')
bx.set_aspect('equal',adjustable='datalim')
bx.set_xticks([-1,0,1])
bx.set_yticks([-2,-1,0,1])
bx.grid(alpha=.3)
f.legend(handles=[Line2D([0],[0],marker=m,ls='',markersize=5,color=c,label=l)
    for m,c,l in [('o',verde,'Treino'),('^',laranja,'Validação'),('s',azul,'Teste')]],
    loc='lower center',ncol=3,frameon=False,bbox_to_anchor=(.5,-.075),handletextpad=.15)
salvar(f,'espaco')

# Atributos calculados para o mesmo PNG de treino. Mostra os quatro primeiros
# canais convolucionais após a ReLU, antes da redução espacial, em escala comum.
torch.set_num_threads(2)
modelo=carregar()
img=imagem(por_id[14]['sample_id'])
h=cores(img[None],16)[0,:48].reshape(3,16)
with torch.inference_mode():
    ativ=modelo.rede[:2](tensor(img[None],modelo.config['preprocessamento']))[0,:4].numpy()
assert ativ.shape==(4,20,20)
f=plt.figure(figsize=(5.9,3.55))
ax=f.add_axes([.006,.535,.255,.415])
ax.imshow(img,interpolation="nearest")
ax.set_axis_off()
painel(ax,"a) Recorte RGB")
bx=f.add_axes([.395,.59,.575,.345])
painel(bx,"b) Histogramas de cor")
for hst,co,ls in zip(h,['#b03529','#0a7b56','#2949af'],['-','--',':']):
    bx.stairs(hst*100,edges=np.arange(17)*16,linewidth=1.5,color=co,linestyle=ls)
bx.set_xticks([0,64,128,192,255])
bx.set_xlim(0,256)
bx.set_ylim(bottom=0)
bx.set_ylabel('Pixels (%)')
bx.set_xlabel("Intensidade",labelpad=1)
bx.grid(axis='y',alpha=.3)
bx.legend(['R','G','B'],loc='upper right',frameon=False,ncol=3,handlelength=1.25,
          columnspacing=.7,handletextpad=.3,bbox_to_anchor=(1.04,1.03),fontsize=8.5)
f.text(.007,.418,'c) Respostas dos quatro primeiros filtros da CNN D',weight='bold',fontsize=10)
for j,mat in enumerate(ativ):
    ax=f.add_axes([.005+j*.223,.04,.201,.333])
    im=ax.imshow(mat,interpolation='nearest',cmap='viridis',vmin=0,vmax=1.1)
    ax.set_axis_off()
    ax.text(.5,-.055,'Filtro '+str(j+1),ha='center',va='top',transform=ax.transAxes,fontsize=9)
cb=f.colorbar(im,cax=f.add_axes([.902,.04,.019,.333]),ticks=[0,.5,1])
cb.ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:br(x,1)))
cb.ax.tick_params(labelsize=8.5)
salvar(f,'representacoes')

# Curvas observadas em todas as épocas. Os marcadores identificam a seleção pelo F1.
f,(ax,bx)=plt.subplots(2,1,figsize=(5.86,3.14),sharex=True,layout='constrained')
for i,estilo,marca in zip("BCD",["-","--","-"],["s","^","o"]):
    dados=linhas(r/f"historico_{i}.csv")
    epocas=[int(d["epoca"]) for d in dados]
    valores=[float(d["f1_macro"]) for d in dados]
    e=ler(r/f"{i}.json")["melhor_epoca"]
    ax.plot(epocas,valores,color=cores_rede[i],ls=estilo,lw=1.5,label=f"CNN {i}",marker=marca,
            markevery=[e-1],markersize=6,markeredgecolor='white',markeredgewidth=.6)
painel(ax,"a) F1 macro de validação")
ax.set(xlim=(.5,30.5),ylim=(.70,.915),yticks=[.70,.75,.80,.85,.90])
ax.legend(loc="lower right",frameon=False,ncol=3,columnspacing=1,handletextpad=.4)
painel(bx,"b) Perda da CNN D por época")
dados=linhas(r/"historico_D.csv")
for k,leg,cor,estilo in [('perda_treino','Treino',verde,'--'),('perda_validacao','Validação',azul,'-')]:
    bx.plot(epocas,[float(d[k]) for d in dados],label=leg,color=cor,ls=estilo,lw=1.6)
bx.set(xticks=[1,5,10,15,20,25,30],yticks=[.30,.40,.50,.60,.70],xlabel='Época')
bx.set_ylim(.255,.73)
bx.legend(loc="upper right",ncol=2,frameon=False)
for eixo in (ax,bx):
    eixo.yaxis.set_major_formatter(FuncFormatter(lambda v,_:br(v,2)))
    eixo.grid(axis='y',alpha=.35)
salvar(f,'curvas')

# As linhas representam o RSDD e as colunas, a previsão. Mesma escala para A, B e D.
f,axs=plt.subplots(1,3,figsize=(5.88,1.94))
f.subplots_adjust(top=.795,bottom=.15,left=.105,right=.985,wspace=.25)
cmap=LinearSegmentedColormap.from_list('seq',['#f2f7fa','#124b67'])
for ax,m,nome in zip(axs,linhas(r/'metricas_teste.csv'),['A. Random Forest','B. Dois blocos','D. Três blocos']):
    matriz=np.array([int(m[k]) for k in ('vn','fp','fn','vp')]).reshape(2,2)
    ax.imshow(matriz,vmin=0,vmax=119,cmap=cmap)
    ax.set_title(nome,fontsize=9.5,pad=7)
    ax.set_xticks([0,1],['C','D'])
    ax.set_yticks([0,1],['C','D'])
    ax.tick_params(length=0)
    for (row,col),v in np.ndenumerate(matriz):
        ax.text(col,row,str(v),ha='center',va='center',weight='bold',fontsize=13,
                color='white' if v>=75 else tinta)
    for sp in ax.spines.values():sp.set_visible(False)
axs[0].set_ylabel('Referência')
axs[1].set_xlabel('Classe prevista',labelpad=2)
salvar(f,'matrizes')

# O par de treino e teste mais próximo entre os que têm a mesma imagem de origem.
def cena(row):
    return datas[(int(row['point_id']),datetime.date.fromisoformat(row['date']))]
ids=np.array([cena(m) for m in amostras])
partes=np.array([m['split'] for m in amostras])
it=np.where(partes=='treino')[0]
iu=np.where(partes=='teste')[0]
# A unidade da contagem muda de imagens de origem para recortes.
origens_treino=set(ids[it])
origens_teste=set(ids[iu])
sem_treino=origens_teste - origens_treino
assert (len(origens_teste),len(origens_teste & origens_treino))==(90,83)
assert np.isin(ids[iu],ids[it]).sum()==229
assert len(sem_treino & set(ids[partes=='validacao']))==1
pos=np.radians(np.column_stack((lat,lon)))
d=haversine_distances(pos[it],pos[iu])*terra
d[ids[it,None]!=ids[iu]]=np.inf
i,j=np.unravel_index(d.argmin(),d.shape)
par=[amostras[it[i]],amostras[iu[j]]]
assert [int(v['point_id']) for v in par]==[3654,3649] and br(d[i,j],2)=="1,05"
assert cena(par[0])==cena(par[1])=='2190061'
# Figura 6. A posição é calculada a partir das coordenadas dos dois pontos.
# A escala gráfica vale apenas para a vista central, não para os PNGs ampliados.
assert par[0]['spatial_group_id'] != par[1]['spatial_group_id']
assert {v['date'] for v in par} == {'2017-09-24'}
coords=pos[[it[i],iu[j]]]
norte=terra*(coords[:,0]-coords[:,0].mean())
leste=terra*(coords[:,1]-coords[:,1].mean())*np.cos(coords[:,0].mean())
f,(esq,local,dir_)=plt.subplots(1,3,figsize=(5.86,2.12))
f.subplots_adjust(left=.005,right=.995,wspace=.105,bottom=.02,top=.87)
local.set(xlim=(-.70,.70),ylim=(-.70,.70),aspect='equal')
local.set_xticks([])
local.set_yticks([])
local.set_facecolor('#f2f6f8')
for sp in local.spines.values():
    sp.set_visible(False)
local.set_title('Posição relativa',pad=7)
local.plot(leste,norte,color='#536b7a',ls=(0,(3,2)),lw=1.2,zorder=1)
local.text(-.055,0,br(d[i,j],2)+' km',ha='right',va='center',fontsize=10,weight='bold')
for k,(ax,rotulo,cor,simbolo) in enumerate(((esq,'Treino',verde,'o'),(dir_,'Teste',azul,'s'))):
    row=par[k]
    recorte(ax,row['sample_id'])
    ax.set_title(f'{rotulo} · {row["point_id"]}',color=cor,pad=7)
    local.scatter(leste[k],norte[k],marker=simbolo,s=64,color=cor,
                  edgecolors='white',linewidths=.9,zorder=3)
    local.annotate(row['point_id'],(leste[k],norte[k]),xytext=(8,0),
                   textcoords='offset points',va='center',color=cor,weight='bold')
local.text(.52,.51,'N',ha='center',va='center',fontsize=9,weight='bold')
local.annotate('',xy=(.52,.43),xytext=(.52,.14),
               arrowprops=dict(arrowstyle='-|>',lw=1.1,color=tinta))
local.plot([-.60,-.60,-.10,-.10],[-.53,-.58,-.58,-.53],lw=1.1,color=tinta)
local.text(-.35,-.49,'500 m',ha='center',va='bottom',fontsize=8.5)
salvar(f,'cena')

# Comparação pareada sobre os mesmos pontos. Os totais são os do texto do artigo.
pred={i:{x["sample_id"]: x["real"]==x["prevista"] for x in linhas(r/"teste.csv") if x["modelo"]==i}
      for i in ('A','B','D')}
from collections import Counter
assert pred['A'].keys()==pred['D'].keys()==pred['B'].keys()
pares=Counter((pred['A'][k],pred['D'][k]) for k in pred['A'])
assert pares=={(True,True):179,(False,True):30,(True,False):8,(False,False):21}
pares_bd=Counter((pred['B'][k],pred['D'][k]) for k in pred['B'])
assert pares_bd=={(True,True):197,(False,True):12,(True,False):1,(False,False):28}
