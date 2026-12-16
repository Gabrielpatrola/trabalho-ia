"""Conferência em navegador isolado. Não envia arquivos para a rede."""
import csv
import io
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright,expect

root=Path(__file__).resolve().parent.parent
destino=root/'tmp/pages'
destino.mkdir(exist_ok=True, parents=True)
with (root/'resultados/teste.csv').open() as f:
    resultado={r['point_id'].zfill(5):r for r in csv.DictReader(f) if r['modelo']=='D'}

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel=None if Path(pw.chromium.executable_path).exists() else 'chrome',headless=True)
    p=browser.new_page(viewport={'width':1280,'height':800},locale='pt-BR')
    erros=[]
    p.on("pageerror",lambda err:erros.append(str(err)))
    p.on("request", lambda req:erros.append(req.url[:100]) if req.url.startswith('http') else None)
    p.goto((root/'pages/index.html').as_uri())
    p.set_default_timeout(5000)
    assert not erros,erros
    assert p.locator('#caso option').count()==238
    dados=p.evaluate("()=>amostras.map(([id,dt,ref,b])=>[id,dt,ref,...prever(binario(b))])")
    assert [r[0] for r in dados[:4]]==['12639','00040','13958','02951']
    assert set(k[0] for k in dados)==set(resultado)
    delta=0
    for id_,dt,ref,s0,s1 in dados:
        r=resultado[id_]
        assert dt==r['date'] and ref==int(r['real'])
        assert int(s1>s0)==int(r['prevista']),id_
        delta=max(delta,abs(s0-float(r['score_0'])),abs(s1-float(r['score_1'])))
    print(len(dados),"classes iguais, maior diferença de escore:",delta,flush=True)
    assert delta<1e-5
    p.screenshot(path=destino/'desktop.png',full_page=True)
    p.locator('.toggle').click()
    for i,c in enumerate(['Acerto','Acerto','Erro','Erro']):
        if i:p.locator('#seguinte').click()
        expect(p.locator('#status')).to_contain_text(c)
        expect(p.locator('#s1')).to_have_text(f'{dados[i][4]:.4f}'.replace('.',','))
        if i==2:p.screenshot(path=destino/'caso03.png',full_page=True)
    p.locator('#anterior').click()
    p.locator('#sobre').click()
    expect(p.locator('#info')).to_be_visible()
    p.locator('#fechar').click()
    p.locator('#enviar').click()
    def enviar(buf):
        p.locator('#png').set_input_files({'name':'envio.png','mimeType':'image/png','buffer':buf})
    for nome in ['00040-04-09-2017.png','12639-04-09-2017.png']:
        buf=(root/'dados/brutos/Snaps'/nome).read_bytes()
        enviar(buf)
        expect(p.locator('#painel')).to_be_visible()
        ref=resultado[nome[:5]]
        expect(p.locator('#s1')).to_have_text(f"{float(ref['score_1']):.4f}".replace('.',','))
        expect(p.locator('#status')).to_contain_text('não tem rótulo')
    for tipo,tam in [('RGBA',20),('RGB',21),('L',20)]:
        b=io.BytesIO()
        Image.new(tipo,(tam,tam)).save(b,'PNG')
        enviar(b.getvalue())
        expect(p.locator('#aviso')).to_contain_text('RGB')
        expect(p.locator('#painel')).not_to_be_visible()
    enviar(buf[:-4])
    expect(p.locator('#aviso')).to_contain_text('corrompido')
    enviar(b'x'*(1024**2+1))
    expect(p.locator('#aviso')).to_contain_text('1 MB')
    p.locator('#teste').click()
    for w in (320,390,768,900,1024,1280):
        p.set_viewport_size({'width':w,'height':844})
        assert p.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),w
        if w==390:p.screenshot(path=destino/'celular.png',full_page=True)
    assert not erros,erros
    print("Exemplos, upload, validações, tela móvel e navegação OK.")
    browser.close()
