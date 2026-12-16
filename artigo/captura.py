"""Registra o painel do caso 03 na cópia local da aplicação pública."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

pasta = Path(__file__).resolve().parent
with sync_playwright() as recursos:
    canal = None if Path(recursos.chromium.executable_path).exists() else 'chrome'
    navegador = recursos.chromium.launch(channel=canal, headless=True)
    pagina = navegador.new_page(viewport={"width": 870, "height": 850}, device_scale_factor=2, locale="pt-BR")
    pagina.goto((pasta.parent/"pages"/"index.html").as_uri())
    pagina.locator("#caso").select_option(index=2)
    pagina.locator(".toggle").click()
    expect(pagina.locator("#caso option:checked")).to_contain_text("13958")
    expect(pagina.locator("#classe")).to_have_text("Desmatada")
    expect(pagina.locator("#s1")).to_have_text("0,8057")
    expect(pagina.locator("#status")).to_contain_text("Erro")
    expect(pagina.locator("#status")).to_contain_text("Conservada")
    pagina.locator("#painel").screenshot(path=str(pasta/"figuras"/"aplicacao.png"), animations="disabled")
    navegador.close()
