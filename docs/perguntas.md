# Perguntas para o ensaio

**CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2**

Consulte o [roteiro de 13 min 30 s](../apresentacao/roteiro.md) e a [demonstração](demo.md). Os números abaixo se referem à execução arquivada.

## Dados e rótulos

### 1. O que a aplicação classifica?

Ela atribui uma classe ao recorte RGB inteiro de 20 × 20 pixels. Para os pontos do RSDD, a classe descreve o estado na última data disponível. A avaliação compara a previsão com a referência do conjunto. Ficam fora do escopo o cálculo de hectares, a delimitação de polígonos, a previsão de desmatamento futuro e a avaliação da legalidade de uma intervenção.

### 2. Por que o RSDD?

O conjunto associa pontos de Mato Grosso a recortes Sentinel-2 e a rótulos ligados ao desmatamento. A [versão 1.0](https://github.com/demusis/srdesmatamentos/releases/tag/1.0) inclui as datas e os PNGs. Isso permite definir a unidade de análise e conferir a seleção sem extrair cenas completas.

### 3. De onde vêm os rótulos?

[Ventura et al. (2023)](https://doi.org/10.5753/wcama.2023.230675) descrevem registros de desmate de 2017 validados por analistas da SEMA-MT e a inclusão de áreas conservadas. Na preparação do RSDD, os autores usaram limiares regionais de NDVI, um índice de vegetação. O artigo não documenta uma vistoria da secretaria para cada PNG. O recorte inclui o entorno do ponto, além da área central de interesse. O NDVI não entra nos classificadores deste projeto.

### 4. Por que a classe 2 do ponto vira Desmatada?

A [função dos autores](https://github.com/demusis/srdesmatamentos/blob/1.0/filters.py#L596-L683) usa dois sistemas de códigos. Durante o processamento de uma imagem, 2 pode significar uma faixa intermediária de NDVI. Em `points.csv`, 2 indica um ponto que começou conservado e terminou desmatado. Assim, sua última imagem recebe o rótulo 1, Desmatada. Para um ponto conservado nos dois extremos, o código original e o rótulo final são 0, Conservada.

### 5. Por que só a última imagem? Como saber qual é?

O RSDD traz quatro datas por ponto. Copiar o rótulo final para todas as datas classificaria como desmatada até a primeira imagem de um ponto que começou conservado. O experimento usa a data máxima de cada ponto, entre 02/08 e 30/09/2017. Das 6.400 imagens originais entram 1.600, com 800 por classe. No ponto 14, 04/09 vem depois de 26/07. Escolher pelo nome do arquivo daria a data errada em [1.228 pontos](auditoria_revisao.json).

## Divisão e vazamento

### 6. Como os grupos e as três partições foram construídos?

O [código de preparação](../preparacao.py) usa DBSCAN com distância haversine, latitude e longitude em radianos, raio de 1 km e mínimo de um ponto. Conexões indiretas mantêm a cadeia inteira no mesmo grupo. Por isso, dois pontos de um mesmo grupo chegaram a ficar a 2,934 km de distância.

Com a semente 42, o programa sorteou 10.000 alocações dos 1.149 grupos. Por classe, as metas eram 560 pontos de treino, 120 de validação e 120 de teste. Venceu a primeira alocação com a menor soma dos desvios quadráticos dessas seis contagens. As previsões não entram no critério. Os totais foram 1.119, 243 e 238.

### 7. A divisão garante independência espacial?

Não. A [auditoria](auditoria_revisao.json) encontrou distância mínima de 1,017 km entre partições. Elas não compartilham pontos, grupos nem recortes com pixels idênticos. Entretanto, 83 dos 90 identificadores de cena do teste também aparecem no treino. Isso corresponde a 229 dos 238 recortes de teste. São pontos diferentes, muitas vezes na mesma cena de satélite. O resultado não mede a transferência para cenas inéditas.

### 8. Por que é importante excluir os identificadores?

No [manifesto](../dados/manifesto.csv), os pontos desmatados têm IDs de 14 a 12588 e os conservados, de 12603 a 25177. Bastaria comparar o ID com um limite para acertar o rótulo neste pacote. Os classificadores recebem apenas os valores RGB ou estatísticas calculadas a partir deles. A localização organiza os grupos. A data e o ID permitem encontrar o PNG. O rótulo orienta o treino supervisionado e a avaliação.

## Modelos e seleção

### 9. Como a CNN se relaciona com as aulas? Por que uma rede pequena?

As aulas usaram Keras. Aqui as [redes em PyTorch](../redes.py) aplicam convolução 3 × 3, ReLU e max pooling 2 × 2. O lado dos mapas passa de 20 para 10 e 5 com dois blocos e termina em 2 com três. A média global resume cada canal. Durante o treino, há dropout de 20% antes da camada de dois logits. O estudo compara essas duas profundidades em entradas pequenas. Não avaliou se uma rede maior seria melhor.

### 10. Houve pré-treino ou aumento de dados?

Não. O [treino](../treino.py) parte da inicialização padrão das camadas do PyTorch. Os pixels RGB entram divididos por 255. O Adam ajusta os pesos com entropia cruzada em lotes de até 64 imagens. A [configuração](../config.json) mantém o aumento de dados desativado. O experimento não estima o efeito de transferência de aprendizado nem de aumento.

### 11. Qual o papel do Random Forest?

É a referência baseada na distribuição das cores. O modelo A usa 200 árvores e 54 atributos, com 16 frequências de histograma, média e desvio padrão para cada canal. Uma permutação dos pixels preservaria essas estatísticas. As CNNs podem usar vizinhanças. Como mudam tanto a representação quanto a família de classificador, o resultado não identifica o efeito exclusivo da textura.

### 12. O que mudou entre B, C e D?

B e C têm dois blocos com 16 e 32 canais. Na [validação](../resultados/metricas_validacao.csv), B alcançou F1 macro de 0,8762 com taxa 0,001 e C, 0,8432 com 0,0003. D manteve a taxa de B e acrescentou um bloco de 64 canais. O F1 macro chegou a 0,8971. Também aumentou a contagem de parâmetros, de 5.154 para 23.714. Não se pode atribuir a diferença só à profundidade.

### 13. Como se escolheu a rede da aplicação?

Para cada CNN, o treino salva os pesos de maior F1 macro de validação. Em empate, usa a menor perda na validação e depois a época mais antiga. As três redes chegaram a 30 épocas. Só B completou cinco épocas sem melhora, justamente na última. A [seleção](../resultados/selecao.json) escolheu B entre os modelos de dois blocos e D entre as três CNNs. O [histórico de D](../resultados/historico_D.csv) mostra 0,8971 na época 29 e 0,8543 na 30. A aplicação carrega os pesos da 29.

### 14. Por que C não aparece na tabela de teste? A e C produziram previsões iguais?

O teste compara A, a rede de dois blocos com maior F1 macro de validação e a rede de três blocos. B superou C na validação. Embora A e C tenham a mesma matriz nessa partição, a comparação entre [A](../resultados/validacao_A.csv) e [C](../resultados/validacao_C.csv) por ponto revela 26 decisões diferentes.

## Resultados e limites

### 15. O que significam precisão, recall, F1 e acurácia?

Na [matriz da CNN D](../resultados/avaliacao.json), as linhas são as referências e as colunas são as previsões, na ordem Conservada e Desmatada. Desmatada é a classe positiva. Das 120 previsões positivas, 105 coincidiram com a referência. A precisão foi 105/120, ou 87,50%. Entre os 119 recortes desmatados segundo o RSDD, D reconheceu 105. O recall foi 105/119, ou 88,24%. O F1 é a média harmônica entre precisão e recall. A média dos dois F1 por classe resultou em F1 macro de 0,8781. A acurácia foi 209/238, ou 87,82%.

### 16. De onde saem as 1.686 previsões? Há 1.686 exemplos de teste?

Há 238 exemplos de teste. Cada um aparece nas previsões de três modelos, totalizando 714 linhas. A validação contém 243 exemplos para quatro modelos, ou 972 linhas. Somar 714 e 972 conta decisões de modelos, com repetições dos mesmos recortes. A [tabela de métricas](../resultados/metricas.csv) separa modelos e partições.

### 17. Que erros aparecem na demonstração?

A CNN D gerou 15 falsos positivos e 14 falsos negativos. A lista começa pelo menor ID de cada combinação de referência e previsão, após a avaliação. Os pontos 12639 e 40 ilustram acertos em Conservada e Desmatada. No falso positivo 13958 há um contraste em diagonal. Uma faixa verde atravessa o falso negativo 2951. As imagens permitem levantar hipóteses sobre o entorno, sem mostrar quais pixels determinaram a resposta.

### 18. A aplicação consulta a previsão salva? Um escore de 0,8057 significa 80,57% de chance de acerto?

Não. O CSV ordena os exemplos para a demonstração. A [aplicação](../app.py) envia os pixels à [CNN carregada](../inferencia.py) em modo de avaliação, sem dropout ativo. O maior escore softmax define a classe. Esses escores não passaram por calibração. No ponto 13958, Desmatada teve escore 0,8057 e o RSDD indica Conservada. Um upload precisa ser PNG RGB de 8 bits por canal e 20 × 20 pixels. A interface não comprova a origem nem a data de uma imagem enviada.

### 19. O que a revisão conseguiu reproduzir?

O recálculo das métricas parte das previsões salvas. Repetir a inferência exige recarregar os pesos e comparar as novas saídas. A revisão conferiu as decisões de validação e teste sem repetir o treinamento. Os hashes verificam a correspondência com os arquivos registrados. Eles não comprovam a sequência temporal dos procedimentos. Os cronômetros da floresta e das CNNs cobrem etapas distintas, por isso não sustentam um ranking de velocidade.

### 20. É possível generalizar para todo Mato Grosso?

O teste descreve uma amostra balanceada de 2017, uma divisão e uma semente. A frequência de desmatamento em outras populações pode mudar a precisão. Não há teste de significância nem intervalo de confiança. Avaliar transferência exigiria, por exemplo, reservar cenas inteiras e testar outros anos. Repetir o treinamento com outras sementes permitiria estudar a variação entre execuções.

### 21. Qual foi a contribuição do projeto e qual a relação com o WVC?

Os autores do RSDD reuniram as imagens e definiram a referência. Este projeto selecionou a última data, separou grupos espaciais, comparou os modelos RGB e implementou a aplicação. O trabalho de Panacho Ferreira e colaboradores consta no [programa do XIX WVC de 2024](https://www.wvc2024.ufv.br/program.html) e saiu na [RITA em 2025](https://doi.org/10.22456/2175-2745.143490). Compara arquiteturas para classificar espécies de plantas daninhas. O ponto comum é a avaliação de classificadores com métricas como precisão, recall e F1. As bases e os resultados são distintos.

### 22. Qual dificuldade de implementação afetou o produto e como você resolveu?

O leitor de imagens aceitava um PNG RGB de 16 bits por canal e o convertia para 8 bits sem avisar. O formato parecia igual ao das imagens do treino, apesar dessa alteração. A aplicação passou a conferir a profundidade no cabeçalho e só aceita os 8 bits por canal presentes nos PNGs originais. Isso corrige a validação de envios, sem alterar os dados ou as métricas do experimento.

Outro exemplo é a escolha dos pesos. Na rede D, o F1 macro de validação caiu de 0,8971 na época 29 para 0,8543 na 30. O treinamento guardava a melhor época de validação, por isso a aplicação recupera a 29. Uma oscilação isolada não basta para diagnosticar sobreajuste.
