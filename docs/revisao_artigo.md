# Revisão científica do artigo RSDD

**15 de dezembro de 2026** · [Artigo revisado](../output/pdf/artigo.pdf) · [Fontes para compilação](../artigo/) · [Guia](../artigo/README.md)

**Parecer.** A comparação sustenta uma vantagem observada das duas CNNs testadas sobre o Random Forest com estatísticas de cor nos mesmos 238 recortes. Não sustenta superioridade geral nem desempenho em novas imagens de origem. Os valores das métricas publicadas conferem. O erro factual encontrado no treinamento diz respeito ao momento em que a rede B atingiu o critério de parada.

**Versão examinada.** Antes da edição, foram lidos o [LaTeX](../artigo/main.tex) completo, seus quatro fragmentos, a [bibliografia](../artigo/referencias.bib) e o PDF de oito páginas. As versões anteriores desses arquivos e das figuras estão preservadas no commit `73ff8822e6ab864c422beb23e7c1f252d66ecff0`. A revisão preservou os três autores e a afiliação à UFMT que já constavam da versão anterior.

## Diagnóstico e correções

A pergunta original sobre acertos era pertinente. A distinção entre códigos de imagem e de ponto, a seleção cronológica, a transitividade dos grupos e as ressalvas sobre a comparação entre modelos já tinham sustentação. A revisão preservou esses pontos. Os locais na segunda coluna referem-se à versão anterior.

| Problema encontrado | Evidência/local | Correção aplicada | Efeito sobre a conclusão |
|---|---|---|---|
| Os dois resumos mencionavam três CNNs sem distinguir quantas chegaram ao teste. O título não identificava o RSDD. | Página 1 e [seleção](../resultados/selecao.json). Há quatro modelos na validação e três no teste, incluindo a floresta. | Título, resumo, abstract e introdução identificam a amostra, a tarefa e o contraste. Os resumos trazem os mesmos acertos e F1 macro de D. | A resposta refere-se a B e D. Não se atribui a C desempenho no teste. |
| A explicação da referência separava parcialmente a verificação ambiental da avaliação dos PNGs. | Seções 2 e 3.1, [artigo da base](https://sol.sbc.org.br/index.php/wcama/article/view/25106/24927), [código dos autores](https://github.com/demusis/srdesmatamentos/blob/1.0/filters.py#L596-L683) e CSVs da versão 1.0. | A seção 2.1 distingue os registros validados, os limiares de NDVI, a classe do ponto e o alvo binário da última data. | O acerto é concordância com o RSDD. A classe de um ponto não descreve cada pixel nem todas as datas. |
| A afirmação de que nenhuma CNN atingiu a condição de parada estava incorreta. | Seção 3.4, [laço de treino](../treino.py#L112-L118) e [histórico B](../resultados/historico_B.csv). A melhor época de B foi a 25. Na 30, a diferença já era cinco. | As seções 2.4 e 3.1 separam seleção dos pesos e interrupção. B atingiu o critério apenas no limite de épocas. | Nenhum treino foi abreviado. A queda de D na última época, isoladamente, não diagnostica sobreajuste. |
| O subtítulo “Efeito da taxa de aprendizado e do terceiro bloco” sugeria isolamento de fatores que o texto já ressalvava. | Seção 4.1, [configuração](../config.json), [arquiteturas](../redes.py) e [pesos](../modelos/). B e D têm 5.154 e 23.714 parâmetros. | A seção 3.1 trata da seleção. O método explicita inicialização, entradas, lotes, taxas e critério de escolha. | B/C compara duas taxas nessa execução. B/D muda profundidade e capacidade. A/CNN muda a representação e a família do classificador. |
| O saldo A/D estava bem explicado, mas faltava saber se as duas CNNs erravam nos mesmos casos. | Seção 4.2 e [previsões individuais](../resultados/teste.csv), pareadas por `sample_id`. | Mantido o saldo A/D e acrescentado o pareamento B/D. A Tabela 3 reúne as quatro contagens e as métricas de cada modelo. | D acertou 12 casos que B errou e perdeu um. Dos 29 erros de D, 28 também ocorreram em B. |
| A discussão usava “cena” sem explicitar a chave da junção. A conclusão não retomava a sobreposição já registrada. | Seções 4.5, 5 e 6, [manifesto](../dados/manifesto.csv), `imgs.csv` e [auditoria](../docs/auditoria_revisao.json). | Seções 2.2 e 3.4 definem imagem de origem por ID e mostram a diferença entre 83/90 origens e 229/238 recortes. A conclusão limita a inferência a esta divisão. | Separar pontos e componentes não assegura independência entre origens. O possível impacto sobre a acurácia permanece desconhecido. |
| A versão original não detalhava o teste em origens inéditas. A primeira revisão condensou demais a proposta de previsão de risco e deixou a Figura 6 ao lado de um bloco estreito de texto. | Seção 5 e [protocolo de avaliação](../avaliacao.py). Só há classificação da data final. | A seção 3.4 discute o alcance do teste. A Figura 6 ocupa a largura da coluna e situa os dois recortes com um esquema de distância e orientação. A seção 4 desenvolve a avaliação em origens inéditas (4.1) e a previsão de risco com séries temporais (4.2). | O trabalho não avalia risco futuro, área afetada ou legalidade. |
| A leitura sobre plantas daninhas e a página de interface pouco contribuíam para interpretar a comparação espacial. | Seções 2 e 4.4. A demonstração reutiliza os recortes do teste. | Entrou a referência de dependência espacial. Ficaram a galeria, o link da aplicação e a ressalva sobre escores sem calibração. | Evita tratar a demonstração como validação externa ou explicar causalmente os erros com quatro exemplos. |

## Conferência da execução

- **Dados.** O [ZIP dos autores](https://github.com/demusis/srdesmatamentos/releases/tag/1.0) coincide byte a byte com o ZIP local. A conferência comparou 6.400 PNGs e três CSVs com o arquivo compactado. Há quatro datas distintas por ponto. A data máxima em `imgs.csv` coincide com o manifesto nos 1.600 pontos. O código 0 do ponto fornece Conservada (0) e o 2 fornece Desmatada (1), com 800 de cada. A ordenação pelo nome mudaria 1.228 escolhas. O único PNG preto, do ponto 12702 em 15/08/2017, não foi selecionado.
- **Divisão.** A reconstrução temporária por [preparacao.py](../preparacao.py) reproduziu o manifesto byte a byte. A [auditoria](../auditoria.py) comparou os grupos com os componentes conexos do grafo de distâncias de até 1 km. Foram 804, 166 e 179 componentes em treino, validação e teste, com 1.119, 243 e 238 recortes. O mínimo entre partições foi 1,017 km. O máximo dentro de um grupo foi 2,934 km. Os pontos 3654 e 3649 pertencem aos grupos 181 e 180 e compartilham a origem 2190061 em 24/09/2017. Dos sete recortes finais dessa origem, cinco foram para treino e dois para teste. A distância de 1,05 km indicada na Figura 6 é a menor entre os pares de treino e teste com origem comum.
- **Origens.** A junção por ponto e data associou um único `ImageId (Earth Explorer)` a cada recorte. Das 90 origens do teste, 83 também estão no treino e abrangem 229 recortes (96,22%). Sobram nove recortes de sete origens. Uma delas, 2188544, também ocorre na validação. O identificador não foi interpretado como uma órbita, um produto completo ou um tile.
- **Pesos.** Foram conferidos os vínculos de integridade entre arquivos, os parâmetros de A e os checkpoints de B, C e D. Reaplicar a ordem de maior F1 macro, menor perda e época mais antiga às 30 linhas de cada histórico recuperou as épocas 25, 27 e 29. O F1 de D na validação passou de 0,8971 a 0,8543 nas duas últimas épocas. A inferência usou os pesos da 29. Não houve novo treinamento.
- **Métricas.** As contagens foram refeitas com as classes reais e previstas nos quatro CSVs de validação e no CSV de teste. A acurácia usa a diagonal dividida pelo total. O F1 macro é a média aritmética dos F1 por classe. As matrizes abaixo têm linhas de referência e colunas previstas na ordem Conservada, Desmatada.

| Partição | Modelo | Matriz | Acertos | Acurácia | F1 macro |
|---|---|---|---:|---:|---:|
| Validação | A | `[[109, 12], [26, 96]]` | 205/243 | 84,36% | 0,8432 |
| Validação | B | `[[113, 8], [22, 100]]` | 213/243 | 87,65% | 0,8762 |
| Validação | C | `[[109, 12], [26, 96]]` | 205/243 | 84,36% | 0,8432 |
| Validação | D | `[[109, 12], [13, 109]]` | 218/243 | 89,71% | 0,8971 |
| Teste | A | `[[94, 25], [26, 93]]` | 187/238 | 78,57% | 0,7857 |
| Teste | B | `[[99, 20], [20, 99]]` | 198/238 | 83,19% | 0,8319 |
| Teste | D | `[[104, 15], [14, 105]]` | 209/238 | 87,82% | 0,8781 |

A e C têm a mesma matriz na validação, mas diferem em 26 previsões. No teste, A e D acertaram juntos 179 casos e erraram juntos 21. Só D acertou 30 e só A acertou oito. O saldo é 22. A diferença de **9,24 pontos percentuais** vem de 100 × 22/238, antes de arredondar as duas acurácias. Em D, a precisão de Desmatada é 105/120 (87,50%) e o recall é 105/119 (88,24%).

## Fontes e verificação editorial

- A ficha e o [texto integral de Ventura et al.](https://doi.org/10.5753/wcama.2023.230675) confirmam a autoria, o XIV WCAMA de 2023, as páginas 159–162 e o procedimento da base. A regra foi lida em `updatePointImgClass`. O [registro do código](https://github.com/demusis/srdesmatamentos/commit/7d7e5b0308c8e0915095b1b06bbc68e7da19e282) é de 2020 e a [versão 1.0](https://github.com/demusis/srdesmatamentos/releases/tag/1.0) é de 2021. A conta que os publicou identifica os artefatos no BibTeX.
- [Breiman (2001)](https://link.springer.com/article/10.1023/A:1010933404324) fundamenta a combinação de árvores. Os parâmetros e a regra de decisão de A vêm da implementação local. [Karasiak et al.](https://doi.org/10.1007/s10994-021-05972-1) motivam o cuidado com dependência espacial. O artigo saiu online em 2021 e integra o volume 111, número 7, páginas 2715–2740, de 2022. Não se importou estimativa de viés nem distância de corte desse estudo.
- A leitura retirada consta na [sessão agrícola do WVC de 2024](https://wvc2024.ufv.br/program.html) e foi publicada na [RITA em 2025](https://seer.ufrgs.br/index.php/rita/article/view/143490). O motivo da retirada foi a pertinência ao argumento.
- A [documentação do Sentinel-2](https://sentiwiki.copernicus.eu/web/s2-mission) identifica as bandas sugeridas para o estudo futuro. O corte em 31 de julho e a verificação em agosto e setembro são um exemplo hipotético. Não houve previsão nessas datas.
- O [pacote oficial da SBC](https://www.sbc.org.br/wp-content/uploads/2024/07/modelosparapublicaodeartigos.zip) confirmou igualdade byte a byte de `sbc-template.sty` e `sbc.bst`. O [exemplo da SBC](https://www.overleaf.com/latex/templates/sbc-conferences-template/blbxwjwzdngr) orientou a conferência da primeira página. Os dois resumos têm nove linhas cada. Margens e fontes do modelo foram preservadas.

Foram executados `preparacao.py --conferir`, `auditoria.py --conferir`, os cinco testes de [test_experimento.py](../tests/test_experimento.py) e o [gerador do artigo](../artigo/gerar.py). Os cinco testes passaram, inclusive a nova inferência em CPU dos quatro modelos na validação e dos três já avaliados no teste. O HTML disponível no endereço da demonstração coincidiu com a cópia local. A interface não foi usada como fonte de métricas.

O [script de compilação](../artigo/compilar.sh) foi executado com Tectonic 0.17.0 e BibTeX, usando `--only-cached` no projeto e em pasta isolada com o ZIP extraído. As oito páginas A4 renderizadas pelo Poppler foram inspecionadas visualmente e coincidiram entre as duas compilações. A conferência do PDF abrangeu as três tabelas, seis figuras, quatro escores da galeria, sete destinos de links, cinco referências bibliográficas e nove elementos citados no texto. Não restaram citações indefinidas, caracteres ausentes ou avisos de caixas no log final.

## Limitações e fatos não verificados

- Uma única divisão, uma semente e uma amostra balanceada de Mato Grosso em 2017 não demonstram estabilidade, significância ou transferência para outras regiões e anos.
- O desempenho em imagens de origem reservadas e o efeito da sobreposição sobre a acurácia continuam desconhecidos. A revisão não executou esse novo experimento.
- Não há comprovação de vistoria individual de cada PNG, calibração dos escores ou causa visual dos erros. Os registros permitem verificar a seleção implementada, sem reconstruir todo o histórico de acesso aos dados.
- Não houve reexecução do treinamento, alteração dos resultados, edição de slides, publicação ou submissão.
