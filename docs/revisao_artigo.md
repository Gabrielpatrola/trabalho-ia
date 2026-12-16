# Revisão do artigo de 15 de dezembro de 2026

[Artigo em PDF](../output/pdf/artigo.pdf) · [Texto em LaTeX](../artigo/main.tex) · [Bibliografia](../artigo/referencias.bib)

A revisão manteve a divisão dos dados, os pesos e as previsões da execução original. Os dois pontos que mais afetam a leitura dos resultados são a escolha dos modelos antes do teste e a presença de recortes da mesma imagem de satélite em partições diferentes.

## O que o rótulo representa

A seção 2.1 distingue a validação dos registros de desmatamento pela SEMA-MT da classificação dos recortes. O [artigo do RSDD](https://sol.sbc.org.br/index.php/wcama/article/view/25106/24927) descreve a primeira etapa. Para construir a classe de cada ponto, os autores combinaram o estado inicial e o final da vegetação, conforme a [função de rotulagem](https://github.com/demusis/srdesmatamentos/blob/1.0/filters.py#L596-L683).

Por isso a avaliação mede a concordância com a referência do RSDD na última data. Um único recorte pode conter diferentes tipos de cobertura. A classe vale para o ponto, e o modelo produz uma decisão por recorte.

## Da validação ao teste

Três CNNs participaram da validação e duas chegaram ao teste. A [seleção](../resultados/selecao.json) escolheu B entre as redes de dois blocos e D para a aplicação. O resumo e a Tabela 3 agora distinguem as duas etapas.

A versão anterior dizia que nenhuma CNN havia atingido o critério de parada. O [histórico de B](../resultados/historico_B.csv) mostra que o melhor resultado veio na época 25. Ao fim da época 30, B completou cinco épocas sem melhora. Isso acionou a [condição de parada](../treino.py#L112-L118) no próprio limite do treino. As três redes completaram as 30 épocas.

D obteve F1 macro de 0,8971 na época 29 e 0,8543 na 30. A queda isolada é insuficiente para diagnosticar sobreajuste. A comparação de B com D também exige cuidado. Além da profundidade, o número de parâmetros mudou de 5.154 para 23.714.

A revisão comparou as [previsões](../resultados/teste.csv) por `sample_id`. D acertou 12 recortes que B errou, mas errou um que B acertou. A [análise dos erros](../resultados/) detalha a mesma comparação com o Random Forest.

## Por que separar os pontos não separou as imagens

A [preparação](../preparacao.py) manteve na mesma partição os pontos ligados por distâncias de até 1 km. A menor distância entre partições foi de 1,017 km. O [manifesto](../dados/manifesto.csv) permite conferir a qual grupo pertence cada ponto.

![Pontos 3654 e 3649, em grupos distintos, separados por 1,05 km e recortados da mesma imagem de satélite](../artigo/figuras/cena.png)

*Figura 6 do artigo. Os pontos 3654 e 3649 pertencem aos grupos 181 e 180. Ambos vêm da imagem 2190061, de 24 de setembro de 2017. A escala de 500 m vale para o esquema central.*

Esse é o par mais próximo entre os recortes de treino e teste com a mesma origem. Para identificá-lo, a [auditoria](../auditoria.py) e o [gerador das figuras](../artigo/gerar.py) cruzam o ponto e a data do manifesto com o campo `ImageId (Earth Explorer)` de `imgs.csv`.

Das 90 imagens de origem do teste, 83 também forneceram recortes ao treino. Elas respondem por 229 dos 238 recortes de teste. Dos nove restantes, um também compartilha a origem com a validação. Os [dados da auditoria](auditoria_revisao.json) quantificam a sobreposição. Não permitem estimar quanto ela afetou a acurácia.

## O que falta testar

O [estudo de viabilidade](../scripts/conferir_origens.py) uniu pontos por proximidade de até 1 km ou por origem comum. A regra produziu 114 componentes e permitiu formar três conjuntos balanceados de 1.120, 240 e 240 pontos. A análise apenas contou os exemplos. Não houve treinamento nem medição de desempenho com essa divisão.

A seção 4 propõe também antecipar desmatamentos com séries de imagens. Isso exigiria saber quais pontos ainda estavam conservados na data da previsão e acompanhar o que aconteceu depois. A classe final do RSDD, sozinha, não fornece essa informação.

## Fontes e conferência

O artigo usa [Karasiak et al. (2022)](https://doi.org/10.1007/s10994-021-05972-1) para discutir dependência espacial. Os [slides da aula](../apresentacao/) mantêm a leitura de [Panacho Ferreira et al. (2025)](https://doi.org/10.22456/2175-2745.143490) sobre classificação agrícola. Os dois materiais apresentam os mesmos resultados do RSDD.

A conferência da revisão reproduziu o manifesto byte a byte e recalculou as decisões dos modelos em CPU. As compilações dos fontes e do ZIP com Tectonic 0.17.0 produziram as mesmas oito páginas renderizadas. Os [comandos de reprodução](README.md) e o [guia do artigo](../artigo/) permitem repetir essas verificações.
