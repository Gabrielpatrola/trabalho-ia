# Dados do RSDD

O [Remote Sensing Deforestation Dataset](https://doi.org/10.5753/wcama.2023.230675) reúne 1.600 pontos de Mato Grosso, cada um com quatro recortes RGB do Sentinel-2. O [manifesto](manifesto.csv) registra qual recorte entrou no experimento e em qual partição.

## Obter os dados

Na raiz do projeto, execute `python aquisicao.py`. O [script](../aquisicao.py) usa a biblioteca padrão do Python. Ele baixa a [versão 1.0](https://github.com/demusis/srdesmatamentos/releases/tag/1.0), verifica o SHA-256 e extrai os 6.400 PNGs e os arquivos `points.csv`, `imgs.csv` e `bands.csv` em `dados/brutos/`.

Se já tiver o [ZIP original](https://github.com/demusis/srdesmatamentos/releases/download/1.0/rsdd20210130_dataset.zip), salve-o como `dados/brutos/rsdd20210130_dataset.zip` e execute o mesmo comando. O arquivo tem 13.252.788 bytes.

```text
1b4492cfe5a68ca171517c7544911326870a99159f7fafad5071fa1b75e4d7e3  rsdd20210130_dataset.zip
eb4756e85d021516ddd41a6a4807e0a119e9dbe7cd151793da1a2a58d33e3e49  manifesto.csv
```

## Qual imagem representa cada ponto?

O campo `Class` de `points.csv` descreve o ponto no início e no fim do período. O código 0 indica uma área conservada nas duas datas. O código 2 indica uma área que passou de conservada a desmatada. Os CSVs de imagens e bandas não trazem um rótulo para cada data.

A [preparação](../preparacao.py) monta a data a partir do ano, mês e dia de `imgs.csv` e usa o PNG mais recente. O nome do arquivo traz o dia antes do mês. Ordenar pelos nomes mudaria a escolha em [1.228 dos 1.600 pontos](../docs/auditoria_revisao.json). As datas selecionadas vão de 2 de agosto a 30 de setembro de 2017.

## Divisão espacial

| Partição | Conservada | Desmatada | Total | Grupos |
|---|---:|---:|---:|---:|
| Treino | 560 | 559 | 1.119 | 804 |
| Validação | 121 | 122 | 243 | 166 |
| Teste | 119 | 119 | 238 | 179 |

O DBSCAN agrupa pontos ligados por distâncias de até 1 km, inclusive por meio de vizinhos intermediários. O cálculo usa coordenadas em radianos, distância de haversine, raio terrestre de 6.371,0088 km e pelo menos um ponto por grupo. Os 1.149 grupos seguem a ordem crescente dos IDs dos pontos. O maior tem 13 pontos.

Com semente 42, o gerador PCG64 sorteou 10.000 divisões de grupos inteiros, com probabilidades de 70%, 15% e 15%. As metas por classe eram 560, 120 e 120. Entre as divisões com ambas as classes nas três partições, o código escolheu a primeira com a menor soma dos desvios quadráticos em relação às seis metas.

A [auditoria dos arquivos](../resultados/auditoria.json) encontrou 6.400 imagens legíveis, sem duplicatas exatas de pixels. A única imagem preta era de uma data intermediária do ponto 12702. A [inspeção de 24 exemplos](../figuras/auditoria.png) não indicou moldura sistemática. Nenhum ponto foi descartado.

## Campos do manifesto

| Campo | Significado |
|---|---|
| `sample_id`, `image_path` | Nome do PNG sem extensão e caminho relativo à raiz |
| `point_id`, `date` | Identificador original e data selecionada no formato AAAA-MM-DD |
| `original_class`, `label` | Código do ponto e classe da última imagem. 0 vira Conservada (0) e 2 vira Desmatada (1) |
| `latitude`, `longitude` | Coordenadas em graus decimais usadas na divisão e na auditoria |
| `spatial_group_id`, `split` | Grupo de vizinhança e partição |
| `image_hash` | SHA-256 dos 1.200 bytes dos pixels RGB em ordem de linhas, sem o cabeçalho PNG |

Após instalar as [dependências](../requirements.txt), use `python preparacao.py --conferir` para reconstruir o manifesto em uma pasta temporária. Veja também a [análise das imagens de origem](../docs/revisao_artigo.md) e os [créditos dos dados](../docs/referencias.md).

Contains modified Copernicus Sentinel data 2017.
