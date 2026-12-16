# CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2

Gabriel Almeida, PPGCOMP, Universidade Federal de Mato Grosso

**Tempo previsto de 13 min 30 s** para a aula de 15/12/2026, incluindo a demonstração. O limite de 15 minutos deixa 1 min 30 s de margem. Os horários indicam o tempo acumulado. O slide 11 reúne as referências para consulta, sem tempo adicional de fala. A aula inclui Panacho Ferreira et al. (2025). O [artigo revisado](../artigo/README.md) discute dependência espacial com Karasiak et al. (2022).

Consulte as [perguntas para ensaio](../docs/perguntas.md) e abra a [demonstração](../docs/demo.md) antes de iniciar. Se o relógio já marcar 12 minutos ao chegar ao slide 9, use a captura do Caso 03, explique o falso positivo em 20 segundos e passe ao fechamento.

## Controle de tempo

| Slide | Início | Fim | Duração |
|---|---:|---:|---:|
| 1. CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2 | 0:00 | 0:30 | 0:30 |
| 2. Área conservada ou desmatada? | 0:30 | 1:30 | 1:00 |
| 3. A última imagem de cada ponto | 1:30 | 3:00 | 1:30 |
| 4. Vizinhos ficam no mesmo grupo | 3:00 | 4:15 | 1:15 |
| 5. Random Forest e três CNNs | 4:15 | 6:00 | 1:45 |
| 6. Treinamento e validação | 6:00 | 8:00 | 2:00 |
| 7. Resultados nos 238 recortes de teste | 8:00 | 9:30 | 1:30 |
| 8. Acertos e erros da CNN D | 9:30 | 11:00 | 1:30 |
| 9. Demonstração da aplicação | 11:00 | 12:15 | 1:15 |
| 10. O que os 209 acertos mostram? | 12:15 | 13:30 | 1:15 |

Passe ao treinamento aos 6 minutos, mostre os resultados aos 8 e comece a demonstração aos 11. Explique as dificuldades quando aparecerem nos slides 3, 4 e 6. Guarde o último minuto para mostrar o limite do teste.

## 1. CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2

**0:00 a 0:30 (0:30)**

*Apresente o produto e a pergunta que orientou a comparação.*

### O que falar

Olá, sou Gabriel Almeida. Meu projeto usa imagens de satélite de Mato Grosso para classificar uma área como conservada ou desmatada. A pergunta foi se uma rede neural pequena conseguiria acertar mais do que um modelo que usa só a distribuição das cores.

### Fontes da fala

- R. M. G. Ventura, C. R. de Musis, T. M. Ventura e A. M. V. Corbelino II (2023). RSDD: um Conjunto de Dados para Modelagem de Desmatamentos. XIV WCAMA, p. 159–162. https://doi.org/10.5753/wcama.2023.230675
- RSDD, versão 1.0, rsdd20210130_dataset.zip. https://github.com/demusis/srdesmatamentos/releases/tag/1.0

## 2. Área conservada ou desmatada?

**0:30 a 1:30 (1:00)**

*Aponte para as duas imagens. A ideia de embaralhar os pixels serve só para explicar a diferença entre os modelos.*

### O que falar

Estas imagens são do mesmo dia. Segundo o RSDD, a área da esquerda está conservada e a da direita está desmatada. Cada recorte tem só quatrocentos pixels.

Imagine que eu embaralhe os pixels. A quantidade de verde continua igual, mas uma faixa de vegetação pode desaparecer. O Random Forest que eu usei recebe um resumo das cores. Para ele, esse resumo continuaria igual. Já uma rede convolucional, ou CNN, consegue observar que cores aparecem lado a lado.

Para comparar os dois métodos, primeiro precisei definir qual imagem usar de cada lugar.

### Fontes da fala

- RSDD, versão 1.0, rsdd20210130_dataset.zip. https://github.com/demusis/srdesmatamentos/releases/tag/1.0
- dados/manifesto.csv e resultados/auditoria.json.
- Primeiro ponto de treino de cada classe por ordem de identificador, exceto o exemplo temporal do slide seguinte. Amostras 12603-04-09-2017 e 00023-04-09-2017.

## 3. A última imagem de cada ponto

**1:30 a 3:00 (1:30)**

*Mostre 26 de julho e 4 de setembro no ponto 14. A classe do ponto resume o começo e o fim da série.*

### O que falar

O RSDD foi apresentado por Ventura e colaboradores. Ele reúne 6.400 imagens do Sentinel-2, com quatro datas para cada um dos 1.600 pontos de Mato Grosso.

A primeira dificuldade foi entender o rótulo. O código zero indica que a área começou e terminou conservada. O código dois indica que ela começou conservada e terminou desmatada. Se eu repetisse a resposta final nas quatro datas, ensinaria à rede que a primeira imagem já mostrava desmate.

Por isso, usei só a última imagem. Olhem o ponto 14. Como o dia vem antes do mês no nome, o arquivo de 26 de julho aparece depois do de 4 de setembro. Para evitar essa troca, o programa compara ano, mês e dia. Ficaram 800 imagens conservadas e 800 desmatadas.

### Fontes da fala

- R. M. G. Ventura, C. R. de Musis, T. M. Ventura e A. M. V. Corbelino II (2023). RSDD: um Conjunto de Dados para Modelagem de Desmatamentos. XIV WCAMA, p. 159–162. https://doi.org/10.5753/wcama.2023.230675
- Código dos autores do RSDD, função updatePointImgClass. https://github.com/demusis/srdesmatamentos/blob/1.0/filters.py#L596-L683
- RSDD, versão 1.0, rsdd20210130_dataset.zip. https://github.com/demusis/srdesmatamentos/releases/tag/1.0
- dados/manifesto.csv e resultados/auditoria.json.
- docs/auditoria_revisao.json, comparação com a ordenação alfabética dos nomes dos PNGs.
- Série de treino do ponto 14 em imgs.csv e Snaps. A classe do ponto resume os extremos da série.

## 4. Vizinhos ficam no mesmo grupo

**3:00 a 4:15 (1:15)**

*Use a tabela para explicar as três etapas. O agrupamento mantém os vizinhos juntos.*

### O que falar

Outra dificuldade foi separar os dados. Dois pontos vizinhos podem mostrar trechos quase iguais da mesma paisagem. Se um entra no treino e o outro no teste, a avaliação pode ficar fácil demais.

Usei um algoritmo chamado DBSCAN para manter juntos os pontos a até um quilômetro, inclusive quando um vizinho liga outros dois.

Os modelos aprenderam com 1.119 imagens. Com outras 243, comparei as versões das redes e escolhi os pesos. As 238 restantes serviram para medir o resultado final. No fim da apresentação, vou mostrar um limite dessa separação.

### Fontes da fala

- dados/manifesto.csv e resultados/auditoria.json.
- docs/auditoria_revisao.json e imgs.csv. O vínculo com cada cena usa o identificador do ponto e a data final.
- preparacao.py, funções separar e conferir. Distância mínima entre pontos de partições diferentes, arredondada para o metro mais próximo.

## 5. Random Forest e três CNNs

**4:15 a 6:00 (1:45)**

*Compare B com C para a taxa de aprendizado e B com D para o bloco extra.*

### O que falar

Na primeira linha, o modelo A é o Random Forest. Para cada canal, vermelho, verde e azul, contei a frequência de 16 faixas de intensidade e calculei a média e o desvio padrão. Isso dá 54 valores por imagem. Com esses dados e os rótulos, o modelo ajustou 200 árvores de decisão e combinou as respostas delas.

Nas CNNs, dividi os valores dos pixels por 255 para que ficassem entre zero e um. Cada bloco examina regiões de três por três pixels. A ReLU zera os valores negativos e o max pooling guarda o maior valor de cada janela de dois por dois.

B e C têm dois blocos. Mudei a taxa de aprendizado, que controla o tamanho dos ajustes. Em D, mantive a taxa de B e acrescentei um bloco. Isso também aumentou o número de parâmetros.

### Fontes da fala

- config.json, redes.py e treino.py. As quatro configurações usam os mesmos recortes.
- L. Breiman (2001). Random Forests. Machine Learning, 45, p. 5–32. https://doi.org/10.1023/A:1010933404324
- PyTorch. https://docs.pytorch.org/docs/stable/nn.html
- scikit-learn. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html

## 6. Treinamento e validação

**6:00 a 8:00 (2:00)**

*Siga a curva azul até a penúltima época. Treinar muda os pesos. Validar ajuda a escolher quais guardar.*

### O que falar

Treinei as três redes do zero no PyTorch. No começo, os pesos recebem valores aleatórios. Durante o treino, a rede ajusta esses números para reconhecer padrões nas imagens.

Por exemplo, se a imagem está marcada como desmatada e a rede dá um escore alto para conservada, o erro é grande. A entropia cruzada mede esse erro. O programa calcula como o erro mudaria se cada peso variasse um pouco. Com essa informação, o otimizador Adam ajusta os pesos para tentar reduzir o erro.

Isso acontece em lotes de até 64 imagens. Quando a rede passa pelas 1.119 imagens de treino, termina uma época. As três redes completaram 30 épocas.

Depois de cada época, conferi o desempenho nas 243 imagens de validação, sem alterar os pesos. Para escolher os pesos, usei o F1 macro. Ele combina precisão e recall para cada classe e depois calcula a média entre as duas.

Aqui está uma dificuldade. Olhem o fim da curva azul. O melhor resultado foi 0,8971 na época 29. Na última, caiu para 0,8543. Como o programa salvava os pesos sempre que a validação melhorava, consegui usar a versão da época 29 no aplicativo.

### Fontes da fala

- resultados/metricas.csv e resultados/selecao.json.
- resultados/historico_B.csv, historico_C.csv e historico_D.csv. F1 macro de validação por época, nas mesmas 243 imagens.
- config.json, treino.py e avaliacao.py. O maior F1 macro de validação define os pesos. Dropout de 20% apenas no treino. A parada antecipada tinha paciência de cinco épocas. Em empate, vale a menor perda de validação e depois a primeira época.

## 7. Resultados nos 238 recortes de teste

**8:00 a 9:30 (1:30)**

*Leia os acertos da esquerda para a direita. Para explicar precisão e recall, mantenha os 105 acertos e troque o total.*

### O que falar

Entre as redes de dois blocos, B, com taxa de 0,001, superou C, com 0,0003, na validação. Por isso, B avançou junto com a floresta e a rede D. Os três modelos receberam as mesmas 238 imagens de teste.

O Random Forest acertou 187, a rede B acertou 198 e a D acertou 209. Isso dá 87,82% de acurácia para a rede de três blocos, com 22 acertos a mais que a floresta.

Para entender a precisão, das 120 vezes que a rede D indicou desmate, 105 estavam corretas. Para o recall, a pergunta muda. Dos 119 desmates que o RSDD registra no teste, quantos a rede encontrou? Foram 105.

### Fontes da fala

- resultados/metricas.csv e resultados/selecao.json.
- resultados/teste.csv, previsões individuais após a seleção pela validação.
- Diferença de acurácia em pontos percentuais calculada a partir dos acertos, antes do arredondamento. Precisão de Desmatada = VP/(VP + FP). Recall de Desmatada = VP/(VP + FN).

## 8. Acertos e erros da CNN D

**9:30 a 11:00 (1:30)**

*Leia a matriz por linha. A linha mostra a referência e a coluna indica a previsão.*

### O que falar

A matriz mostra os dois tipos de erro. As linhas indicam a classe do RSDD e as colunas, a resposta da rede.

Na primeira linha, 15 áreas conservadas receberam um alerta de desmate. São os falsos positivos. Na segunda, 14 áreas desmatadas passaram despercebidas. São os falsos negativos.

Vejam os dois exemplos de baixo. No ponto 13958, há uma diagonal entre uma região escura e outra clara. No ponto 2951, aparece uma faixa verde. É possível que o entorno confunda a rede, mas só olhando essas imagens não dá para saber a causa do erro.

Vou abrir o primeiro desses erros no aplicativo.

### Fontes da fala

- resultados/teste.csv, previsões individuais após a seleção pela validação.
- dados/manifesto.csv e resultados/auditoria.json.
- RSDD, versão 1.0, rsdd20210130_dataset.zip. https://github.com/demusis/srdesmatamentos/releases/tag/1.0
- docs/auditoria_revisao.json, faixas dos identificadores por classe.
- Exemplos nos quatro grupos de previsão, da esquerda para a direita, de cima para baixo. 12639-04-09-2017, 00040-04-09-2017, 13958-11-09-2017, 02951-24-09-2017.

## 9. Demonstração da aplicação

**11:00 a 12:15 (1:15)**

*Abra antes o Caso 01 com a referência oculta. Revele a classe, passe ao Caso 03 e volte aos slides. Se faltar tempo, use a captura.*

### O que falar

Este é o aplicativo. A imagem pequena é o que a rede recebe. A maior é só uma ampliação para a gente enxergar os pixels.

No caso um, a rede escolheu Conservada. Vou revelar a resposta do RSDD. As duas coincidem.

Agora, o caso três. A rede indicou Desmatada com escore de 0,8057, mas a referência é Conservada. É o falso positivo que vimos no slide anterior. Esse número não é uma garantia de acerto.

No envio de arquivos, o leitor convertia imagens de dezesseis bits sem avisar. Agora o aplicativo confere o cabeçalho e só aceita oito bits por canal, como no treino.

### Fontes da fala

- Aplicação local em app.py e inferencia.py. Captura real em figuras/app_caso_03.png. Roteiro em docs/demo.md. Validação dos PNGs em docs/revisao_critica.md.
- resultados/teste.csv, previsões individuais após a seleção pela validação.

## 10. O que os 209 acertos mostram?

**12:15 a 13:30 (1:15)**

*Mostre os dois pontos. Uma cena é a imagem maior da qual saíram os recortes. A mesma cena pode conter locais distantes.*

### O que falar

A CNN de três blocos acertou 209 dos 238 recortes. Até onde dá para levar esse resultado?

Estes dois pontos ajudam a entender o limite. Um entrou no treino e o outro no teste. A distância entre eles é de cerca de um quilômetro e cinquenta metros, acima do limite de um quilômetro. Eles ficaram em grupos diferentes. Só que os dois recortes vieram da mesma imagem maior do satélite. É isso que chamamos de cena.

Quando conferi a origem das imagens, vi que 229 dos 238 recortes de teste vieram de cenas que também aparecem no treino. A rede D foi a que mais acertou nesta amostra. O próximo passo seria testar em cenas inteiramente novas, de outros períodos. Obrigado.

### Fontes da fala

- resultados/metricas.csv e resultados/selecao.json.
- docs/auditoria_revisao.json e imgs.csv. O vínculo com cada cena usa o identificador do ponto e a data final.
- dados/manifesto.csv e resultados/auditoria.json.
- RSDD, versão 1.0, rsdd20210130_dataset.zip. https://github.com/demusis/srdesmatamentos/releases/tag/1.0
- Exemplo escolhido após a avaliação. Par treino/teste de menor distância entre os que compartilham a cena. 03654-24-09-2017 e 03649-24-09-2017, Earth Explorer 2190061, distância haversine de 1,050426 km. A seleção do par não usa os rótulos ou os escores.
- As dificuldades de preparação, validação e upload estão descritas em docs/revisao_critica.md.
- R. M. G. Ventura, C. R. de Musis, T. M. Ventura e A. M. V. Corbelino II (2023). RSDD: um Conjunto de Dados para Modelagem de Desmatamentos. XIV WCAMA, p. 159–162. https://doi.org/10.5753/wcama.2023.230675
- B. Panacho Ferreira, P. H. Campos Moreira, L. H. F. P. Silva e J. F. Mari (2025). Evaluating Deep Learning Models for Effective Weed Classification in Agricultural Images. RITA, 32(1), p. 265–272. https://doi.org/10.22456/2175-2745.143490
- Programa do XIX WVC, sessão TS2 em 07/11/2024. https://www.wvc2024.ufv.br/program.html
- L. Breiman (2001). Random Forests. Machine Learning, 45, p. 5–32. https://doi.org/10.1023/A:1010933404324

## 11. Referências

Exiba a lista ao concluir a fala. Não é necessário ler as entradas em voz alta.

- Breiman, L. (2001). Random Forests. *Machine Learning, 45*(1), 5–32. [https://doi.org/10.1023/A:1010933404324](https://doi.org/10.1023/A:1010933404324)
- Panacho Ferreira, B., Henrique Campos Moreira, P., Silva, L. H. F. P., & Mari, J. F. (2025). Evaluating Deep Learning Models for Effective Weed Classification in Agricultural Images. *Revista de Informática Teórica e Aplicada, 32*(1), 265–272. [https://doi.org/10.22456/2175-2745.143490](https://doi.org/10.22456/2175-2745.143490)
- roguarienti. (2020). *filters.py, função updatePointImgClass* [Código-fonte]. GitHub. [https://github.com/demusis/srdesmatamentos/blob/1.0/filters.py](https://github.com/demusis/srdesmatamentos/blob/1.0/filters.py)
- roguarienti. (2021). *RSDD* (versão 1.0) [Conjunto de dados]. GitHub. [https://github.com/demusis/srdesmatamentos/releases/tag/1.0](https://github.com/demusis/srdesmatamentos/releases/tag/1.0)
- Ventura, R. M. G., de Musis, C. R., Ventura, T. M., & Corbelino II, A. M. V. (2023). RSDD: um Conjunto de Dados para Modelagem de Desmatamentos. In *Anais do XIV Workshop de Computação Aplicada à Gestão do Meio Ambiente e Recursos Naturais* (pp. 159–162). Sociedade Brasileira de Computação. [https://doi.org/10.5753/wcama.2023.230675](https://doi.org/10.5753/wcama.2023.230675)
