# CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2

**Proposta revisada de projeto de aplicação**<br>
Gabriel Almeida · Universidade Federal de Mato Grosso<br>
PPG em Computação Aplicada · Tópicos Avançados em Inteligência Artificial

## Problema e objetivo

Como distinguir uma área conservada de uma desmatada observando apenas o recorte RGB mais recente de um ponto? A proposta é desenvolver e avaliar uma aplicação que atribua uma dessas duas classes a cada recorte de 20 × 20 pixels do RSDD. Na demonstração, o usuário poderá comparar a previsão com o rótulo de referência e inspecionar erros.

O RSDD reúne imagens Sentinel-2 de Mato Grosso e informações sobre desmates de 2017. A base de [Ventura et al. (2023)](https://doi.org/10.5753/wcama.2023.230675) permite estudar um problema ambiental regional sem baixar cenas completas. Uma imagem de 400 pixels oferece pouco detalhe. Por isso, interessa comparar uma rede convolucional com um classificador baseado na distribuição das cores. Também será investigado o efeito da profundidade da rede e da taxa de aprendizado.

## Dados e classes

O projeto usará o [ZIP da versão 1.0](https://github.com/demusis/srdesmatamentos/releases/tag/1.0), após conferir o SHA-256. A auditoria verificará a integridade e a correspondência dos PNGs com os pontos e as datas. Dos 6.400 recortes previstos, serão selecionados 1.600, um por ponto. A data máxima será construída com ano, mês e dia de `imgs.csv`.

| Classe do ponto em `points.csv` | Estado no início e no fim | Rótulo da última imagem |
|---|---|---|
| 0 | Conservada → conservada | 0 · Conservada |
| 2 | Conservada → desmatada | 1 · Desmatada |

A [regra dos autores](https://github.com/demusis/srdesmatamentos/blob/f3c78e12eaea7c2135cd57fd18b0e970aeb4073e/filters.py#L596-L683) resume os extremos da série. Aplicar o rótulo final às datas anteriores poderia transformar uma imagem ainda conservada em exemplo de desmate.

## Comparação planejada

Todos os classificadores receberão apenas informação RGB. As redes usarão pixels divididos por 255. Cada bloco combinará convolução 3 × 3, ReLU e redução por máximo. A saída terá dois escores, com decisão pelo maior valor. B e C têm a mesma arquitetura e diferem pela taxa de aprendizado. Entre B e D, avalia-se o acréscimo de um bloco, que também aumenta o número de parâmetros.

| Configuração | Representação e modelo | Taxa de aprendizado |
|---|---|---|
| A | Random Forest com histogramas, médias e desvios padrão por canal | Não se aplica |
| B | CNN de dois blocos, 16 e 32 canais | 0,001 |
| C | Mesma arquitetura de B | 0,0003 |
| D | CNN de três blocos, 16, 32 e 64 canais | 0,001 |

## Avaliação e entrega

Antes do treino, pontos a até 1 km serão conectados em grupos, incluindo conexões indiretas. Cada grupo irá para uma única partição. A divisão buscará 70% para treino, 15% para validação e 15% para teste, com equilíbrio de classes e semente 42. As coordenadas servirão à separação e à auditoria.

O F1 macro de validação orientará a escolha dos pesos, da taxa da rede de dois blocos e da CNN da aplicação. Após fixar as escolhas, o teste comparará A, a melhor entre B e C e a rede D. A análise incluirá acurácia, precisão, recall, F1 e suporte por classe, matrizes de confusão e exemplos de acertos e erros. **Desmatada** será a classe positiva.

A entrega reunirá a aplicação em Streamlit, o manifesto das imagens, código, pesos, previsões e artigo científico. Com uma única divisão espacial, as conclusões serão descritivas e restritas à amostra. Prever desmates futuros, delimitar polígonos e julgar a legalidade de intervenções ficam fora do escopo.

[Referências e notas de leitura](referencias.md)
