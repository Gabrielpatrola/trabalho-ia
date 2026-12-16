# Ficha do conjunto de dados

**CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2**

**RSDD 1.0, recorte de última data.** [Release dos autores](https://github.com/demusis/srdesmatamentos/releases/tag/1.0) · [Artigo](https://doi.org/10.5753/wcama.2023.230675) · [Notas de origem e rótulos](../docs/referencias.md)

- O ZIP oficial rsdd20210130_dataset.zip tem 13.252.788 bytes. SHA-256 `1b4492cfe5a68ca171517c7544911326870a99159f7fafad5071fa1b75e4d7e3`.
- O [manifesto](manifesto.csv) fixa 1.600 pontos de Mato Grosso, 800 por classe, e a distribuição em 1.149 grupos. SHA-256 `eb4756e85d021516ddd41a6a4807e0a119e9dbe7cd151793da1a2a58d33e3e49`.
- A entrada é um PNG Sentinel-2 em RGB com 20 × 20 pixels. Os autores normalizaram os canais ao produzir os recortes. Cada PNG inclui o entorno da área central. Não se atribui ao quadro inteiro a área física da região de interesse.
- O alvo descreve a data máxima de cada ponto, entre 02/08 e 30/09/2017. Classe original 0 significa conservada nos dois extremos e fornece 0, Conservada. Classe original 2 identifica a passagem de conservada a desmatada e fornece 1, Desmatada. Não há rótulo por linha nos CSVs de imagens ou bandas.

| Partição | Conservada | Desmatada | Total | Grupos |
|---|---:|---:|---:|---:|
| Treino | 560 | 559 | 1.119 | 804 |
| Validação | 121 | 122 | 243 | 166 |
| Teste | 119 | 119 | 238 | 179 |

O DBSCAN utiliza latitude e longitude em radianos com distância haversine, raio da Terra de 6.371,0088 km, raio de ligação de 1 km e mínimo de um ponto. Os IDs dos componentes seguem a ordem crescente dos pontos. Cada grupo foi sorteado integralmente com chances de 70%, 15% e 15%. O gerador PCG64 com semente 42 criou 10.000 candidatas. A regra escolheu o primeiro mínimo da soma dos quadrados dos desvios em relação a 560, 120 e 120 amostras de cada classe. O maior grupo tem 13 pontos.

## Recuperar a versão da execução

Na raiz do repositório, execute `python aquisicao.py` com Python 3.12. O [script](../aquisicao.py) usa a biblioteca padrão. Ele confere o hash do ZIP antes de extrair `points.csv`, `imgs.csv`, `bands.csv` e os 6.400 PNGs em `dados/brutos/`. Se o download automático não estiver disponível, salve o [arquivo original](https://github.com/demusis/srdesmatamentos/releases/download/1.0/rsdd20210130_dataset.zip) nessa pasta e repita o comando. Após instalar as [dependências](../requirements.txt), use `python preparacao.py --conferir` para comparar a seleção com o manifesto.

**Contains modified Copernicus Sentinel data 2017**. Consulte o [aviso do Copernicus](https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice) e as [notas sobre o uso dos dados](../docs/referencias.md). A licença do software de origem não foi atribuída ao ZIP.

## Auditoria

A [auditoria em JSON](../resultados/auditoria.json) confirma 6.400 PNGs legíveis, sem faltas nem duplicatas exatas de pixels. A única imagem com borda uniforme é inteiramente preta, no ponto 12702 em 15/08/2017. A cronologia selecionou o PNG de 04/09 daquele ponto. A [amostra de 24 recortes](../figuras/auditoria.png) não mostrou moldura ou marca sistemática. Nenhum PNG contém vermelho puro (255, 0, 0), cor da marca opcional dos autores. As bordas foram mantidas e nenhum ponto foi descartado.

## Dicionário do manifesto

| Campo | Conteúdo |
|---|---|
| sample_id e image_path | Nome sem extensão, com ponto de cinco dígitos e data DD-MM-AAAA, e caminho relativo à raiz do projeto |
| point_id e date | Identificador original e data em AAAA-MM-DD, calculada de Year, Month e Day |
| original_class e label | Código do ponto e rótulo binário da imagem final |
| latitude e longitude | Graus decimais, somente para divisão e auditoria |
| spatial_group_id e split | Componente espacial e partição fixa |
| image_hash | SHA-256 dos 1.200 bytes de pixels RGB, em ordem de linhas, sem cabeçalho PNG |

**Uso e limites.** A avaliação de referência é a da [CNN D](../modelos/README.md). Os rótulos provêm de um procedimento que inclui limiares de NDVI. As classes balanceadas não estimam a frequência real de desmatamento. A amostra não fundamenta laudos ambientais, previsão futura, delimitação de polígonos ou generalização irrestrita. Os dados brutos ficam locais e podem ser recuperados com `python aquisicao.py` na raiz do projeto.

## Alcance da divisão

A [auditoria das cenas](../docs/auditoria_revisao.json) mostra que 229 dos 238 recortes de teste compartilham o ID de cena com o treino. O raio de 1 km separa pontos próximos. Não há uma avaliação em cenas totalmente distintas. Os IDs dos pontos têm faixas disjuntas por classe e ficaram fora dos atributos.
