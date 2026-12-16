"""Guia A4 para consulta durante a fala. Usa o cronograma que consta nas notas."""
import json
import os
from pathlib import Path
import re

DIR = Path(__file__).resolve().parent
ROOT = DIR.parent
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "tmp/matplotlib"))
import matplotlib
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph


def ler(arquivo):
    return json.loads((ROOT / arquivo).read_text(encoding="utf-8"))


def numero(n, casas=0):
    return f"{n:,.{casas}f}".translate(str.maketrans(".,", ",."))


def calcular(s):
    m, seg = map(int, s.split(":"))
    return 60 * m + seg


roteiro = (DIR / "roteiro.md").read_text(encoding="utf-8")
tempos = re.findall(r"\*\*(\d+:\d+) a (\d+:\d+) \((\d+:\d+)\)\*\*", roteiro)
assert len(tempos) == 10 and calcular(tempos[-1][1]) == 810
for i,(ini,fim,duracao) in enumerate(tempos):
    assert calcular(ini) == (calcular(tempos[i-1][1]) if i else 0)
    assert calcular(fim)-calcular(ini) == calcular(duracao)

config=ler("config.json")
d=ler("resultados/auditoria.json")
audit=ler("docs/auditoria_revisao.json")
modelo={m["modelo"]:m for m in ler("resultados/avaliacao.json")["resultados"]}
v=ler("resultados/D.json")
rede=modelo["D"]
certos = lambda m: m["vn"]+m["vp"]
nt=d["particoes"]["teste"]["total"]
cor=HexColor
azul="#204AC6"
marinho="#15283F"
muted="#425870"
for nome,arquivo in [("Normal","DejaVuSans"),("Destaque","DejaVuSans-Bold")]:
    font=Path(matplotlib.get_data_path())/"fonts"/"ttf"/(arquivo+".ttf")
    pdfmetrics.registerFont(TTFont(nome,str(font)))
pdfmetrics.registerFontFamily("Normal",normal="Normal",bold="Destaque")
W,H=A4
c=Canvas(str(DIR/"guia.pdf"),pagesize=A4,invariant=True)
c.setTitle("RSDD | Guia de fala para 15 de dezembro")
c.setAuthor("Gabriel Almeida")


def texto(x,y,t,tam=10,fonte="Normal",tinta=marinho,direita=False):
    c.setFillColor(cor(tinta))
    c.setFont(fonte,tam)
    (c.drawRightString if direita else c.drawString)(x,H-y,t)


def par(x,y,w,t,tam=10.3,esp=14):
    p=Paragraph(t,ParagraphStyle("fala",fontName="Normal",textColor=cor(marinho),fontSize=tam,leading=esp))
    _,h=p.wrap(w,300)
    p.drawOn(c,x,H-y-h)
    return h


def traco(y):
    c.setStrokeColor(cor("#C8D5E8"))
    c.setLineWidth(.55)
    c.line(35,H-y,W-35,H-y)


texto(35,32,"UFMT    /    PPGCOMP    /    15 DE DEZEMBRO",9,"Destaque",azul)
texto(W-35,32,"GABRIEL ALMEIDA",9,"Destaque",muted,True)
traco(43)
texto(35,75,"Guia de fala",23,"Destaque")
texto(W-35,74,"13 min 30 s de fala e demonstração",11,"Destaque",azul,True)
texto(35,97,"Classificação de recortes Sentinel-2 no RSDD",11.5,"Normal",muted)
texto(W-35,97,"Limite de 15 min",10,"Destaque",muted,True)
texto(35,123,"INÍCIO",9,"Destaque",azul)
texto(102,123,"SLIDE",9,"Destaque",azul)
texto(215,123,"O QUE EXPLICAR",9,"Destaque",azul)
top=132
falas=[
("Abertura","A aplicação recebe um recorte de satélite de Mato Grosso e indica se a área aparece conservada ou desmatada."),
("Pergunta","A CNN acerta mais que a floresta? Embaralhar os pixels manteria o histograma, mas mudaria a vizinhança."),
("Dados",f"<b>{numero(d['imagens'])} imagens, {numero(d['pontos'])} pontos.</b> O ponto de classe 2 termina desmatado. Escolha pela data completa. Pelo nome, 1.228 escolhas mudariam."),
("Divisão",f"DBSCAN com raio de 1 km. Treino com 1.119, validação com 243 e teste com {nt}. Os grupos evitam vizinhos a até 1 km em partições diferentes."),
("Modelos","A usa 200 árvores e 54 estatísticas de cor. Nas CNNs, cada bloco usa convolução, ReLU e max pooling. B e C mudam a taxa. D adiciona um bloco e mais parâmetros."),
("Treinamento",f"PyTorch, {config['cnn']['epocas']} épocas, lotes de até {config['cnn']['lote']}. A entropia cruzada mede o erro e o Adam ajusta os pesos. D caiu de {numero(v['f1_macro_val'],4)} na <b>época {v['melhor_epoca']}</b> para 0,8543 na última. Vale a melhor validação."),
("Resultados",f"Acertos de A, B e D, respectivamente, {certos(modelo['A'])}, {certos(modelo['B'])} e <b>{certos(rede)} de {nt} ({numero(100*rede['acuracia'],2)}%)</b>. D acertou {certos(rede)-certos(modelo['A'])} a mais que a floresta e obteve F1 macro de {numero(rede['f1_macro'],4)}."),
("Erros",f"<b>{rede['fp']} falsos positivos e {rede['fn']} falsos negativos.</b> Precisão de Desmatada = 105/120. Recall = 105/119. O contraste na imagem não explica por si só o erro."),
("Demonstração","<b>Caso 01</b> com acerto. Mostre o erro do <b>Caso 03</b> (0,8057). Na opção de envio, explique por que se conferem os 8 bits do PNG. Volte aos slides."),
("Fechamento","Os dois exemplos ficam a 1,05 km, na mesma cena. A rede D acertou 209 de 238. Em 229 casos, a cena já aparecia no treino. Falta avaliar cenas novas.")
]
for i,((hora,fim,dur),(nome,explicacao)) in enumerate(zip(tempos,falas),1):
    traco(top)
    texto(35,top+18,hora,12,"Destaque",azul)
    texto(35,top+33,"até "+fim,8.5,"Normal",muted)
    texto(102,top+18,f"{i}. {nome}",10,"Destaque")
    h=par(215,top+6,W-250,explicacao)
    top+=max(46,h+13)
traco(top)
assert top<707,top
texto(35,top+24,"Se já estiver em 12 minutos ao chegar ao slide 9",12,"Destaque",azul)
par(35,top+33,W-70,"Use a captura do slide 9 e diga que a CNN confundiu uma área conservada com uma desmatada. Passe ao slide 10 em 20 segundos. Feche com os dois recortes da mesma cena e o limite da avaliação.",10.5,15)
traco(789)
texto(35,808,"Antes da fala, deixe o Caso 01 aberto com a referência oculta.",9.6,"Normal",muted)
texto(W-35,808,"127.0.0.1:8501",10,"Destaque",azul,True)
c.showPage()
c.save()


# As dicas são para leitura silenciosa. Os parágrafos da fala vêm das notas,
# sem precisar redigitar o roteiro ou sincronizar outra cópia dos resultados.
from xml.sax.saxutils import escape

secoes = re.findall(
    r"^## (\d+)\. (.*?)\n\n\*\*(.*?)\*\*\n\n\*(.*?)\*\n\n### O que falar\n\n(.*?)\n\n### Fontes da fala",
    roteiro, re.M | re.S)
assert len(secoes)==10
c=Canvas(str(DIR/"fala.pdf"),pagesize=A4,invariant=True)
c.setAuthor("Gabriel Almeida")
c.setTitle("RSDD | Roteiro falado para os dez slides")
def trecho(y,t,estudo,tam,entre):
    cor_texto = muted if estudo else marinho
    tipo = ParagraphStyle("fala",fontName="Normal",textColor=cor(cor_texto),
                          fontSize=tam,leading=entre)
    caixa = Paragraph(escape(t),tipo)
    _,h=caixa.wrap(W-80,500)
    caixa.drawOn(c,40,H-y-h)
    return y+h

for pg,(grupo,titulo,meta) in enumerate([
    (secoes[:4],"Do problema à divisão dos dados","Ao chegar a 4 min 15 s, passe aos modelos."),
    (secoes[4:7],"Como o modelo aprendeu","Aos 9 min 30 s, mostre a matriz de confusão."),
    (secoes[7:],"Erros, demonstração e conclusão","Encerre por volta de 13 min 30 s. O limite é de 15 minutos.")
],1):
    texto(40,32,"GABRIEL ALMEIDA    /    RSDD    /    UFMT",9,"Destaque",azul)
    texto(W-40,32,f"ROTEIRO DE FALA     {pg} / 3",9,"Destaque",muted,True)
    traco(43)
    texto(40,70,titulo,19,"Destaque")
    texto(40,89,"Leia as dicas em cinza em silêncio. O texto escuro é a fala sugerida.",10,"Normal",muted)
    y=99
    for num,tit,dur,dica,fala in grupo:
        if num=="1":
            tit="Abertura"
        traco(y)
        texto(40,y+19,f"{num}. {tit}",12.5,"Destaque",azul)
        texto(W-40,y+19,dur.split(" (")[0],10.4,"Destaque",muted,True)
        y=trecho(y+25,dica,True,9.65,12.5)+5
        for trecho_fala in fala.split("\n\n"):
            y=trecho(y,trecho_fala,False,10.85,14.0)+4
        y+=6
    if pg==3 and y<691:
        traco(y)
        texto(40,y+20,"Se faltar tempo para abrir o aplicativo",11,"Destaque",azul)
        y=trecho(y+27,"Use a captura do slide 9 e diga apenas o trecho a seguir.",True,9.6,12.4)
        y=trecho(y+5,"Neste exemplo, a rede marcou desmate onde o RSDD indica conservação. O escore foi alto e, mesmo assim, ela errou. Esse é um dos quinze falsos positivos.",False,10.85,14)
    print("Página",pg,"fim do texto",round(y),"palavras de fala",sum(len(x[-1].split()) for x in grupo))
    assert y<789
    traco(790)
    texto(40,811,meta,10,"Destaque",azul)
    c.showPage()
c.save()
