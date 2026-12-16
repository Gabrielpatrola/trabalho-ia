# Revisão crítica do experimento RSDD

**CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2**<br>
Gabriel Almeida · UFMT · Tópicos Avançados em Inteligência Artificial<br>
Revisão de 15 de dezembro de 2026

> **Registro histórico.** A numeração das seções e figuras e os comandos abaixo pertencem a uma edição anterior. Para a versão de oito páginas com seis figuras, consulte a [revisão do artigo](revisao_artigo.md) e o [guia de reprodução](../README.md).

## Parecer e versão examinada

A CNN D obteve o maior F1 macro de validação e acertou 209 dos 238 recortes do teste. A limitação central é a unidade de separação. Os grupos separam pontos próximos, mas 229 recortes de teste têm um identificador de cena que ocorre no treino. A evidência permite comparar classificadores na partição estudada. Não permite estimar o desempenho em regiões ou cenas independentes.

A base da revisão é o commit local `a1e8cdbba1bc159b353ee5227db3a8ba09f0ac78`, com 75 arquivos e sem alterações locais ao iniciar. O relatório técnico de quatro páginas e o PPTX original, ambos preservados nesse commit, descrevem a mesma execução registrada em [seleção](../resultados/selecao.json) e [avaliação](../resultados/avaliacao.json). Não havia artigo LaTeX no repositório. O artigo desta revisão é novo. O título inclui a unidade visual e as classes para delimitar o significado de “desmatamento em imagens de satélite”.

As [configurações](../config.json), os [pesos](../modelos/), o [manifesto](../dados/manifesto.csv) e os arquivos de [resultados](../resultados/) permaneceram inalterados. Não houve novo ajuste, escolha de hiperparâmetro, alteração de limiar, substituição de resultados ou nova divisão. A revisão consultou o teste já conhecido para conferir a execução. O conjunto não voltou a ser um teste inédito.

## Achados e correções

A gravidade indica o risco de interpretar ou reproduzir o trabalho incorretamente. Uma limitação da amostra não implica que o treinamento tenha falhado.

| Gravidade | Problema ou risco concreto | Evidência examinada | Mudança realizada | Consequência |
|---|---|---|---|---|
| Alta para a interpretação | Separar por 1 km não retém cenas inteiras. Havia ressalva geral, sem quantificação. | Junção por ponto e data com ImageId (Earth Explorer). Dos 90 IDs de cena do teste, 83 também estão no treino. | Incluí a contagem na [auditoria](auditoria_revisao.json), no artigo, no relatório, no slide 4 e nas respostas. | A avaliação é de recortes de pontos distintos dentro desta amostra. Não há teste de transferência para cenas inéditas. |
| Alta se usados como atributo | Os IDs por si só distinguem as duas classes neste pacote. | Faixas de 14 a 12.588 em Desmatada e 12.603 a 25.177 em Conservada. Em [treino.py](../treino.py), lote lê os pixels. [redes.py](../redes.py) recebe somente arrays de RGB. | Documentei o risco e conferi entradas e uploads sob nomes trocados. Mantive os modelos. | Não encontrei uso de ID como atributo. Os IDs são visíveis ao apresentador e não servem para uma prova cega com pessoas. |
| Média | A conferência anterior de coordenadas usava o manifesto ou o CSV sem comparar diretamente cada par. A checagem do ZIP não provava que os arquivos já extraídos estavam iguais. | O preparo anterior conferia o hash do ZIP e lia em seguida os arquivos do disco. | [aquisicao.py](../aquisicao.py) compara as 6.403 entradas úteis byte a byte. [auditoria.py](../auditoria.py) compara as coordenadas e classes com a tabela de pontos e recalcula os componentes. | Nenhuma divergência nos brutos examinados. O manifesto foi reproduzido byte a byte. |
| Média | A retomada podia regravar a seleção, a auditoria e as métricas ou iniciar novo treino diante de falha de integridade. | No commit original, pipeline chamava os geradores em cada passagem e treino reutilizava apenas arquivos com assinatura válida. | [pipeline.py](../pipeline.py) verifica a entrega concluída, recompõe o manifesto em diretório temporário e interrompe a conferência diante de falhas. Novo treino dispõe de pasta isolada. | A verificação preserva as evidências. Os geradores individuais continuam destinados à criação de uma execução. |
| Média | O JSON podia declarar aumento, perda, otimizador ou semântica de classe divergentes do código fixo. | Adam e CrossEntropyLoss são explícitos. Não há ramo para aumento. | [comum.py](../comum.py) rejeita valores incompatíveis dos campos fixos. Um teste verifica a rejeição de aumento ativado. | A configuração arquivada coincide com a implementação. Nenhum efeito de aumento ou transferência foi medido. |
| Média | Uma cópia de pesos alterada com a mesma data de modificação podia manter a rede anterior em cache. | Caso reproduzido numa cópia descartável com data de modificação restaurada. | [app.py](../app.py) verifica o conteúdo dos pesos antes do cache, o hash do manifesto e os pixels dos exemplos. | O aplicativo avisa sobre a divergência em vez de continuar exibindo o recurso antigo. A cópia original permaneceu íntegra. |
| Baixa | Um PNG RGB de 16 bits era reduzido a 8 bits pelo leitor. O texto também sugeria que a data de um envio era conhecida. | Cabeçalhos dos 6.400 PNGs de origem têm 8 bits. Uma recodificação de teste do ponto 40 era aceita antes. | O formulário verifica profundidade, formato, dimensões e transparência. A última data vale para as amostras do RSDD. | O envio não garante origem, data, equivalência de sensor ou validade operacional. |
| Média | As diferenças poderiam ser atribuídas apenas à textura ou ao número de blocos. | A troca de A por uma CNN muda atributos e classificador. B e D têm 5.154 e 23.714 parâmetros. | Qualifiquei as comparações no artigo, nas notas, no relatório e nas respostas. | B/C compara taxas no orçamento observado. B/D envolve também capacidade. A/CNN compara métodos completos. |
| Média | Uma duração global e a extrapolação do piloto poderiam ser lidas como medidas de velocidade comparáveis. | Os blocos cronometrados variam por modelo. O piloto incluiu a inicialização. | Retirei tempos da argumentação do artigo e da apresentação. Mantive as medições originais e explicitei os limites no relatório. | Não há conclusão sobre desempenho computacional relativo. |
| Média | A checagem anterior dos slides constatava a presença do gráfico e números, sem comparar a série editável e a planilha. | Fontes do slide 6, XML do gráfico, XLSX e três CSVs. | O [verificador](../apresentacao/conferir.py) compara cada época e F1, a origem das séries e os marcadores de seleção. | Os 90 valores nativos e as 90 células concordam com os históricos dentro de 10⁻¹². |
| Baixa | A programação do WVC e a publicação da revista podem ser confundidas. | Programa do XIX WVC, página da RITA, PDFs e registros bibliográficos. | [Notas de leitura](referencias.md) e referências do artigo distinguem WCAMA 2023, programa de 2024 e RITA 2025. | A comparação agrícola é uma referência metodológica. Nenhum número agrícola é usado para avaliar o RSDD. |

## Auditoria dos dados

A versão 1.0 do ZIP tem 13.252.788 bytes. As 6.400 imagens são RGB de 20 × 20 pixels. Não houve PNG ausente, ilegível ou repetido pelo conteúdo decodificado. Uma imagem é constante, inteiramente preta, no ponto 12702 em 15/08/2017. A data de 04/09/2017 desse ponto é posterior e tem conteúdo. A regra temporal manteve todos os pontos. Não foi aplicado filtro de desempenho, correção de borda ou exclusão adicional.

O arquivo points.csv distribuído possui PointId, Longitude, Latitude e Class. Não contém a coluna de hectares descrita na seção 3 do artigo de origem. Nem imgs.csv nem bands.csv trazem uma classe para cada data. No código dos autores, 2 na imagem intermediária de processamento designa intervalo de NDVI. O 2 do ponto é a passagem de conservada para desmatada. A classe 0 conserva o estado nos extremos, o que não afirma conservação contínua entre as datas. A [fonte da regra](https://github.com/demusis/srdesmatamentos/blob/1.0/filters.py#L596-L683) e a [descrição da base](https://doi.org/10.5753/wcama.2023.230675) sustentam a leitura, sem atribuir à SEMA laudos sobre cada PNG. A área central desenhada na figura dos autores não foi usada para estimar a superfície do recorte.

A seleção cronológica usa ano, mês e dia. Conferi a associação entre os IDs, as datas máximas, as coordenadas e os pixels. Há 20 datas finais entre 02/08 e 30/09/2017. Tomar o maior sufixo DD-MM-AAAA como texto escolheria outra imagem em 1.228 dos 1.600 pontos. O teste automatizado ordena os campos numéricos separadamente e compara o caminho de cada PNG. A seleção efetiva não apresenta esse erro.

Os grupos usam latitude e longitude em radianos e distância haversine com raio terrestre de 6.371,0088 km. O raio angular do DBSCAN é 1/6.371,0088, com mínimo de um ponto. Conferimos o agrupamento também pelos componentes conexos da matriz de adjacência até 1 km. A maior distância interna de 2,934 km é compatível com conexões indiretas. Não há ponto, grupo ou hash de imagem idêntico atravessando partições. As menores distâncias em km foram 1,017 entre treino e validação, 1,036 entre treino e teste e 1,064 entre validação e teste. Nenhum desses fatos implica independência em escalas maiores.

Os 10.000 sorteios de grupos usam PCG64 e semente 42. O primeiro menor custo quadrático por classe combina 560/559 no treino, 121/122 na validação e 119/119 no teste, na ordem Conservada/Desmatada. A escolha usa as contagens, sem previsão de modelos. A comparação de cenas foi feita durante a revisão, após o teste original, e não alterou essa divisão. Os IDs de cena são os da coluna do Earth Explorer da release, não uma nova delimitação geográfica. Cada ID consultado está associado a uma única data no CSV. O cruzamento encontrou 203 IDs distintos nas imagens finais, 190 no treino e 90 no teste.

## Código e execução registrada

- **Representações.** A tem 200 árvores e mínimo de duas amostras por folha. Cada canal gera 16 frequências de intervalos fixos, média e desvio populacional, resultando em 54 atributos. A função predict_proba faz a média das proporções nas folhas. As CNNs recebem RGB uint8 em lotes, transpostos de NHWC para NCHW e divididos por 255. O gerador de PNGs do RSDD já fazia normalização por canal. Não houve estimativa de média global, ajuste no teste, uso de NDVI como entrada ou aumento de dados.
- **Ajuste.** Cada rede foi construída com a inicialização padrão do PyTorch, sem pesos externos. Os blocos usam convolução 3 × 3 com padding 1, ReLU e max pooling 2 × 2. Os lados ficam em 10, 5 e, para D, 2. Após média adaptativa e dropout 0,2, há dois logits. B e C usam canais 16/32 e taxas 0,001/0,0003. D usa 16/32/64 e taxa 0,001. A semente é 42. O laço de otimização ativa train, limpa gradientes, calcula entropia cruzada nos logits, chama backward e executa um passo Adam. Há 17 lotes completos de 64 e um último de 31 por época. O código avalia uma cópia em CPU em modo eval e inference_mode. Dropout fica desligado. Não houve Keras, transferência de aprendizado ou detecção de objetos nesta execução.
- **Seleção.** O critério ordena primeiro F1 macro de validação e depois menor perda. O operador estrito mantém a primeira época se ambos empatarem. Uma melhora nesse par reinicia a paciência de cinco épocas. As três séries têm 30 linhas e os pesos selecionados são B/25, C/27 e D/29. A escolha entre configurações usa a primeira letra em empate. B superou C e D superou as outras CNNs na validação. O teste registrado contém somente A, B e D. A revisão não fez uma busca adicional.
- **Tempo.** Em treino.py, linhas 68–80 e 119–128, o cronômetro começa depois da leitura dos lotes. A medição de A inclui a extração dos atributos de treino e o ajuste, encerrando antes de calcular a validação e serializar. A das redes inclui conversões, inicialização, treino, validação em CPU e gravações durante o laço. Cada duração por época é registrada antes da eventual gravação. O dispositivo MPS admite trabalho assíncrono. A leitura de loss.item() e a cópia dos parâmetros para a avaliação em CPU exigem resultados no host, porém não há barreiras explícitas de sincronização nas duas bordas do cronômetro. Não há medição isolada do tempo de GPU. O valor de 456,24 s de piloto.json multiplica uma época com inicialização por 90. É uma estimativa anterior, não o tempo observado de ajuste. Os quatro tempos registrados foram 0,236 s, 2,367 s, 2,037 s e 2,066 s.
- **Integridade.** Os registros A–D ligam o manifesto, config.json, redes.py e treino.py aos arquivos de pesos e saídas. Os arquivos .pt contêm também configuração, estado, época, F1 e perda de validação. A seleção lista os hashes dos modelos e do manifesto. avaliacao.json vincula o teste à seleção, à avaliação e à inferência. A revisão conferiu os vínculos e as tabelas em CSV e JSON. Os hashes identificam conteúdo compatível, não provam autoria, sequência histórica completa, acesso exclusivo aos dados ou repetibilidade bit a bit em outro hardware. Os arquivos de preparação e da interface não entram todos na assinatura original.
- **Demonstração.** O CSV de previsões ordena exemplos por tipo de decisão. O aplicativo roda a CNN sobre os pixels em cada seleção. A referência é revelada à parte. O menor ID por categoria aparece no início, depois os demais casos. Esses exemplos foram escolhidos após o teste. A galeria ampliada inclui três por categoria. O nome do arquivo não definiu a saída sob troca controlada de nome e conteúdo.

## Métricas recalculadas

A decisão é argmax na ordem Conservada, Desmatada. Nas matrizes abaixo, as linhas indicam a classe real e as colunas a classe prevista. Desmatada é positiva. Precisão usa VP/(VP+FP), recall usa VP/(VP+FN) e F1 macro é a média aritmética dos dois F1 por classe.

| Partição | Modelo | Matriz em linhas reais | Acurácia | F1 macro |
|---|---|---|---:|---:|
| Validação | A | [[109, 12], [26, 96]] | 84,36% | 0,8432 |
| Validação | B | [[113, 8], [22, 100]] | 87,65% | 0,8762 |
| Validação | C | [[109, 12], [26, 96]] | 84,36% | 0,8432 |
| Validação | D | [[109, 12], [13, 109]] | 89,71% | 0,8971 |
| Teste | A | [[94, 25], [26, 93]] | 78,57% | 0,7857 |
| Teste | B | [[99, 20], [20, 99]] | 83,19% | 0,8319 |
| Teste | D | [[104, 15], [14, 105]] | 87,82% | 0,8781 |

Em validação, A e C têm matrizes iguais e discordam em 26 classificações. No teste, D tem precisão de 105/120 (87,50%) e recall de 105/119 (88,24%) para Desmatada. A distância de acurácia entre D e A é 22/238, ou 9,24 pontos percentuais antes de arredondar cada percentual. O teste contém 238 pontos distintos. Os quatro modelos sobre 243 exemplos de validação e os três sobre 238 de teste totalizam 972 + 714 = 1.686 decisões, com repetição de exemplos entre modelos.

## Rastreabilidade das afirmações

| Afirmação | Local no artigo/slide | Evidência verificável | Situação | Ação realizada |
|---|---|---|---|---|
| A unidade é o recorte RGB final de cada ponto, sem previsão temporal | Resumos, §§ 1 e 3.1, slides 1–3 | [Manifesto](../dados/manifesto.csv) e [preparação](../preparacao.py) | Comprovada | Restrição explícita no título e na pergunta |
| Há 6.400 PNGs, 1.600 imagens finais (uma por ponto) e 800 exemplos de cada classe | § 3.1, Tabela 1, slide 3 | [Auditoria da release](../resultados/auditoria.json) e [revisão](auditoria_revisao.json) | Comprovada | Diferenciei uma imagem final por ponto das quatro disponíveis |
| Os códigos 0 e 2 do ponto fornecem os rótulos finais 0 e 1 | § 3.1, slide 3 e notas | [Regra dos autores](https://github.com/demusis/srdesmatamentos/blob/1.0/filters.py#L596-L683) e points.csv | Comprovada | Separei código da imagem e do ponto |
| A SEMA vistoriou cada PNG e o recorte inteiro mede a área central | Excluída, § 2, notas do slide 3 | [Ventura et al., §§ 2–3 e Figura 1](https://doi.org/10.5753/wcama.2023.230675) | Não sustentada | Atribuí a validação aos registros e distingui o entorno |
| A ordem alfabética escolheria 1.228 datas erradas | § 3.1, exemplo do slide 3 | [Auditoria](auditoria_revisao.json), campo escolhas_incorretas_por_ordem_alfabetica | Comprovada | Quantifiquei o risco sem trocar as datas |
| A divisão impede pares entre partições a até 1 km | § 3.2, Tabela 1 e slide 4 | [Grupos e mínimos](../resultados/auditoria.json), [reconstrução](../auditoria.py) | Comprovada | Explicitei ligações indiretas |
| A divisão garante independência geográfica ou de cena | Excluída, § 5, slides 4 e 10 | [Cenas compartilhadas](auditoria_revisao.json) | Não sustentada | Mostrei a sobreposição de 229 recortes |
| IDs, coordenadas, nomes e datas não alimentam os modelos | §§ 3.2–3.3, slides 5 e 8, notas | [Entradas](../redes.py), [carga](../treino.py), [teste de upload](../tests/test_app.py) | Comprovada | Registrei as faixas de IDs e o papel da interface |
| O experimento usa CNNs do zero, sem aumento, e uma floresta de 200 árvores | § 3.3, slide 5 | [Configuração](../config.json), [treino](../treino.py), [pesos](../modelos/) | Comprovada | Diferenciei a execução das técnicas vistas em aula |
| D liderou na validação na época 29 | § 4.1, Tabela 2, Figura 4, slide 6 | [Histórico D](../resultados/historico_D.csv), [seleção](../resultados/selecao.json), [gráfico](../apresentacao/conferir.py) | Comprovada | Comparei histórico, pesos, gráfico e planilha |
| D acertou 209 de 238, com 15 FP e 14 FN | § 4.2, Tabela 3, slides 7–8 | [Previsões](../resultados/teste.csv) e [métricas](../resultados/metricas_teste.csv) | Comprovada | Recalculei por contagens e repeti a inferência |
| B superou C com o limite de 30 épocas, e D superou B nesta execução | §§ 4 e 6, slides 6–7 | [Resultados](../resultados/metricas.csv) e [configurações](../config.json) | Interpretação limitada | Restrição à divisão, semente e orçamento observados |
| O ganho decorre exclusivamente da profundidade ou da textura | Excluída, §§ 4.1–4.2, notas dos slides 2 e 7 | B e D variam também em capacidade. A e as redes usam representações e famílias distintas | Não sustentada | Removi a inferência causal |
| A diagonal e a faixa verde explicam o mecanismo de erro | § 4.3, Figura 6, slide 8 | [Exemplos](../resultados/galeria.csv), [galeria](../figuras/galeria.png) | Interpretação limitada | Descrevi o que se vê e mantive a influência do entorno como hipótese |
| Escore 0,8057 garante chance de acerto de 80,57% | Excluída, § 4.4 e slide 9 | [Ponto 13958](../figuras/app_caso_03.png), [inferência](../inferencia.py) | Não sustentada | Explicitei a ausência de calibração |
| O saldo de 22 acertos de D sobre A reúne 30 casos favoráveis e oito no sentido inverso | § 4.2 | [Previsões pareadas](../resultados/teste.csv) e [gerador](../artigo/gerar.py) | Comprovada | Calculei os acertos por ID. Em 179 casos, ambos acertaram. Em 21, ambos erraram. |
| O navegador reproduz as 238 classes de teste da CNN D | § 4.4, Figura 7 | [Site](https://gabrielpatrola.github.io/trabalho-ia/), [teste](../pages/testar.py) e [captura](../artigo/captura.py) | Comprovada | Diferenciei concordância entre implementações e acurácia em relação aos rótulos. |
| Prever o risco de desmatamento em locais ainda conservados e comparar séries RGB com séries que incluam infravermelho próximo e de ondas curtas | § 5 do artigo | [Bandas do Sentinel-2](https://sentiwiki.copernicus.eu/web/s2-mission) e campos de bands.csv. O experimento atual usa apenas RGB da última data. | Proposta futura | Separei as observações disponíveis na previsão dos registros posteriores usados para avaliá-la. O slide 10 discute a avaliação em cenas inéditas. |

## Procedimentos de verificação e limites

**Inspecionado.** Código da aquisição à interface, arquivos de configuração, 58 versões de dependências no ambiente Python, CSVs, históricos, checkpoints, referências primárias, fontes de geração, notas, planilha e apresentações. Os [registros de leitura](referencias.md) distinguem o artigo do RSDD e o trabalho de classificação agrícola. Os estilos LaTeX coincidem byte a byte com o [pacote da SBC](https://www.sbc.org.br/wp-content/uploads/2024/07/modelosparapublicaodeartigos.zip).

**Recalculado.** Cronologia por ordenação numérica, componentes conexos, mínimos geográficos, contagens por cena e classe, orientação das matrizes, acurácia, precisão, recall, suporte, F1 de cada classe e macro. Os números impressos foram comparados com os arquivos tabulares.

**Executado.** A suíte original passou com cinco testes. A revisada passou com seis, incluindo os casos de interface dentro do mesmo teste de integração. O programa de conferência da entrega anterior, localizado ao lado do repositório, também foi executado sobre o ZIP e os tensores dos pesos. As 1.686 classes coincidiram. A avaliação em lote em CPU reproduziu os escores das CNNs. Na floresta, diferenças da ordem de 10⁻¹⁶ ficaram abaixo da tolerância. O teste da rede principal também verifica os 238 recortes individualmente. No navegador, o ponto 12639 conservou o escore 0,8794 para Conservada com dois nomes distintos. Com o mesmo nome e os pixels do ponto 40, o resultado foi Desmatada, 0,9086. A inferência de upload também funcionou sem os CSVs de exemplos.

Na raiz do projeto, foram executados os comandos abaixo. O verificador independente ficava fora do projeto. Sua [versão adaptada](../scripts/conferir_entrega.py) pode ser executada com `python scripts/conferir_entrega.py` após a aquisição.

```bash
.venv/bin/python pipeline.py --rapido
.venv/bin/python preparacao.py --conferir
.venv/bin/python auditoria.py --conferir
.venv/bin/python -m pytest -q
.venv/bin/python pipeline.py
.venv/bin/python inferencia.py dados/brutos/Snaps/00040-04-09-2017.png
.venv/bin/python artigo/gerar.py
bash artigo/compilar.sh --only-cached
.venv/bin/python documentos.py
bash apresentacao/gerar.sh
python3 apresentacao/conferir.py --grafico
```

A compilação final com Tectonic 0.17.0 usou os pacotes obtidos durante a preparação local. O log final não contém referências indefinidas, estouro de caixas ou substituição de fonte. Foram inspecionadas as oito páginas do artigo ilustrado, as onze da apresentação, a proposta e o relatório complementar. A apresentação foi exportada no LibreOffice e renderizada com Poppler. O PPTX da aula de 15/12 contém dez slides com notas, um slide final de referências, cinco tabelas e gráfico editável. Com o limite de 15 minutos comunicado pelo professor, o roteiro prevê 13 min 30 s, incluindo um minuto para interação e 15 s para retornar aos slides. A revisão do tempo manteve os dados e os resultados. As dificuldades aparecem nas etapas correspondentes. O encerramento mostra os pontos 3654 (treino) e 3649 (teste), da cena 2190061 de 24/09/2017. O gerador escolhe o par mais próximo entre os pontos de treino e de teste com o mesmo ID de cena, sem usar as classes ou as previsões. A distância de 1,050426 km é a desse par, não o mínimo global entre partições.

**Não executado ou não verificado.** Não houve novo treinamento, replicação em outras sementes, validação externa, teste de significância, estimativa de intervalo de confiança, estudo de explicabilidade ou calibração. Não foram reconstruídas as cenas Sentinel-2 originais nem verificados em campo os estados ambientais. Não foi testado o Microsoft PowerPoint, feito ensaio oral cronometrado ou verificada a instalação limpa em outro computador. A inspeção é técnica e documental, sem revisão por pares ou aprovação do docente.

**Ferramentas e autoria.** O artigo identifica Gabriel Augusto Queiroz de Almeida, Thiago Meirelles Ventura e Josiel Maimone de Figueiredo, conforme a autoria fornecida. Gabriel Almeida apresenta o projeto da disciplina. Houve assistência de IA (Codex) na programação, auditoria, redação, geração e revisão dos materiais. PyTorch, scikit-learn e Streamlit executaram os métodos e a demonstração. As imagens ambientais são do RSDD. Os gráficos procedem dos resultados locais. O artigo usa LaTeX e BibTeX, e o [guia da apresentação](../apresentacao/README.md) discrimina o ambiente de autoria do PPTX. Não houve publicação ou submissão externa.
