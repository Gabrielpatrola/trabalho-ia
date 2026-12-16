# Modelos treinados

O arquivo usado pela [aplicação](../app.py) é **[D.pt](D.pt)**. Os outros três permitem conferir a comparação descrita no [artigo](../output/pdf/artigo.pdf).

| Arquivo | Modelo | Onde foi avaliado |
|---|---|---|
| [A.joblib](A.joblib) | Random Forest com 200 árvores | Validação e teste |
| [B.pt](B.pt) | CNN de dois blocos, taxa de aprendizado 0,001 | Validação e teste |
| [C.pt](C.pt) | CNN de dois blocos, taxa de aprendizado 0,0003 | Validação |
| [D.pt](D.pt) | CNN de três blocos, taxa de aprendizado 0,001 | Validação e teste |

## Por que há dois formatos?

O scikit-learn representa a floresta como um conjunto de árvores. O arquivo `.joblib` guarda esse objeto já ajustado. A floresta recebe 54 valores calculados a partir do recorte, com 16 frequências, uma média e um desvio padrão para cada canal RGB.

Os arquivos `.pt` do PyTorch guardam os pesos, a configuração e a época escolhida de cada rede. O [código de inferência](../inferencia.py) reconstrói a [arquitetura](../redes.py), carrega os pesos em CPU e coloca a rede em modo de avaliação.

## Testar uma CNN

Depois da [instalação e aquisição dos dados](../README.md#como-experimentar), execute na raiz do projeto.

```bash
python inferencia.py dados/brutos/Snaps/00040-04-09-2017.png
```

O resultado esperado com D é **Desmatada**, com escore próximo de 0,9086. Para usar outra rede, acrescente `--modelo B` ou `--modelo C`. A [avaliação publicada](../resultados/) excluiu C do teste porque B teve melhor F1 macro na validação.

## Como D classifica o recorte

A entrada é uma imagem RGB de 20 × 20 pixels, com 8 bits por canal. O código divide os valores por 255. Cada bloco aplica uma convolução 3 × 3, ReLU e max pooling 2 × 2. Os três blocos produzem 16, 32 e 64 canais. A média espacial de cada canal alimenta uma camada linear com duas saídas. A maior delas determina a classe, na ordem Conservada (0) e Desmatada (1).

O treino usou 23.714 parâmetros, Adam, entropia cruzada, lotes de até 64 imagens, semente 42 e dropout de 20%. A [configuração](../config.json) detalha os quatro modelos. O [histórico de D](../resultados/historico_D.csv) mostra que a época 29 teve o melhor F1 macro de validação.

O [registro de seleção](../resultados/selecao.json) contém os hashes SHA-256 dos quatro arquivos. O comando `python pipeline.py --rapido` verifica esses hashes e testa uma inferência. Carregue apenas arquivos joblib de origem confiável.
