# Ficha do modelo de aplicação

**CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2**

**D · CNN de três blocos**, taxa de aprendizado 0,001. [Pesos em PyTorch](D.pt) · [Configuração](../config.json) · [Seleção congelada](../resultados/selecao.json) · [Avaliação](../resultados/avaliacao.json)

| Item | Especificação |
|---|---|
| Tarefa | Classificação binária do estado no último recorte disponível de um ponto do RSDD |
| Entrada | Um PNG RGB de 20 × 20 pixels e 8 bits por canal. Tensor em ordem canal, altura e largura, com pixels divididos por 255 |
| Saída | Dois logits convertidos em escores softmax. Argmax na ordem 0 Conservada e 1 Desmatada. A classe positiva é 1 |
| Arquitetura | Três blocos de convolução 3 × 3 com padding 1, ReLU e max pooling 2 × 2. Canais 16, 32 e 64. Média adaptativa global, dropout de 0,2 e camada linear de duas saídas |
| Ajuste | 23.714 parâmetros, Adam, entropia cruzada, lote 64, semente 42, sem aumento. Treino em MPS e inferência em CPU |
| Dados | [RSDD 1.0](../dados/README.md). 1.119 imagens para treino, 243 para validação, 238 para teste. Partições por componentes espaciais de 1 km |
| Seleção | F1 macro de validação 0,8971 na época 29 de 30. Paciência de cinco épocas, menor perda e depois época mais antiga no desempate |
| Integridade | SHA-256 dos pesos `0b40fd6df3308714ea5c90127607dfa5ae06659460a9f890a8ef74db826f5ca8` |

## Teste final

Acurácia de 87,82% e F1 macro de 0,8781 em 238 imagens. Para Desmatada, a precisão foi 87,50% e o recall foi 88,24%.

| Referência | Previsão Conservada | Previsão Desmatada |
|---|---:|---:|
| Conservada | 104 | 15 |
| Desmatada | 14 | 105 |

O [histórico](../resultados/historico_D.csv) contém a evolução por época. As [previsões](../resultados/teste.csv) permitem recalcular os indicadores. A comparação inclui [Random Forest](A.joblib) e [CNN B](B.pt) no teste. A [CNN C](C.pt) foi avaliada apenas na validação. O arquivo joblib deve ser carregado somente se tiver origem confiável e integridade conferida.

**Uso previsto.** Demonstração acadêmica com recortes compatíveis. As pontuações não foram calibradas. Paletas, sensores, escalas, períodos e prevalências diferentes podem alterar o comportamento. A avaliação em uma única partição de 2017 não autoriza inferir desmates futuros, situação legal ou limites geográficos.

## Alcance da divisão

A [auditoria das cenas](../docs/auditoria_revisao.json) mostra que 229 dos 238 recortes de teste compartilham o ID de cena com o treino. O raio de 1 km separa pontos próximos. Não há uma avaliação em cenas totalmente distintas. Os IDs dos pontos têm faixas disjuntas por classe e ficaram fora dos atributos.
