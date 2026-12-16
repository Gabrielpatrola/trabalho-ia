"""Gera o PDF da proposta do projeto RSDD."""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR",str(RAIZ/"tmp"/"matplotlib"))
import matplotlib
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fontes
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph

P = RAIZ/"output"/"pdf"
P.mkdir(parents=True,exist_ok=True)
TITULO = "CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2"
W,H = A4
L=44
R=W-L
C=R-L
ESCURO="#153544"
MUTED="#44616a"
VERDE="#076755"
CLARO="#e4f1ec"
for fonte,sufixo in [("Corpo",""),("Forte","-Bold")]:
    fontes.registerFont(TTFont(fonte,os.path.join(matplotlib.get_data_path(),"fonts","ttf",f"DejaVuSans{sufixo}.ttf")))
fontes.registerFontFamily("Corpo",normal="Corpo",bold="Forte")

def novo(nome):
    global pdf
    pdf=canvas.Canvas(str(P/f"{nome}.pdf"),pagesize=A4, invariant=True)
    pdf.setAuthor("Gabriel Almeida")
    pdf.setTitle(TITULO + " | " + nome.capitalize())


def texto(x,y,t,tamanho=10,cor=ESCURO,fonte="Corpo",direita=False):
    pdf.setFont(fonte,tamanho)
    pdf.setFillColor(HexColor(cor))
    (pdf.drawRightString if direita else pdf.drawString)(x,H-y,t)


def linha(y):
    pdf.setStrokeColor(HexColor("#bdd0cf"))
    pdf.setLineWidth(.7)
    pdf.line(L,H-y,R,H-y)


def pagina(secao,titulo):
    global y
    texto(L,34,"UFMT    /    PPG EM COMPUTAÇÃO APLICADA",9,VERDE,"Forte")
    texto(R,34,secao.upper(),9,MUTED,"Forte",True)
    linha(45)
    linha(792)
    texto(L,811,"Gabriel Almeida    /    Tópicos Avançados em Inteligência Artificial",8.5,MUTED)
    texto(R,811,"Proposta revisada",8.5,VERDE,"Forte",True)
    y=61
    par(titulo,19.2 if titulo==TITULO else 21,24.5,11,ESCURO,"Forte")


def fim():
    print("Fim do conteúdo (limite de 785 pt)",round(y,1))
    if y>785: raise ValueError("Conteúdo excede a página")
    pdf.showPage()


def par(t,sz=10.65,entre=14.8,depois=8,cor=ESCURO,font="Corpo"):
    global y
    p=Paragraph(t,ParagraphStyle("p",fontName=font,fontSize=sz,leading=entre,textColor=HexColor(cor)))
    _,h=p.wrap(C,800)
    p.drawOn(pdf,L,H-y-h)
    y+=h+depois


def sub(t):
    global y
    y+=5
    par(t,13,17.5,5,VERDE,"Forte")


def nota(t):
    par(t,9.2,13,8,MUTED)


def tabela(linhas,larguras,esquerda=1,destaque=-1,sz=10,h=24):
    global y
    larguras=[v*C/sum(larguras) for v in larguras]
    for i,row in enumerate(linhas):
        if i==0 or i==destaque or i%2==0:
            pdf.setFillColor(HexColor(ESCURO if not i else CLARO if i==destaque else "#f1f5f4"))
            pdf.rect(L,H-y-h,C,h,stroke=0,fill=1)
        x=L
        for j,(campo,largura) in enumerate(zip(row,larguras)):
            direita=j>=esquerda
            fonte="Forte" if i in (0,destaque) else "Corpo"
            if fontes.stringWidth(campo,fonte,sz)>largura-11:
                raise ValueError(f"Coluna estreita para {campo}")
            texto(x+largura-7 if direita else x+7, y+h*.5+sz*.35,campo,sz,"#ffffff" if not i else ESCURO,fonte,direita)
            x+=largura
        y+=h
    linha(y)
    y+=10


def link(url,t):
    return f'<link href="{url}" color="{VERDE}"><u>{t}</u></link>'


rsdd=link("https://doi.org/10.5753/wcama.2023.230675","10.5753/wcama.2023.230675")
release=link("https://github.com/demusis/srdesmatamentos/releases/tag/1.0","RSDD 1.0")
codigo=link("https://github.com/demusis/srdesmatamentos/blob/f3c78e12eaea7c2135cd57fd18b0e970aeb4073e/filters.py#L596-L683","updatePointImgClass")


def proposta():
    novo("proposta")
    pagina("Proposta de aplicação",TITULO)
    par("<b>Gabriel Almeida</b>  ·  Universidade Federal de Mato Grosso",10.4,15,9,MUTED)
    sub("Problema e justificativa")
    par("Como distinguir uma área conservada de uma desmatada usando apenas a última imagem de um ponto? O RSDD reúne recortes de Mato Grosso e permite investigar um problema ambiental regional sem processar cenas completas. Com 400 pixels por recorte, como variam os resultados entre uma rede convolucional e um classificador baseado na distribuição das cores?")
    sub("Objetivo e dados necessários")
    par(f"Desenvolver e avaliar uma aplicação que classifique recortes RGB de 20 × 20 pixels do Sentinel-2. O projeto usará a versão {release} de Ventura et al. (2023). Após conferir o SHA-256 do ZIP, a auditoria verificará os arquivos, as datas e a correspondência com os pontos.")
    par("A partir dos 6.400 registros previstos, será selecionada a data máxima de cada um dos 1.600 pontos. O rótulo final será aplicado apenas a essa imagem.")
    tabela([["Classe do ponto","Estado inicial","Estado final","Rótulo da imagem"],
            ["0","Conservada","Conservada","0  ·  Conservada"],["2","Conservada","Desmatada","1  ·  Desmatada"]],[110,115,110,152],4)
    sub("Comparação proposta")
    par("Um Random Forest usará histogramas, médias e desvios padrão dos três canais. As redes convolucionais receberão apenas os pixels divididos por 255. A CNN de dois blocos será treinada com taxas de aprendizado de 0,001 e 0,0003. Uma terceira CNN usará três blocos e taxa de 0,001 para avaliar a mudança de profundidade e capacidade.")
    sub("Avaliação e entrega")
    par("Pontos ligados direta ou indiretamente por distâncias de até 1 km ficarão na mesma partição. Com semente 42, a meta é distribuir os grupos em 70% de treino, 15% de validação e 15% de teste, preservando o equilíbrio das classes.")
    par("O F1 macro de validação orientará a escolha da CNN. No teste reservado, serão comparados o Random Forest e uma rede de cada profundidade. A aplicação exibirá acertos e erros para discussão. A saída representa o estado na data observada e não determina a legalidade da intervenção.")
    nota(f"Fonte dos dados e rótulos  ·  Ventura et al. (2023), XIV WCAMA. DOI {rsdd}. Regra de classes em {codigo}.")
    fim()
    pdf.save()


if __name__ == "__main__":
    proposta()
