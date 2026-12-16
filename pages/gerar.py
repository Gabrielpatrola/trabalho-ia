"""Empacota a CNN D e somente as entradas da demonstração num único HTML estático."""
from pathlib import Path
import csv
import base64
import hashlib
import json
import torch
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
def rows(path):
    with (ROOT/path).open(encoding="utf8") as arq:
        return list(csv.DictReader(arq))

def sha(buf):
    return hashlib.sha256(buf).hexdigest()

def b64(buf):
    return base64.b64encode(buf).decode("ascii")

sel=json.loads((ROOT/"resultados/selecao.json").read_text())
weight=ROOT/"modelos/D.pt"
if sel["principal"]!="D" or sha(weight.read_bytes())!=sel["checkpoints"]["D"]:
    raise ValueError("Seleção ou pesos incompatíveis com esta versão da CNN.")
ck=torch.load(weight,map_location="cpu",weights_only=True)
assert ck["epoca"]==29 and ck["config"]["classes"]==["Conservada","Desmatada"]
assert ck["config"]["experimentos"]["D"]["canais"]==[16,32,64]
assert sha((ROOT/"dados/manifesto.csv").read_bytes())==sel["sha256_manifesto"]
# Somente os oito tensores float32. Nenhum arquivo Python serializado no navegador.
camadas={}
for i in (0,3,6,12):
    for key in ("weight","bias"):
        k=f"{i}.{key}"
        camadas[k]=b64(ck["pesos"][k].numpy().astype("<f4").tobytes())
assert set(camadas)==set(ck['pesos'])
teste=sorted((r for r in rows('dados/manifesto.csv') if r["split"]=="teste"),key=lambda r:int(r["point_id"]))
# A tabela de decisões serve somente para ordenar os primeiros exemplos, como no Streamlit.
pred={r['sample_id']:r for r in rows('resultados/teste.csv') if r['modelo']=='D'}
ordem=[next(r for r in teste if pred[r['sample_id']]["real"]+pred[r["sample_id"]]["prevista"]==c) for c in ("00","11","01","10")]
assert [r['point_id'] for r in ordem]==['12639','40','13958','2951']
casos=[]
for r in ordem+[x for x in teste if x not in ordem]:
    with Image.open(ROOT/r["image_path"]) as im:
        assert im.size==(20,20) and im.mode=="RGB"
        pixels=im.tobytes()
        assert sha(pixels)==r["image_hash"]
        casos.append([r['point_id'].zfill(5),r['date'],int(r['label']),b64(pixels)])
assert len(casos)==len(pred)==238
html=(HERE/"pagina.html.in").read_text(encoding="utf8")
for chave,dados in [('MODELO',camadas),('CASOS',casos)]:
    tag="__"+chave+"__"
    assert html.count(tag)==1
    html=html.replace(tag,json.dumps(dados,separators=(',',':')))
assert all(x not in html for x in ('/Users/','latitude','longitude','score_0','score_1','prevista','{{','{%'))
(HERE/'index.html').write_text(html,encoding="utf8")
print(len(casos),'recortes. SHA-256',sha(html.encode()),len(html.encode()),'bytes.')
