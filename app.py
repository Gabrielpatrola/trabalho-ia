"""Demonstração local da CNN escolhida pela validação do RSDD."""

import base64
import csv
import io
from datetime import date
from hashlib import sha256
from html import escape

import streamlit as st
from PIL import Image

from comum import MANIFESTO, MODELOS, RAIZ, RESULTADOS, ler, sha
from inferencia import carregar, prever

SELECAO = RESULTADOS / "selecao.json"
TESTE = RESULTADOS / "teste.csv"
CLASSES = ("Conservada", "Desmatada")
CORES = ("#12604f", "#a94c28")


def abrir_png(conteudo):
    """Confere o tipo pelo conteúdo e rejeita entradas que alterariam a tarefa."""
    if len(conteudo) > 1024**2:
        raise ValueError("O arquivo supera o limite de 1 MB.")
    try:
        with Image.open(io.BytesIO(conteudo), formats=["PNG"]) as img:
            # O Pillow também apresenta PNG RGB de 16 bits como RGB de 8 bits.
            # No cabeçalho IHDR, o byte 24 informa a profundidade original.
            if (img.size != (20, 20) or img.mode != "RGB" or conteudo[24] != 8
                    or img.is_animated or "transparency" in img.info):
                raise ValueError("Use um PNG RGB de 20 × 20 pixels e 8 bits por canal, "
                                 "sem transparência nem animação.")
            img.verify()
        with Image.open(io.BytesIO(conteudo), formats=["PNG"]) as img:
            # Exibição e inferência usam os mesmos pixels, sem metadados do envio.
            return Image.frombytes("RGB", img.size, img.tobytes())
    except (OSError, SyntaxError, Image.DecompressionBombError) as erro:
        raise ValueError("Arquivo inválido ou corrompido. Envie um PNG RGB de 20 × 20 pixels.") from erro


def ler_csv(caminho):
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


@st.cache_data(show_spinner=False)
def exemplos(principal, versao_manifesto, versao_teste):
    """A tabela de teste só ordena a lista. Cada inferência usa a imagem e a CNN."""
    linhas = sorted(
        (row for row in ler_csv(MANIFESTO) if row["split"] == "teste"),
        key=lambda row: int(row["point_id"]),
    )
    if not linhas:
        raise ValueError("A partição de teste está vazia.")
    classes = {
        row["sample_id"]: (int(row["real"]), int(row["prevista"]))
        for row in ler_csv(TESTE) if row["modelo"] == principal
    } if versao_teste else {}
    # Primeiro exemplo por ordem de ID para cada tipo de acerto e de erro.
    primeiros = {}
    for row in linhas:
        tipo = classes.get(row["sample_id"])
        if tipo is not None:
            primeiros.setdefault(tipo, row)
    frente = [primeiros[tipo] for tipo in [(0, 0), (1, 1), (0, 1), (1, 0)] if tipo in primeiros]
    return frente + [row for row in linhas if row not in frente]


@st.cache_resource(show_spinner=False)
def carregar_modelo(principal, hash_esperado):
    # Identificador e SHA-256 dos pesos formam a chave do cache de recursos.
    modelo = carregar()
    if modelo.id != principal:
        raise ValueError("O identificador do modelo diverge da seleção salva.")
    if tuple(modelo.config["classes"]) != CLASSES:
        raise ValueError("A ordem das classes diverge da configuração de inferência.")
    return modelo


def data_br(linha):
    return date.fromisoformat(linha["date"]).strftime("%d/%m/%Y")


def preparar_erro(erro):
    detalhe = str(erro).replace(f"{RAIZ}/", "")
    st.error(f"Não foi possível executar a demonstração. {type(erro).__name__} — {detalhe}")
    st.write("Com o ambiente ativado, recupere os PNGs e confira a execução arquivada.")
    st.code("python aquisicao.py\npython pipeline.py --rapido", language="bash")
    st.write("Se faltarem pesos ou resultados, restaure o pacote entregue. "
             "Para treinar de novo em pasta separada, execute o comando abaixo "
             "e abra o app na nova pasta indicada.")
    st.code("python pipeline.py --nova-execucao", language="bash")
    st.stop()


def selecionar(selecao):
    col1, col2, col3 = st.columns([3, 4, 2.4], vertical_alignment="center")
    fonte = col1.radio("Origem do recorte", ["Teste", "Enviar PNG"], horizontal=True,
                       label_visibility="collapsed")
    if fonte == "Enviar PNG":
        st.write("Envie um PNG RGB de 20 × 20 pixels e 8 bits por canal, sem transparência nem animação. "
                 "A aplicação não verifica a origem nem a data do recorte enviado. "
                 "Fotos comuns e cenas inteiras estão fora da avaliação.")
        envio = st.file_uploader("Arquivo PNG", type=["png"], label_visibility="collapsed")
        if envio is None:
            st.stop()
        try:
            return abrir_png(envio.getvalue()), None, False
        except ValueError as erro:
            st.error(str(erro))
            st.stop()

    try:
        manifesto_sha = sha(MANIFESTO)
        if manifesto_sha != selecao["sha256_manifesto"]:
            raise ValueError("O manifesto diverge da seleção salva.")
        linhas = exemplos(selecao["principal"], manifesto_sha, sha(TESTE) if TESTE.exists() else None)
    except (ValueError, KeyError, OSError) as erro:
        preparar_erro(erro)
    opcoes = {
        f"Caso {i:02d}  ·  Ponto {int(linha['point_id']):05d}  ·  {data_br(linha)}": linha
        for i, linha in enumerate(linhas, 1)
    }
    chave = col2.selectbox("Exemplo do teste", opcoes.keys(), label_visibility="collapsed")
    revelar = col3.toggle("Revelar referência", value=False)
    linha = opcoes[chave]
    try:
        imagem = abrir_png((RAIZ / linha["image_path"]).read_bytes())
        if sha256(imagem.tobytes()).hexdigest() != linha["image_hash"]:
            raise ValueError("Os pixels deste recorte divergem do manifesto.")
        return imagem, int(linha["label"]), revelar
    except (OSError, ValueError) as erro:
        preparar_erro(erro)


def imagem_html(imagem):
    """Ampliação por vizinho mais próximo apenas para exibição."""
    buf = io.BytesIO()
    imagem.save(buf, format="PNG")
    src = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    return f"""
      <div class="amostra">
        <img class="ampliada" src="{src}" width="280" height="280" alt="Recorte ampliado 14 vezes">
        <div class="original"><img src="{src}" width="20" height="20" alt="Recorte original">
        Original 20 × 20 px &nbsp;·&nbsp; Ampliação 14×</div>
      </div>"""


def resultado(imagem, modelo, escores, real, revelar):
    prevista = int(escores.argmax())
    barras = ""
    for classe, valor in enumerate(escores):
        escore = f"{float(valor):.4f}".replace(".", ",")
        barras += f"""
        <div class="rotulo"><span>{CLASSES[classe]}</span><b>{escore}</b></div>
        <div class="barra"><div style="width:{float(valor)*100:.4f}%;background:{CORES[classe]}"></div></div>"""
    referencia = ""
    if real is not None and revelar:
        estado = "Acerto" if real == prevista else "Erro"
        referencia = f'<div class="ref {estado}"><b>{estado}</b> · Referência do RSDD — {CLASSES[real]}</div>'
    elif real is not None:
        referencia = '<div class="ref">Revele a referência para conferir a classificação.</div>'
    else:
        referencia = '<div class="ref">A aplicação não consulta referências para arquivos enviados.</div>'
    st.html(f"""
    <div class="painel">
      {imagem_html(imagem)}
      <div class="leitura">
        <div class="modelo">Previsão · {escape(modelo.id)} · {escape(modelo.nome)}</div>
        <div class="predita" style="color:{CORES[prevista]}">{CLASSES[prevista]}</div>
        {barras}
        <div class="nota">O maior escore softmax define a classe. Os escores não são probabilidades calibradas de acerto.</div>
        {referencia}
      </div>
    </div>
    <div class="rodape">A avaliação cobre os recortes de teste do RSDD em 2017. A CNN classifica cada recorte inteiro.
    Ela não delimita áreas, calcula hectares, prevê desmatamento futuro ou determina a legalidade de uma intervenção.</div>""")


TOPO = """
<style>
[data-testid="stMainBlockContainer"] {max-width: 1080px; padding: 3.2rem 2rem 2rem}
[data-testid="stHeader"] {background:transparent}
[data-testid="stFileUploaderDropzoneInstructions"]>*,
[data-testid="stFileUploaderDropzone"]:has([data-testid="stFileUploaderDropzoneInstructions"]) button>*{display:none}
[data-testid="stFileUploaderDropzoneInstructions"]:after{content:"PNG de até 1 MB"}
[data-testid="stFileUploaderDropzone"]:has([data-testid="stFileUploaderDropzoneInstructions"]) button:after{content:"Escolher arquivo"}
.cabecalho,.painel,.rodape{font-family:inherit;color:#16372f}
.faixa,.modelo{font-weight:650;color:#346158;text-transform:uppercase;letter-spacing:.11em;font-size:13px}
.faixa{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;border-bottom:1px solid #cad8d2;padding-bottom:12px}
.titulo{font-size:clamp(27px,3.7vw,43px);letter-spacing:-.035em;font-weight:700;line-height:1.1;margin:20px 0 8px}
.subtitulo{color:#48605b;font-size:18px;margin-bottom:4px}
.painel{display:grid;grid-template-columns:42% 58%;border:1px solid #d8e1da;border-radius:16px;overflow:hidden;background:white}
.amostra{display:flex;align-items:center;justify-content:center;flex-direction:column;background:#edf2ec;padding:28px 0 22px}
.ampliada{image-rendering:pixelated;max-width:100%;object-fit:contain}
.original{display:flex;align-items:center;justify-content:center;gap:10px;margin-top:14px;font-size:15px}
.leitura{padding:32px 8%;align-self:center}
.modelo{font-size:13px;letter-spacing:.07em}
.predita{font-size:40px;font-weight:700;letter-spacing:-.03em;line-height:1.2;margin:2px 0 20px}
.rotulo{display:flex;justify-content:space-between;font-variant-numeric:tabular-nums;font-size:17px}
.barra,.barra>div{height:9px;border-radius:3px}
.barra{margin:5px 0 12px;background:#e7ece8}
.nota,.rodape{font-size:15px;color:#4c655f;line-height:1.35}
.ref{margin-top:18px;padding:12px 16px;background:#f2f4f2;border-radius:7px;font-size:17px}
.Acerto{background:#deefe8;color:#104e3d}
.Erro{background:#fbe9df;color:#7b3015}
.rodape{margin:16px auto 0}
@media(max-width:800px){
 [data-testid="stMainBlockContainer"]{padding:3.3rem 1rem 1.5rem}
 .painel{grid-template-columns:100%}
 .leitura{padding:24px 6%}
 .amostra{padding:20px 0}
 .original,.faixa,.modelo{font-size:13px}
 .predita{font-size:32px}
}
</style>
<div class="cabecalho">
  <div class="faixa"><span>RSDD &nbsp; / &nbsp; Sentinel-2 &nbsp; / &nbsp; Mato Grosso</span>
  <span>UFMT &nbsp; / &nbsp; PPGCOMP</span></div>
  <div class="titulo" role="heading" aria-level="1">Área conservada ou desmatada?</div>
  <div class="subtitulo">O teste usou um recorte RGB de 20 × 20 pixels por ponto, na última data disponível no RSDD.</div>
</div>"""


def main():
    st.set_page_config(page_title="RSDD · Mato Grosso", layout="wide")
    st.html(TOPO)
    try:
        selecao = ler(SELECAO)
        principal = selecao["principal"]
        pesos = MODELOS / f"{principal}.pt"
        pesos_sha = sha(pesos)
        if pesos_sha != selecao["checkpoints"][principal]:
            raise ValueError("Os pesos divergem da seleção salva.")
        modelo = carregar_modelo(principal, pesos_sha)
    except Exception as erro:
        preparar_erro(erro)
    imagem, real, revelar = selecionar(selecao)
    try:
        escores = prever(modelo, imagem)
    except Exception as erro:
        preparar_erro(erro)
    resultado(imagem, modelo, escores, real, revelar)


if __name__ == "__main__":
    main()
