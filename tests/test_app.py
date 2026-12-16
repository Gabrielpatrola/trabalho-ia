"""Testes de integração da interface com os arquivos da execução final."""

import csv
import json
import re
from pathlib import Path

from streamlit.testing.v1 import AppTest

import comum

RAIZ = Path(__file__).resolve().parents[1]
CLASSES = ("Conservada", "Desmatada")


def linhas(caminho):
    with (RAIZ / caminho).open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def painel(app):
    assert not app.exception and not app.error, (app.exception, app.error)
    return app.get("html")[-1].value


def comparar(painel_html, esperado):
    assert f'>{CLASSES[int(esperado["prevista"])]}</div>' in painel_html
    exibidos = re.findall(r"<b>([01],\d{4})</b>", painel_html)
    assert len(exibidos) == 2
    for i, escore in enumerate(exibidos):
        assert abs(float(escore.replace(",", ".")) - float(esperado[f"score_{i}"])) < 0.00006


def test_inferencia_e_upload(tmp_path, monkeypatch):
    codigo = json.loads((RAIZ / "resultados/selecao.json").read_text())["principal"]
    registros = {
        int(linha["point_id"]): linha
        for linha in linhas("resultados/teste.csv") if linha["modelo"] == codigo
    }
    app = AppTest.from_file(str(RAIZ / "app.py"), default_timeout=60).run()
    assert "Referência do RSDD" not in painel(app)
    assert len(app.selectbox[0].options) == len(registros)
    app.toggle[0].set_value(True).run()
    casos = []
    for opcao in app.selectbox[0].options[:4]:
        app.selectbox[0].select(opcao).run()
        ponto = int(re.search(r"Ponto (\d+)", opcao).group(1))
        esperado = registros[ponto]
        casos.append(esperado)
        saida = painel(app)
        assert f"Previsão · {codigo} ·" in saida
        comparar(saida, esperado)
        assert f'Referência do RSDD — {CLASSES[int(esperado["real"])]}' in saida
        estado = "Acerto" if esperado["prevista"] == esperado["real"] else "Erro"
        assert f"<b>{estado}</b>" in saida

    # A interface deve funcionar no modo de envio sem o manifesto nem o CSV de previsões.
    imagens = {row["sample_id"]: RAIZ / row["image_path"] for row in linhas("dados/manifesto.csv")}
    (tmp_path / "selecao.json").write_bytes((RAIZ / "resultados/selecao.json").read_bytes())
    monkeypatch.setattr(comum, "MANIFESTO", tmp_path / "manifesto.csv")
    monkeypatch.setattr(comum, "RESULTADOS", tmp_path)
    app.radio[0].set_value("Enviar PNG").run()
    # Mesmos pixels sob nomes diferentes, depois outros pixels com o mesmo nome.
    outro_nome = imagens[casos[1]["sample_id"]].name
    for nome, esperado in [("recorte.png", casos[0]), (outro_nome, casos[0]), (outro_nome, casos[1])]:
        png = imagens[esperado["sample_id"]].read_bytes()
        app.file_uploader[0].set_value((nome, png, "image/png")).run()
        saida = painel(app)
        comparar(saida, esperado)
        assert "não consulta referências" in saida
    painel_grande = (RAIZ / "figuras/auditoria.png").read_bytes()
    app.file_uploader[0].set_value(("painel.png", painel_grande, "image/png")).run()
    assert app.error and "20 × 20" in app.error[0].value
    app.file_uploader[0].set_value(("invalido.png", b"invalido", "image/png")).run()
    assert app.error and "Arquivo inválido" in app.error[0].value
    assert not app.exception and len(app.get("html")) == 1
