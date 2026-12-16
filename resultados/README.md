# Resultados do experimento

A comparação tem duas etapas. A primeira usa 243 recortes para escolher os modelos e as épocas. A segunda mede o desempenho em outros 238 recortes, com os pesos já definidos. A [lista dos pontos](../dados/manifesto.csv) identifica a partição de cada exemplo.

## Por que a CNN C ficou fora do teste?

O teste previa três modelos. Além do Random Forest e da rede de três blocos, entraria a melhor das duas redes de dois blocos. B e C diferiam apenas na taxa de aprendizado. B obteve o maior F1 macro entre as duas e ficou com a vaga.

| Modelo | Taxa de aprendizado | Época escolhida | Acurácia na validação | F1 macro na validação |
|---|---:|---:|---:|---:|
| A, Random Forest | — | — | 84,36% | 0,8432 |
| B, dois blocos | 0,001 | 25 | 87,65% | 0,8762 |
| C, dois blocos | 0,0003 | 27 | 84,36% | 0,8432 |
| D, três blocos | 0,001 | 29 | 89,71% | 0,8971 |

O F1 macro dá o mesmo peso às duas classes. Para cada rede, o treino guardou os pesos da época de maior F1 macro. Em caso de empate, prevaleceu a menor perda de validação e, se necessário, a época mais antiga. A rede D teve o melhor resultado entre as três CNNs e passou a ser o modelo da [aplicação](../app.py).

![Evolução do F1 macro na validação e perdas de treino e validação da CNN D](../artigo/figuras/curvas.png)

Em D, o F1 macro caiu de 0,8971 na época 29 para 0,8543 na última. A aplicação usa os pesos da época 29. Os valores de cada época estão nos históricos de [B](historico_B.csv), [C](historico_C.csv) e [D](historico_D.csv). A [seleção](selecao.json) registra a decisão tomada antes do teste.

## Em quais recortes os modelos discordaram?

| Modelo | Acertos | Falsos positivos | Falsos negativos | Acurácia | F1 macro |
|---|---:|---:|---:|---:|---:|
| A | 187 | 25 | 26 | 78,57% | 0,7857 |
| B | 198 | 20 | 20 | 83,19% | 0,8319 |
| D | 209 | 15 | 14 | 87,82% | 0,8781 |

D acertou 30 recortes que a floresta errou. Em outros oito, a floresta acertou e D errou. Daí a diferença de 22 acertos entre D e A.

Dos 29 recortes em que D errou, B também errou 28. D acertou 12 recortes que B errou. O inverso aconteceu uma única vez.

A classe positiva é **Desmatada**. Das 120 vezes em que D indicou desmatamento, 105 coincidiram com a referência, uma precisão de 87,50%. Dos 119 recortes que o RSDD identifica como desmatados, D reconheceu 105, uma sensibilidade de 88,24%.

As [matrizes de confusão](../figuras/matrizes.png) separam os acertos e erros por classe. A [galeria](../figuras/galeria.png) mostra exemplos de cada tipo de decisão de D.

## Como conferir os números

- [metricas.csv](metricas.csv) reúne as sete combinações de modelo e partição. Há também arquivos separados de [validação](metricas_validacao.csv) e [teste](metricas_teste.csv).
- [teste.csv](teste.csv) tem três linhas por recorte, uma por modelo. Para comparar duas previsões, use o mesmo `sample_id`. A coluna `real` contém a referência do RSDD, `prevista` contém a decisão e `score_1` é o escore de Desmatada.
- As previsões de validação ficam em arquivos separados para [A](validacao_A.csv), [B](validacao_B.csv), [C](validacao_C.csv) e [D](validacao_D.csv). Embora A e C tenham a mesma matriz nessa etapa, elas discordaram em 26 recortes.
- [avaliacao.json](avaliacao.json) registra a origem das previsões. Os arquivos [A.json](A.json), [B.json](B.json), [C.json](C.json) e [D.json](D.json) registram parâmetros, versões e hashes de cada ajuste.

O [guia de reprodução](../docs/) explica como recalcular essas decisões. A [análise da divisão espacial](../docs/revisao_artigo.md) mostra por que os resultados de uma única divisão de 2017 não permitem estimar o desempenho em novas imagens de satélite.
