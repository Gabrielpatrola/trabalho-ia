# Referências e notas de leitura

**CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2**

[Bibliografia do artigo em BibTeX](../artigo/referencias.bib)

## Como o RSDD foi construído

Rosangela Maria Guarienti Ventura, Carlo Ralph de Musis, Thiago Meirelles Ventura e Adriano Marcelo Vilarga Corbelino II (2023). [RSDD: um Conjunto de Dados para Modelagem de Desmatamentos](https://doi.org/10.5753/wcama.2023.230675). *Anais do XIV Workshop de Computação Aplicada à Gestão do Meio Ambiente e Recursos Naturais*, João Pessoa, PB. Sociedade Brasileira de Computação, Porto Alegre, p. 159–162. [Texto integral na SBC](https://sol.sbc.org.br/index.php/wcama/article/view/25106/24927).

- **Origem dos registros.** Segundo a seção 2, analistas da SEMA-MT validaram informações sobre novos desmates em 2017, identificados por comparação com 2016. A equipe do RSDD selecionou cenas Sentinel-2, descartou pontos com valores nulos e usou o Fmask para filtrar nuvens e água. O artigo descreve 800 pontos de desmate e 800 pontos conservados para comparação. A validação ambiental refere-se aos registros de desmate. O artigo não documenta vistoria individual de cada PNG.
- **Rótulos.** Os autores definiram limiares regionais do índice de vegetação NDVI a partir da inspeção visual das imagens. Na [função `updatePointImgClass`](https://github.com/demusis/srdesmatamentos/blob/1.0/filters.py#L596-L683), as linhas 659–660 distinguem três estados da imagem e as linhas 679–681 combinam o primeiro e o último estados para rotular o ponto.
- **Área central e entorno.** Na Figura 1 do artigo, o retângulo vermelho delimita uma área central de 60 × 60 m. O [gerador dos PNGs](https://github.com/demusis/srdesmatamentos/blob/1.0/snap.py) usa a composição em cor verdadeira do Sentinel-2, normaliza cada canal e permite desenhar um contorno vermelho. Os PNGs também incluem o entorno. A [auditoria da versão usada](../resultados/auditoria.json) não encontrou pixels RGB (255, 0, 0) nos 6.400 arquivos.

| Unidade | Interpretação do código |
|---|---|
| Imagem durante a preparação original | NDVI acima do limite superior indica conservada (0). Abaixo do inferior indica desmatada (1). A faixa intermediária recebe 2. |
| Ponto na versão distribuída | Tanto o início quanto o fim conservados resultam em 0. Início conservado e fim desmatado resultam em 2. |
| Recorte selecionado neste projeto | A imagem mais recente de cada ponto recebe o rótulo 0 (Conservada) ou 1 (Desmatada), conforme o ponto pertença à classe 0 ou 2. |

O NDVI participa da construção da referência. Os classificadores do projeto usam somente RGB. A avaliação mede a concordância com os rótulos do RSDD para a data final.

## Arquivos, versões e créditos

A conta `roguarienti` registrou [`filters.py` em outubro de 2020](https://github.com/demusis/srdesmatamentos/commit/7d7e5b0308c8e0915095b1b06bbc68e7da19e282) e publicou a [versão 1.0 do RSDD](https://github.com/demusis/srdesmatamentos/releases/tag/1.0) em 30 de janeiro de 2021. A [tag 1.0](https://api.github.com/repos/demusis/srdesmatamentos/git/ref/tags/1.0) aponta para a revisão [`f3c78e12`](https://github.com/demusis/srdesmatamentos/tree/f3c78e12eaea7c2135cd57fd18b0e970aeb4073e). O [arquivo de licença](https://github.com/demusis/srdesmatamentos/blob/1.0/LICENSE) especifica a licença MIT para o software e sua documentação. A página da versão não indica uma licença separada para o ZIP de imagens.

O [ZIP de dados](https://github.com/demusis/srdesmatamentos/releases/download/1.0/rsdd20210130_dataset.zip) tem 13.252.788 bytes. A seção 3 do artigo menciona hectares em `points.csv`. O arquivo distribuído contém `PointId`, `Longitude`, `Latitude` e `Class`. Os arquivos `imgs.csv` e `bands.csv` não trazem classe por imagem. O [manifesto](../dados/manifesto.csv) registra uma data por ponto, selecionada pelo maior valor cronológico entre as quatro datas disponíveis.

O [notebook dos autores](https://github.com/demusis/srdesmatamentos/blob/1.0/notebooks/ann.ipynb) usa dados tabulares de bandas e índices com uma rede densa. A seleção da data final, a separação espacial, o treinamento dos classificadores RGB e a avaliação registrada em [resultados](../resultados/) pertencem ao projeto da disciplina.

## Random Forest

Leo Breiman (2001). [Random Forests](https://doi.org/10.1023/A:1010933404324). *Machine Learning*, v. 45, n. 1, p. 5–32. [Versão do autor, seção 1.1](https://www.stat.berkeley.edu/~breiman/randomforest2001.pdf).

Breiman descreve a combinação de árvores treinadas com aleatoriedade. Na configuração A, o [extrator de cor](../redes.py) resume cada canal por 16 frequências, uma média e um desvio padrão. Para os 54 atributos resultantes, [`predict_proba` do scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html#sklearn.ensemble.RandomForestClassifier.predict_proba) calcula a média das proporções de classe nas folhas alcançadas. O [código do projeto](../treino.py) escolhe a classe com maior escore. A comparação com as CNNs muda tanto a representação quanto o classificador.

## Dependência espacial no artigo revisado

N. Karasiak, J.-F. Dejoux, C. Monteil e D. Sheeren (2022). [Spatial dependence between training and test sets: another pitfall of classification accuracy assessment in remote sensing](https://doi.org/10.1007/s10994-021-05972-1). *Machine Learning*, 111, 2715–2740. A referência motiva examinar a dependência espacial. O raio de 1 km é uma escolha deste projeto. A [análise de origens](../analises/conferir_origens.py) não mede quanto a sobreposição altera a acurácia.

## Leitura do XIX WVC na aula de 15/12/2026

A apresentação e o roteiro preservam a leitura da aula. A [revisão do artigo](revisao_artigo.md) explica a troca por Karasiak et al. na discussão de transferência para novas imagens.

Bianca Panacho Ferreira, Pedro Henrique Campos Moreira, Leandro Henrique Furtado Pinto Silva e João Fernando Mari (2025). [Evaluating Deep Learning Models for Effective Weed Classification in Agricultural Images](https://doi.org/10.22456/2175-2745.143490). *Revista de Informática Teórica e Aplicada*, v. 32, n. 1, p. 265–272. O trabalho consta na [sessão TS2 do XIX WVC, de 7 de novembro de 2024](https://wvc2024.ufv.br/program.html). A [revista](https://seer.ufrgs.br/index.php/rita/article/view/143490) publicou o artigo em 20 de fevereiro de 2025.

Nas [seções 3.1 a 3.5](https://seer.ufrgs.br/index.php/rita/article/download/143490/94899), os autores descrevem a classificação de plantas daninhas na base DeepWeeds. Compararam ResNet-50, EfficientNet V2 e Vision Transformer com pesos pré-treinados, investigaram o aumento de dados e avaliaram acurácia, precisão, recall e F1. A relação com este projeto é a comparação de arquiteturas com métricas comuns. No RSDD, o [treinamento das CNNs](../treino.py) partiu de pesos aleatórios, sem [aumento de dados](../config.json). Os resultados agrícolas não estimam o desempenho no RSDD.

## Software

As [dependências registradas](../requirements.txt) identificam as versões usadas. O [guia do artigo](../artigo/README.md) e o [guia da apresentação](../apresentacao/README.md) descrevem a produção dos materiais.

| Função | Documentação |
|---|---|
| Camadas e função de perda das CNNs | [PyTorch](https://docs.pytorch.org/docs/stable/nn.html) |
| Agrupamento espacial, classificador de referência e métricas | scikit-learn · [DBSCAN](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html), [RandomForestClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html), [F1](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.f1_score.html) |
| Matrizes, datas e tabelas | [NumPy](https://numpy.org/doc/stable/) e [pandas](https://pandas.pydata.org/docs/) |
| Leitura de imagens e gráficos | [Pillow](https://pillow.readthedocs.io/en/stable/reference/Image.html) e [Matplotlib](https://matplotlib.org/stable/) |
| Interface e capturas da demonstração | [Streamlit](https://docs.streamlit.io/develop/api-reference) e [Playwright](https://playwright.dev/python/) |
