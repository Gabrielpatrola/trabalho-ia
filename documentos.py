"""Gera proposta e relatório desta execução. Dados quantitativos vêm dos registros salvos."""
import os
from comum import RAIZ, CONFIG, RESULTADOS, FIGURAS, ler, sha
os.environ.setdefault("MPLCONFIGDIR",str(RAIZ/"tmp"/"matplotlib"))
import matplotlib
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fontes
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from PIL import Image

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


def pagina(n,secao,titulo,proposta=False):
    global y
    texto(L,34,"UFMT    /    PPG EM COMPUTAÇÃO APLICADA",9,VERDE,"Forte")
    texto(R,34,secao.upper(),9,MUTED,"Forte",True)
    linha(45)
    linha(792)
    texto(L,811,"Gabriel Almeida    /    Tópicos Avançados em Inteligência Artificial",8.5,MUTED)
    texto(R,811,("Proposta revisada" if proposta else f"Relatório técnico     {n} / 4"),8.5,VERDE,"Forte",True)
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


def figura(nome,w):
    global y
    arquivo=FIGURAS/(nome+".png")
    with Image.open(arquivo) as img:
        h=img.height*w/img.width
    pdf.drawImage(str(arquivo),(W-w)/2,H-y-h,w,h)
    y+=h+7


def br(x,d=4):
    return f"{x:.{d}f}".replace(".",",")


def num(x):
    return f"{int(x):,}".replace(",",".")


def link(url,t):
    return f'<link href="{url}" color="{VERDE}"><u>{t}</u></link>'


rsdd=link("https://doi.org/10.5753/wcama.2023.230675","10.5753/wcama.2023.230675")
wvc=link("https://doi.org/10.22456/2175-2745.143490","10.22456/2175-2745.143490")
release=link("https://github.com/demusis/srdesmatamentos/releases/tag/1.0","RSDD 1.0")
codigo=link("https://github.com/demusis/srdesmatamentos/blob/f3c78e12eaea7c2135cd57fd18b0e970aeb4073e/filters.py#L596-L683","updatePointImgClass")
aud=ler(RESULTADOS/"auditoria.json")
sel=ler(RESULTADOS/"selecao.json")
val={r["modelo"]:r for r in ler(RESULTADOS/"metricas_validacao.json")}
teste={r["modelo"]:r for r in ler(RESULTADOS/"avaliacao.json")["resultados"]}
cfg=ler(CONFIG)
# A discussão qualitativa abaixo se refere especificamente à versão entregue.
if sel["principal"]!="D" or sel["dois_blocos"]!="B" or sha(RESULTADOS/"teste.csv")!="bf39a0866f2e2bc814dfa51f5eb6d9145a197f3e29c2cfa1cc1f0b7b8ea3ed09":
    raise ValueError("Execução diferente da entrega. Revise a análise de erros e a discussão antes de publicar.")
d=teste["D"]
total=d["suporte_0"]+d["suporte_1"]
acertos=d["vn"]+d["vp"]


def proposta():
    novo("proposta")
    pagina(1,"Proposta de aplicação",TITULO,True)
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


def relatorio():
    global y
    novo("relatorio")
    pagina(1,"01   /   Dados e recorte",TITULO)
    par("<b>Gabriel Almeida</b>  ·  Universidade Federal de Mato Grosso",10.5,15,12,MUTED)
    par(f"A CNN de três blocos acertou <b>{acertos} dos {total} recortes</b> do teste reservado. Seu F1 macro foi {br(d['f1_macro'])}, frente a {br(teste['A']['f1_macro'])} do classificador de cor. A seleção da rede usou apenas a validação.",12.5,18,10,VERDE)
    sub("O que o experimento mede")
    par("A tarefa é classificar o estado observado na última imagem disponível de cada ponto. A comparação investiga se CNNs pequenas superam um classificador de cor nesta amostra e como variam os resultados com a taxa de aprendizado e a profundidade.")
    par(f"Ventura et al. (2023) construíram o {release} com recortes Sentinel-2 de Mato Grosso. A origem inclui registros de desmate de 2017 validados por analistas da SEMA-MT. Os autores filtraram as cenas e usaram limiares regionais de NDVI na rotulagem. A avaliação aqui mede concordância com esses rótulos. A validação dos registros não equivale a um laudo por PNG.")
    sub("Uma única data por ponto")
    par(f"Os {num(aud['imagens'])} PNGs são RGB de 20 × 20 pixels. Para cada ponto, o código combinou ano, mês e dia e selecionou a maior das quatro datas. As imagens finais vão de 02/08 a 30/09/2017. No ponto 14, por exemplo, a imagem de 04/09 vem depois da de 26/07 apesar da ordem dos nomes.")
    par(f"Na função {codigo}, a classe do ponto resume o início e o fim da série. O código 0 indica conservação nos dois extremos. O código 2 indica transição de conservada para desmatada. Para a última imagem, os rótulos são 0 e 1, respectivamente. As datas anteriores não receberam esses rótulos.")
    sub(f"Partições fixas para os {num(aud['pontos'])} pontos")
    tab=[["Partição","Conservada","Desmatada","Total","Grupos"]]
    for k,n in zip(("treino","validacao","teste"),("Treino","Validação","Teste")):
        tab.append([n]+[num(aud["particoes"][k][col]) for col in ("conservada","desmatada","total","grupos")])
    tabela(tab,[111,111,111,80,85])
    par(f"O DBSCAN ligou pontos a até 1 km pela distância haversine, com coordenadas em radianos. Com mínimo de um ponto, surgiram {num(aud['grupos'])} componentes. Entre {num(aud['candidatas'])} sorteios com semente 42, venceu o menor desvio quadrático das contagens por classe em relação à meta de 70%, 15% e 15%. A menor distância entre partições foi {br(min(aud['minimos_km'].values()),3)} km.")
    nota("A auditoria não encontrou falhas de leitura, duplicatas de pixels ou moldura sistemática. A imagem preta do ponto 12702, de 15/08, ficou de fora pela data. Nenhum ponto foi excluído.")
    fim()

    pagina(2,"02   /   Experimento","Como a CNN foi escolhida")
    sub("Quatro configurações com a mesma divisão")
    par("O Random Forest (A) recebeu 54 atributos de cor. Para cada canal, foram usadas 16 frequências em intervalos fixos, a média e o desvio padrão. A floresta tem 200 árvores e exige pelo menos duas amostras por folha. A ordem dos pixels não entra nos atributos.")
    par("As CNNs em PyTorch partiram de pesos aleatórios, com RGB dividido por 255 e sem aumento de dados. Cada bloco contém convolução 3 × 3 com padding 1, ReLU e max pooling 2 × 2. Com 16, 32 e, em D, 64 canais, os lados passam de 20 para 10, 5 e 2 pixels. A saída usa média global, dropout de 0,2 e uma camada linear com dois logits. Não entram bandas extras, datas, coordenadas ou IDs.")
    par("O treino usou Adam, entropia cruzada, lotes de 64 e semente 42. O limite foi de 30 épocas, com parada após cinco sem melhora. O melhor F1 macro de validação definiu os pesos, com desempate pela menor perda e depois pela época mais antiga. As três redes chegaram ao limite.")
    sub("Resultados de validação")
    tab=[["Modelo","Taxa","Parâmetros","Época","Tempo","Acurácia","F1 macro"]]
    for i,n in zip("ABCD",["A  ·  Floresta","B  ·  2 blocos","C  ·  2 blocos","D  ·  3 blocos"]):
        r=val[i]
        tab.append([n,{"A":"–","B":"0,001","C":"0,0003","D":"0,001"}[i],
                    num(r["parametros"]) if i!="A" else "–",str(r["melhor_epoca"] or "–"),
                    br(r["segundos"],2)+" s",br(100*r["acuracia"],2)+"%",br(r["f1_macro"])])
    tabela(tab,[102,56,83,53,60,72,74],1,4,9.2,23)
    nota("A época indica o ajuste salvo. A floresta inclui extração e treino em CPU. As redes incluem treino em GPU, validação em CPU e gravação de pesos. Os tempos não são comparáveis.")
    figura("curvas",C)
    nota("Os marcadores identificam as épocas escolhidas por F1 macro. Fonte nos históricos e nas previsões de validação.")
    par(f"Na validação, B atingiu {br(val['B']['f1_macro']-val['C']['f1_macro'])} a mais de F1 macro que C. Com a mesma taxa de B, D registrou {br(val['D']['f1_macro']-val['B']['f1_macro'])} a mais. A profundidade e o número de parâmetros mudaram juntos. A seleção fixou D para a aplicação e reservou A, B e D para o teste.")
    fim()

    pagina(3,"03   /   Avaliação final","A CNN de três blocos errou menos nas duas classes")
    par(f"No teste de {total} imagens, o Random Forest errou {teste['A']['fp']+teste['A']['fn']} vezes, a CNN de dois blocos errou {teste['B']['fp']+teste['B']['fn']} e a de três blocos errou {d['fp']+d['fn']}. A seleção pela validação definiu a comparação entre A, B e D. C não passou ao teste.")
    sub("Desempenho no teste reservado")
    tab=[["Modelo","Acertos","Acurácia","F1 macro","FP","FN"]]
    for i,n in zip("ABD",["A  ·  Random Forest","B  ·  CNN de 2 blocos","D  ·  CNN de 3 blocos"]):
        r=teste[i]
        tab.append([n,str(r["vp"]+r["vn"]),br(r["acuracia"]*100,2)+"%",br(r["f1_macro"]),str(r["fp"]),str(r["fn"])])
    tabela(tab,[170,70,80,80,50,50],1,3)
    figura("matrizes",C)
    nota("Cada linha contém 119 referências. Desmatada é a classe positiva. Um falso positivo (FP) é uma área conservada classificada como desmatada. Um falso negativo (FN) corresponde ao erro inverso.")
    sub("Precisão e cobertura por classe")
    tab=[["Modelo","Referência","Precisão","Recall","F1","Suporte"]]
    for i,r in teste.items():
        for k,nome in enumerate(sel["classes"]):
            tab.append([i,nome]+[br(r[f"{met}_{k}"]) for met in ("precisao","recall","f1")]+[str(r[f"suporte_{k}"])])
    tabela(tab,[65,120,80,80,76,75],2,-1,9.7,21)
    par(f"Entre as {d['vp']+d['fp']} previsões de desmate, {d['vp']} coincidiram com a referência (precisão de {br(100*d['precisao_1'],2)}%). Entre as {d['suporte_1']} áreas desmatadas de referência, a rede reconheceu {d['vp']} (recall de {br(100*d['recall_1'],2)}%). O F1 combina os dois índices pela média harmônica. O F1 macro dá o mesmo peso a cada classe.")
    nota("Fonte dos valores e das matrizes em resultados/teste.csv e resultados/avaliacao.json. A decisão usa o maior escore, na ordem Conservada e Desmatada. A vantagem observada é descritiva para esta divisão.")
    fim()

    pagina(4,"04   /   Aplicação e limites","O que os erros permitem concluir")
    par("Na aplicação Streamlit, a CNN D recebe um recorte do teste ou um PNG RGB de 20 × 20 pixels e 8 bits por canal. A interface amplia o original só para leitura. O usuário pode revelar a referência dos exemplos conhecidos. O escore softmax não foi calibrado como probabilidade de acerto.")
    import csv
    with (RESULTADOS/"galeria.csv").open() as f:
        amostras=list(csv.DictReader(f))
    for j,rotulo in enumerate(["Acerto · conservada","Acerto · desmatada","Falso positivo","Falso negativo"]):
        a=amostras[j*3]
        x=L+j*(C+10)/4
        lado=(C+10)/4-13
        texto(x,y+11,rotulo,9,VERDE if j<2 else "#a74822","Forte")
        pdf.drawImage(str(RAIZ/"dados"/"brutos"/"Snaps"/(a["sample_id"]+".png")),x,H-y-20-lado,lado,lado)
        texto(x,y+lado+35,f"{int(a['point_id']):05d}    /    {br(float(a['score_1']))}",9.4,ESCURO)
    y+=lado+44
    nota("Recortes do RSDD ampliados. O primeiro valor identifica o ponto e o segundo é o escore de Desmatada. Em cada categoria, foi escolhido o menor ID do teste, sem ordenar pelo escore.")
    sub("Observações e hipóteses")
    par("O falso positivo do ponto 13958 tem uma diagonal entre uma região escura e uma porção clara. No falso negativo do ponto 02951, uma faixa verde aparece entre tons de rosa e roxo. O entorno pode interferir quando há padrões mistos. Esses exemplos não identificam a causa das decisões.")
    sub("Limites da aplicação")
    par("O recorte contém a área de interesse e seu entorno. A baixa resolução limita a interpretação, e os rótulos refletem o procedimento do RSDD. O equilíbrio entre classes na amostra pode diferir da ocorrência em campo. Dos 90 IDs de cena do teste, 83 também ocorrem no treino. Eles abrangem 229 dos 238 recortes de teste. A avaliação não mede generalização para cenas inéditas.")
    par("Nesta partição, a CNN D teve menos falsos positivos e negativos que o classificador de cor. Uma única semente e imagens de 2017 não permitem estender a conclusão a todo Mato Grosso. Uma avaliação em novas regiões e anos seria o próximo passo. Previsão futura, delimitação de polígonos e análise de legalidade ficam fora do escopo.")
    sub("Fontes e autoria")
    nota(f"Ventura, R. M. G. et al. (2023). RSDD: um Conjunto de Dados para Modelagem de Desmatamentos. XIV WCAMA, p. 159-162. DOI {rsdd}. Os autores forneceram os dados e a regra de classes. Este projeto implementou o recorte, a divisão, o treino, a avaliação e a aplicação.")
    nota(f"Panacho Ferreira, B. et al. (2025). Evaluating Deep Learning Models for Effective Weed Classification in Agricultural Images. RITA, 32(1), 265-272. DOI {wvc}. O paralelo com o WVC é a comparação de arquiteturas com métricas comuns. Detalhes e bibliotecas em docs/referencias.md.")
    fim()
    pdf.save()


if __name__=="__main__":
    proposta()
    relatorio()
