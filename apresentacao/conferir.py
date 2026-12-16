"""Valida o PPTX, o roteiro e o PDF. A checagem do gráfico também funciona isoladamente."""
from __future__ import annotations

import csv
import json
import math
import posixpath
import re
import sys
import unicodedata
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as xml
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
RESULTADOS = BASE.parent / 'resultados'
REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'


def compacto(valor):
    return ''.join(unicodedata.normalize('NFKC', valor).split())


def destino(arq, parte, tag):
    """Segue a relação do objeto visível em vez de procurar um nome presumido no ZIP."""
    pasta, nome = posixpath.split(parte)
    rels = xml.fromstring(arq.read(posixpath.join(pasta, '_rels', nome+'.rels')))
    [alvo] = [r for r in rels if r.get('Id') == tag.attrib[REL]]
    assert alvo.get('TargetMode') != 'External'
    return posixpath.normpath(posixpath.join(pasta, alvo.attrib['Target'])).lstrip('/')


def extrair_planilha(ppt, grafico, doc):
    planilha = destino(ppt, grafico, doc.find('{*}externalData'))
    with ZipFile(BytesIO(ppt.read(planilha))) as xlsx:
        [aba] = xml.fromstring(xlsx.read('xl/workbook.xml')).findall('.//{*}sheet')
        arq = destino(xlsx, 'xl/workbook.xml', aba)
        strings = [''.join(s.itertext()) for s in xml.fromstring(xlsx.read('xl/sharedStrings.xml'))]
        valores = {}
        for c in xml.fromstring(xlsx.read(arq)).findall('.//{*}c'):
            valor = c.findtext('{*}v')
            if c.get('t') == 's':
                valor = strings[int(valor)]
            elif c.get('t') == 'inlineStr':
                valor = ''.join(c.find('{*}is').itertext())
            valores[c.attrib['r']] = valor
    return aba.attrib['name'], valores


def conferir_grafico(ppt):
    slide = 'ppt/slides/slide6.xml'
    [tag] = xml.fromstring(ppt.read(slide)).findall('.//{*}chart')
    grafico = destino(ppt, slide, tag)
    doc = xml.fromstring(ppt.read(grafico))
    aba, dados = extrair_planilha(ppt, grafico, doc)
    series = doc.findall('.//{*}lineChart/{*}ser')
    assert len(series) == 3
    for serie, modelo, x, y in zip(series, 'BCD', 'ACE', 'BDF'):
        arquivo = RESULTADOS / f'historico_{modelo}.csv'
        origem = json.loads((RESULTADOS / f'{modelo}.json').read_text())
        assert sha256(arquivo.read_bytes()).hexdigest() == origem['saidas'][arquivo.name]
        with arquivo.open(encoding='utf-8-sig') as f:
            historico = list(csv.DictReader(f))
        n = len(historico)
        assert n == origem['epocas']
        assert [int(r['epoca']) for r in historico] == list(range(1, n + 1))
        retida = max(historico, key=lambda r: (float(r['f1_macro']), -float(r['perda_validacao'])))
        [marcador] = serie.findall('{*}dPt/{*}idx')
        assert int(marcador.attrib['val']) + 1 == int(retida['epoca']) == origem['melhor_epoca']
        assert serie.findtext('{*}tx//{*}f') == f"'{aba}'!${y}$1"
        assert dados[x+'1'] == 'Época'
        assert serie.findtext('{*}tx//{*}v') == dados[y+'1'] == 'CNN '+modelo
        assert arquivo.name in dados[f'A{n+3}']
        for eixo, coluna, campo in [('cat', x, 'epoca'), ('val', y, 'f1_macro')]:
            ref = serie.find(f'{{*}}{eixo}/{{*}}numRef')
            assert ref.findtext('{*}f') == f"'{aba}'!${coluna}$2:${coluna}${n+1}"
            cache = ref.find('{*}numCache')
            pontos = cache.findall('{*}pt')
            assert len(pontos) == int(cache.find('{*}ptCount').attrib['val']) == n
            for i, (ponto, linha) in enumerate(zip(pontos, historico)):
                celula = coluna+str(i+2)
                assert int(ponto.attrib['idx']) == i
                for fonte, v in [('gráfico', ponto.findtext('{*}v')), ('planilha', dados[celula])]:
                    assert math.isclose(float(v), float(linha[campo]), abs_tol=1e-12, rel_tol=0), (
                        modelo, fonte, campo, celula, v, linha[campo])
        print(f'CNN {modelo}, {n} épocas e {n} valores de F1 macro iguais no gráfico, na planilha e no CSV. '
              f'Marcador na época {retida["epoca"]}.')


def logos(arq, n):
    parte = f'ppt/slides/slide{n}.xml'
    refs = xml.fromstring(arq.read(parte)).findall('.//{*}blip')
    rels = xml.fromstring(arq.read(f'ppt/slides/_rels/slide{n}.xml.rels'))
    figuras = []
    for rel in rels:
        if rel.get('Type').endswith('/image'):
            arquivo = posixpath.normpath(posixpath.join('ppt/slides', rel.get('Target'))).lstrip('/')
            figuras.append(sha256(arq.read(arquivo)).hexdigest())
    assert len(figuras) == len(refs)
    return sorted(figuras)


def conferir_notas(doc, registro, texto, inicio):
    blocos = doc.findall('.//{*}sp')
    corpo = next(p for p in blocos if p.find('.//{*}ph[@type="body"]') is not None)
    linhas = corpo.findall('.//{*}p')
    itens = [registro['duracao'], *registro['cues']]
    frases = ['Fala', *itens, '', '', 'Fontes', *registro['sources']]
    assert len(linhas) == len(frases)
    for p, frase in zip(linhas, frases):
        assert ''.join(t.text or '' for t in p.findall('.//{*}t')) == frase
        if frase in ['Fala', 'Fontes']:
            assert p.find('.//{*}rPr[@b="1"]') is not None
        elif frase:
            assert p.find('.//{*}buChar') is not None
            assert frase in texto
    partes = re.findall(r'(\d+):([0-5]\d)', registro['duracao'])
    comeco, fim, duracao = [60*int(m)+int(s) for m,s in partes]
    assert comeco == inicio and fim - inicio == duracao > 0
    if registro['k'] == 9:
        assert duracao == 75
    return fim


def conferir_tabela(n, slide, pagina, metricas):
    [tabela] = slide.findall('.//{*}tbl')
    linhas = [[''.join(t.text or '' for t in c.findall('.//{*}t')) for c in r.findall('{*}tc')]
              for r in tabela.findall('{*}tr')]
    for linha in linhas:
        for celula in linha:
            assert compacto(celula) in pagina, (n,celula)
    pct = lambda r,k: f'{float(r[k]):.2%}'.replace('.',',')
    if n in (6,7):
        parte = 'validacao' if n == 6 else 'teste'
        dados = [r for r in metricas if r['split']==parte]
        assert len(linhas)-1 == len(dados) == (4 if n==6 else 3)
        for linha, r in zip(linhas[1:], dados):
            assert linha[0].startswith(r['modelo']+'.')
            if n == 6:
                valores = [str(int(float(r['melhor_epoca']))) if r['melhor_epoca'] else '∗', pct(r,'acuracia')]
            else:
                valores = [str(int(r['vn'])+int(r['vp'])), pct(r,'acuracia'), pct(r,'precisao_1'), pct(r,'recall_1')]
            valores.append(f"{float(r['f1_macro']):.4f}".replace('.',','))
            assert linha[1:] == valores, (n,linha,valores)
    if n == 8:
        [d] = [r for r in metricas if r['split']=='teste' and r['modelo']=='D']
        assert linhas == [['Referência','Conservada','Desmatada'],
                          ['Conservada',d['vn'],d['fp']],['Desmatada',d['fn'],d['vp']]]


def bibliografia():
    """Confronta as fontes da aula e as do artigo revisado, identificadas por chave."""
    aula = json.loads((BASE / 'referencias.json').read_text(encoding='utf8'))
    bib = (BASE.parent / 'artigo/referencias.bib').read_text(encoding='utf8')
    entradas = re.findall(r'^@\w+\{(\w+),(.*?)^\}', bib, re.M | re.S)
    artigo = dict(entradas)
    assert len(artigo) == len(entradas)
    comuns = {'breiman', 'codigo', 'dados', 'rsdd'}
    assert set(artigo) == comuns | {'karasiak'} and set(aula) == comuns | {'wvc'}
    for chave, item in artigo.items():
        [url] = re.findall(r'\\(?:url|href)\{([^}]+)\}', item)
        [ano] = re.findall(r'year\s*=\s*\{(\d{4})\}', item)
        [titulo] = re.findall(r'title\s*=\s*\{\{(.*?)\}\}', item)
        [autor] = re.findall(r'author\s*=\s*\{+([^,}]+)', item)
        if chave == 'karasiak':
            assert autor == 'Karasiak' and ano == '2022' and 'Spatial dependence' in titulo
            assert url == 'https://doi.org/10.1007/s10994-021-05972-1'
        else:
            inicio, meio, fim, destino = aula[chave]
            texto = inicio + meio + fim
            assert destino == url and autor in texto and ano in texto, chave
            if chave == 'dados':
                assert 'RSDD' in titulo and '1.0' in titulo and 'RSDD (versão 1.0)' in texto
            else:
                assert compacto(titulo) in compacto(texto), chave
        doi = re.findall(r'doi\s*=\s*\{([^}]+)\}', item)
        if doi:
            assert url == 'https://doi.org/' + doi[0]
    assert 'Panacho Ferreira' in aula['wvc'][0] and 'Weed Classification' in aula['wvc'][0]
    assert aula['wvc'][3] == 'https://doi.org/10.22456/2175-2745.143490'
    return list(aula.values())


def conferir_referencias(arq, n, pagina, roteiro):
    itens = bibliografia()
    urls = {item[3] for item in itens}
    doc = xml.fromstring(arq.read(f'ppt/slides/slide{n}.xml'))
    assert not any(doc.findall('.//{*}'+tag) for tag in ['pic','graphicFrame','cxnSp'])
    assert len(doc.findall('.//{*}buChar')) == len(urls) == len(itens)
    rels = xml.fromstring(arq.read(f'ppt/slides/_rels/slide{n}.xml.rels'))
    links = {r.get('Id'): r.get('Target') for r in rels if r.get('Type').endswith('/hyperlink')}
    assert set(links.values()) == urls
    # A ordenação vertical também detecta dois destinos trocados entre as referências.
    anotacoes = [a.get_object() for a in pagina.get("/Annots", [])]
    links_pdf = [a["/A"]["/URI"] for a in sorted(anotacoes, key=lambda a: -a["/Rect"][3])
                 if "/URI" in a.get("/A", {})]
    assert links_pdf == [item[3] for item in itens]
    texto = compacto(pagina.extract_text())
    linhas = [p for p in doc.findall('.//{*}p') if p.find('.//{*}t') is not None]

    def conteudo(p):
        return ''.join(t.text or '' for t in p.findall('.//{*}t'))

    assert conteudo(linhas[0]) == 'Referências' and 'Referências' in texto
    assert len(linhas) == 1 + 2 * len(itens)
    for i, (inicio, meio, fim, url) in enumerate(itens):
        entrada, link = linhas[2*i+1:2*i+3]
        [clique] = link.findall('.//{*}hlinkClick')
        assert conteudo(link) == links[clique.attrib[REL]] == url
        assert conteudo(entrada) == inicio + meio + fim
        assert compacto(conteudo(entrada) + url) in texto
        assert f'{inicio}*{meio}*{fim} [{url}]({url})' in roteiro
    assert 'EuroSAT' not in conteudo(doc)


def notas_do_roteiro(roteiro):
    """Recupera as notas para validar o arquivo distribuído sem depender de .build."""
    blocos = re.split(r'^## (\d+)\. (.+)$', roteiro, flags=re.M)
    assert blocos[1::3] == [str(i) for i in range(1, 12)]
    notas = []
    for k, titulo, corpo in zip(blocos[1::3], blocos[2::3], blocos[3::3], strict=True):
        if k == '11':
            assert titulo == 'Referências'
            continue
        cabecalho, fala = corpo.split('### O que falar')
        fala, fontes = fala.split('### Fontes da fala')
        [duracao] = re.findall(r'^\*\*(.+)\*\*$', cabecalho, re.M)
        notas.append(dict(k=int(k), titulo=titulo, duracao=duracao,
                          cues=fala.strip().split('\n\n'),
                          sources=[s.removeprefix('- ') for s in fontes.strip().splitlines()]))
    return notas


def conferir_apresentacao(pasta):
    from pypdf import PdfReader

    saida = pasta / 'final' if pasta else BASE
    roteiro = (saida / 'roteiro.md').read_text(encoding='utf8')
    notas = notas_do_roteiro(roteiro)
    if pasta:
        geradas = json.loads((pasta / 'notas.json').read_text(encoding='utf8'))
        assert len(notas) == len(geradas)
        for linha, registro in zip(notas, geradas):
            assert all(registro[k] == v for k, v in linha.items())
    pdf = PdfReader(saida / 'RSDD.pdf')
    assert len(pdf.pages) == 11 and len(notas) == 10
    with (RESULTADOS/'metricas.csv').open(encoding='utf-8-sig') as f:
        metricas = list(csv.DictReader(f))
    tempo = 0
    with ZipFile(BASE/'modelo.pptx') as modelo, ZipFile(saida/'RSDD.pptx') as ppt:
        assert ppt.testzip() is None
        assert len(xml.fromstring(ppt.read('ppt/presentation.xml')).findall('.//{*}sldId')) == 11
        conferir_referencias(ppt, 11, pdf.pages[10], roteiro)
        with ZipFile(saida/'Referencias.pptx') as unico:
            conferir_referencias(unico, 1, pdf.pages[10], roteiro)
        assert logos(modelo, 1) == logos(ppt, 1)
        # O encerramento mantém os logotipos da lâmina original e acrescenta
        # dois recortes do RSDD. Confira identidade, ordem e pixels de ambos.
        from PIL import Image
        elementos = logos(ppt, 10)
        for logo in logos(modelo, 7):
            elementos.remove(logo)
        assert len(elementos) == 2
        rels = xml.fromstring(ppt.read('ppt/slides/_rels/slide10.xml.rels'))
        imagens = {rel.get('Id'): ppt.read(posixpath.normpath(posixpath.join(
            'ppt/slides', rel.get('Target'))).lstrip('/')) for rel in rels if rel.get('Type').endswith('/image')}
        ordem = xml.fromstring(ppt.read('ppt/slides/slide10.xml')).findall('.//{*}blip')
        arquivos = [imagens[ref.attrib[REL.replace('}id','}embed')]] for ref in ordem]
        extras = [arq for arq in arquivos if sha256(arq).hexdigest() in elementos]
        for bruto, nome in zip(extras, ['03654-24-09-2017.png','03649-24-09-2017.png'], strict=True):
            with Image.open(BytesIO(bruto)) as img, Image.open(BASE.parent/'dados'/'brutos'/'Snaps'/nome) as original:
                assert img.convert('RGB').tobytes() == original.resize(img.size, Image.Resampling.NEAREST).tobytes()
        assert logos(ppt, 9) == [sha256((BASE.parent/'figuras/app_caso_03.png').read_bytes()).hexdigest()]
        conferir_grafico(ppt)
        for n, registro in enumerate(notas, 1):
            slide = xml.fromstring(ppt.read(f'ppt/slides/slide{n}.xml'))
            tela = compacto(''.join(t.text or '' for t in slide.findall('.//{*}t')))
            pagina = compacto(pdf.pages[n-1].extract_text())
            assert compacto(registro['titulo']) in tela and compacto(registro['titulo']) in pagina, n
            assert registro['k'] == n
            assert r'\n' not in tela, n
            for pista in ('Alterações Permitidas','Modelo de Apresentação','Exemplo:','Lembre-se','EuroSAT'):
                assert compacto(pista) not in tela
            if n in (6,10):
                termos = ('Adam', 'entropia cruzada', '64 imagens', '0,8543') if n==6 else ('209 acertos', 'Treino, ponto 3654', 'Teste, ponto 3649', '1,05 km', '229 dos 238', 'cenas inéditas')
                for termo in termos:
                    assert compacto(termo) in pagina and compacto(termo) in tela, termo
            notas_slide = xml.fromstring(ppt.read(f'ppt/notesSlides/notesSlide{n}.xml'))
            tempo = conferir_notas(notas_slide, registro, roteiro, tempo)
            if 4 <= n <= 8:
                conferir_tabela(n, slide, pagina, metricas)
    assert tempo == 13*60+30 and tempo < 15*60
    print('10 slides com fala e um de referências, 13 min 30 s previstos. Logotipos, captura, tabelas e gráfico conferidos.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Execute sem a opção -O para manter as verificações ativas.')
    if sys.argv[1:] == ['--bibliografia']:
        bibliografia()
        print('Bibliografias conferidas por conteúdo e destino. Quatro referências comuns e uma específica por documento.')
    elif sys.argv[1:] == ['--grafico']:
        with ZipFile(BASE/'RSDD.pptx') as ppt:
            conferir_grafico(ppt)
    else:
        conferir_apresentacao(Path(sys.argv[1]) if sys.argv[1:] else None)
