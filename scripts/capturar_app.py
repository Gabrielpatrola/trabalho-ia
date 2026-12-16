"""Registra a aplicação real em um servidor efêmero limitado à interface local."""

import csv
import json
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright

RAIZ = Path(__file__).resolve().parents[1]


def capturar(url):
    principal = json.loads((RAIZ / "resultados/selecao.json").read_text())["principal"]
    with (RAIZ / "resultados/teste.csv").open(encoding="utf-8", newline="") as arquivo:
        teste = [row for row in csv.DictReader(arquivo) if row["modelo"] == principal]
    tipos = {(row["real"], row["prevista"]) for row in teste}
    # Mesma ordem de demonstração da interface. Categorias ausentes são omitidas.
    casos = [(a, b) for a, b in [(0, 0), (1, 1), (0, 1), (1, 0)] if (str(a), str(b)) in tipos]
    classes = ("Conservada", "Desmatada")
    (RAIZ / "figuras").mkdir(exist_ok=True)
    with sync_playwright() as pw:
        canal = None if Path(pw.chromium.executable_path).exists() else "chrome"
        browser = pw.chromium.launch(channel=canal, headless=True)
        pagina = browser.new_page(viewport={"width": 1180, "height": 740}, locale="pt-BR")
        pagina.set_default_timeout(45000)
        pagina.goto(url)
        pagina.get_by_text("Revelar referência", exact=True).click()
        for i, (real, prevista) in enumerate(casos, start=1):
            if i > 1:
                pagina.locator('[data-testid="stSelectbox"] input').click()
                pagina.get_by_role("option").filter(has_text=f"Caso {i:02d} ").first.click()
            estado = "Acerto" if real == prevista else "Erro"
            expect(pagina.locator(".ref")).to_have_text(
                f"{estado} · Referência do RSDD — {classes[real]}", timeout=30000
            )
            expect(pagina.locator(".predita")).to_have_text(classes[prevista])
            pagina.mouse.move(1, 1)
            pagina.evaluate("document.fonts.ready")
            pagina.wait_for_function("document.querySelector('.ampliada')?.naturalWidth === 20")
            pagina.wait_for_timeout(550)
            arquivo = RAIZ / "figuras" / f"app_caso_{i:02d}.png"
            pagina.screenshot(path=arquivo, full_page=True, animations="disabled")
            print(arquivo.name, estado, classes[prevista], flush=True)
        browser.close()


def main():
    with socket.socket() as canal:
        canal.bind(("127.0.0.1", 0))
        porta = canal.getsockname()[1]
    url = f"http://127.0.0.1:{porta}"
    processo = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless=true",
         "--server.address=127.0.0.1", f"--server.port={porta}"], cwd=RAIZ,
    )
    try:
        for _ in range(80):
            if processo.poll() is not None:
                raise RuntimeError("O servidor do Streamlit encerrou antes da captura.")
            try:
                with urlopen(url + "/_stcore/health", timeout=1) as resposta:
                    if resposta.status == 200:
                        break
            except URLError:
                time.sleep(0.25)
        else:
            raise TimeoutError("O servidor local não respondeu.")
        capturar(url)
    finally:
        processo.terminate()
        processo.wait(timeout=15)


if __name__ == "__main__":
    main()
