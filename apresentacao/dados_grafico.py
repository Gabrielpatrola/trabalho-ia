"""Adiciona a fonte e o cabeçalho das épocas à planilha criada pelo Artifact Tool."""
from io import BytesIO
from pathlib import Path
import json
from sys import argv
from xml.etree import ElementTree as xml
from zipfile import ZipFile, ZIP_DEFLATED

ns = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
xml.register_namespace('x', ns)
x = '{' + ns + '}'


def reempacotar(itens):
    buf = BytesIO()
    with ZipFile(buf, 'w', ZIP_DEFLATED) as saida:
        for nome, conteudo in itens.items():
            saida.writestr(nome, conteudo)
    return buf.getvalue()


def celula(linha, local, texto, indice=0):
    c = xml.Element(x + 'c', r=local, t='inlineStr')
    xml.SubElement(xml.SubElement(c, x+'is'), x+'t').text = texto
    linha.insert(indice, c)


arquivo = Path(argv[1])
with ZipFile(arquivo) as z:
    ppt = {p: z.read(p) for p in z.namelist()}
[planilha] = [p for p in ppt if p.endswith('.xlsx')]
with ZipFile(BytesIO(ppt[planilha])) as z:
    excel = {p: z.read(p) for p in z.namelist()}
nome = 'xl/worksheets/sheet1.xml'
aba = xml.fromstring(excel[nome])
dados = aba.find(x+'sheetData')
titulos = dados[0]
assert [c.get('r') for c in titulos] == ['B1', 'D1', 'F1']
for i, col in enumerate('ACE'):
    celula(titulos, col+'1', 'Época', 2*i)
num = str(int(dados[-1].get('r'))+2)
celula(xml.SubElement(dados, x+'row', r=num), 'A'+num, 'Fonte dos dados: '+argv[2])
cols = xml.Element(x+'cols')
xml.SubElement(cols, x+'col', min='1', max='6', width='20', customWidth='1')
aba.insert(0, cols)
excel[nome] = xml.tostring(aba, encoding='utf-8', xml_declaration=True)
estilo = xml.fromstring(excel['xl/styles.xml'])
fonte = estilo.find(x+'fonts/'+x+'font')
xml.SubElement(fonte, x+'name', val=argv[3])
xml.SubElement(fonte, x+'sz', val='12')
for xf in estilo.findall(x+'cellXfs/'+x+'xf'):
    xf.set('fontId','0')
    xf.set('applyFont','1')
excel['xl/styles.xml'] = xml.tostring(estilo, encoding='utf-8', xml_declaration=True)
ppt[planilha] = reempacotar(excel)
# Marcar épocas alternadas sem omitir pontos da curva ou alterar as células.
[grafico] = [n for n in ppt if n.endswith('/charts/chart1.xml')]
assert ppt[grafico].count(b'</c:catAx>') == 1
ppt[grafico] = ppt[grafico].replace(b'</c:catAx>', b'<c:tickLblSkip val="2"/></c:catAx>')
# O marcador de uma época específica é nativo do PowerPoint. As outras
# épocas da série permanecem sem marcador, como na figura do artigo.
revisao = ppt[grafico].split(b'</c:marker>')
assert len(revisao) == 4
for i, (modelo, simbolo, cor) in enumerate(zip('BCD', ['square','triangle','circle'],
                                               ['444E66','AC481C','153EB6'])):
    meta = Path(__file__).resolve().parent.parent/'resultados'/f'{modelo}.json'
    pos = json.loads(meta.read_text())['melhor_epoca']-1
    revisao[i+1] = (f'<c:dPt><c:idx val="{pos}"/><c:marker><c:symbol val="{simbolo}"/>'
                    f'<c:size val="8"/><c:spPr xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
                    f'<a:solidFill><a:srgbClr val="{cor}"/></a:solidFill>'
                    '<a:ln w="7620"><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill></a:ln>'
                    '</c:spPr></c:marker></c:dPt>').encode() + revisao[i+1]
ppt[grafico] = b'</c:marker>'.join(revisao)
arquivo.write_bytes(reempacotar(ppt))
