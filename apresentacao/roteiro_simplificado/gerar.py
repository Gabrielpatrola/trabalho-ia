import argparse
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

if not __debug__:
    raise RuntimeError("Execute sem -O para verificar a diagramação.")
P = Path(__file__).resolve().parent
raiz = P.parents[1]
parser = argparse.ArgumentParser(
    description="Gera o roteiro da aula a partir das falas e dos slides em PDF."
)
parser.add_argument("--saida", type=Path, default=raiz / "output/pdf/roteiro-simplificado.pdf")
args = parser.parse_args()
out = args.saida
if out.exists():
    parser.error("O PDF já existe. Escolha outro caminho com --saida.")
out.parent.mkdir(exist_ok=True, parents=True)
fontdir = Path(os.environ.get("RSDD_ARIAL_DIR", "/System/Library/Fonts/Supplemental"))
if not all((fontdir / nome).is_file() for nome in ("Arial.ttf", "Arial Bold.ttf")):
    parser.error("Defina RSDD_ARIAL_DIR com a pasta de Arial.ttf e Arial Bold.ttf.")
temporario = TemporaryDirectory()
miniaturas = Path(temporario.name)
subprocess.run(
    ["pdftoppm", "-png", "-scale-to", "620", P.parent / "RSDD.pdf", miniaturas / "slide"], check=True
)
assert sorted(miniaturas.glob("*.png")) == [miniaturas / f"slide-{i:02d}.png" for i in range(1, 12)]
for k, n in [("A", "Arial"), ("AB", "Arial Bold")]:
    pdfmetrics.registerFont(TTFont(k, str(fontdir / (n + ".ttf"))))
pdfmetrics.registerFontFamily("A", normal="A", bold="AB")
W, H = A4
c = Canvas(str(out), pagesize=A4, invariant=True)
c.setTitle("RSDD | Roteiro simplificado de apresentação")
c.setAuthor("Gabriel Almeida")
c.setSubject("Fala para os 11 slides da apresentação de Tópicos Avançados em Inteligência Artificial")
blue = "#204BCC"
navy = "#112238"
grey = "#4A6075"
light = "#D3DDED"
steps = [
    "0:00",
    "0:30",
    "1:30",
    "3:00",
    "4:15",
    "6:00",
    "8:00",
    "9:30",
    "11:00",
    "12:15",
    "13:20",
    "13:30",
]
slides = [
    s.strip().splitlines()
    for s in P.joinpath("falas.txt").read_text(encoding="utf-8").split("# ")
    if s.strip()
]
assert len(slides) == 11
width = W - 78


def line(x, y, w, col=light, lw=0.7):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(lw)
    c.line(x, H - y, x + w, H - y)


def text(x, y, s, size=11, font="AB", color=navy, right=False):
    c.setFillColor(HexColor(color))
    c.setFont(font, size)
    (c.drawRightString if right else c.drawString)(x, H - y, s)


def para(txt, size, leading, bold=False, cor=navy):
    return Paragraph(
        txt,
        ParagraphStyle(
            "body",
            fontName="AB" if bold else "A",
            fontSize=size,
            leading=leading,
            textColor=HexColor(cor),
            splitLongWords=False,
            allowWidows=1,
            allowOrphans=1,
        ),
    )


def contents(parts, size, sep):
    els = []
    for x in parts:
        if x.startswith("@"):
            t = para(escape(x[1:]), 12.3, 15, True, blue)
            h = t.wrap(width - 23, 700)[1] + 12
            els.append((True, t, h))
        else:
            b = escape(x).split("**")
            t = para(
                "".join("<b>" + a + "</b>" if i % 2 else a for i, a in enumerate(b)), size, size * 1.26
            )
            h = t.wrap(width, 700)[1]
            els.append((False, t, h))
    return els, sum(e[2] for e in els) + (len(els) - 1) * sep


def dest(i):
    return f"slide-{i:02d}"


def mini(n, x, y, w):
    h = w * 349 / 620
    c.drawImage(str(miniaturas / f"slide-{n:02d}.png"), x, H - y - h, w, h, mask="auto")
    c.setStrokeColor(HexColor(light))
    c.setLineWidth(0.6)
    c.rect(x, H - y - h, w, h, fill=0, stroke=1)


def md(t, s):
    return pdfmetrics.stringWidth(t, "AB", s)


counts = []
for n, (title, *parts) in enumerate(slides, 1):
    c.bookmarkPage(dest(n))
    c.addOutlineEntry(f"{n}. {title}", dest(n))
    text(39, 37, "GABRIEL ALMEIDA     /     UFMT     /     RSDD", 10, "AB", grey)
    text(W - 39, 37, "ROTEIRO DE FALA", 10, "AB", grey, True)
    track = (width - 10 * 4) / 11
    for j in range(11):
        line(
            39 + j * (track + 4), 51, track, blue if j == n - 1 else "#A0B9F4" if j < n else "#E0E6F1", 3
        )
    text(39, 83, f"SLIDE {n:02d}", 15, "AB", blue)
    text(149, 83, steps[n - 1] + " a " + steps[n], 14, "A", grey)
    tsize = 24
    while md(title, tsize) > 356:
        tsize -= 0.5
    text(39, 117, title, tsize, "AB")
    text(39, 140, "Leia o texto escuro. As instruções em azul são para você.", 11, "A", grey)
    if n != 11:
        mini(n, W - 181, 65, 142)
    line(39, 159, width)
    y = 174
    maxy = 753 if n == 9 else 769
    for candidate in range(41, 25, -1):
        size = candidate / 2
        sep = max(7, (size - 9) * 1.18)
        els, h = contents(parts, size, sep)
        if y + h <= maxy:
            break
    assert y + h < maxy + 0.01, (n, y, h)
    if n == 11:
        mini(n, 56, y + 5, W - 112)
        y += 302
    for action, t, v in els:
        if action:
            c.setFillColor(HexColor("#EFF4FF"))
            c.rect(39, H - y - v, width, v, stroke=0, fill=1)
            c.setFillColor(HexColor(blue))
            c.rect(39, H - y - v, 2.8, v, stroke=0, fill=1)
            t.drawOn(c, 51, H - y - v + 6)
            if n == 9 and "Caso 01" in t.getPlainText():
                c.linkURL(
                    "http://127.0.0.1:8501", (39, H - y - v, W - 39, H - y), relative=0, thickness=0
                )
        else:
            t.drawOn(c, 39, H - y - v)
        y += v + sep
    if n == 9:
        text(
            39,
            766,
            "Se o aplicativo não abrir, use a captura do slide 9 e explique o Caso 03.",
            11.3,
            "AB",
            blue,
        )
    words = sum(len(q.split()) for q in parts if not q.startswith("@"))
    counts.append(words)
    print(n, size, round(y - sep), words)
    assert y - sep <= 769
    line(39, 785, width)
    if n < 11:
        nextname = slides[n][0]
        text(39, 811, f"A seguir     {n + 1:02d}   {nextname}", 11.3, "AB", blue)
        c.linkRect("", dest(n + 1), (35, 15, W - 92, 54), thickness=0)
    else:
        text(39, 811, "Fim da apresentação", 11.3, "AB", blue)
    text(W - 39, 811, f"{n} / 11", 11, "AB", grey, True)
    c.showPage()
print("Total de palavras da fala", sum(counts))
c.save()
temporario.cleanup()
