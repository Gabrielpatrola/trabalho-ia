# Referências e condições de uso

## Origem dos dados

Rosangela Maria Guarienti Ventura, Carlo Ralph de Musis, Thiago Meirelles Ventura e Adriano Marcelo Vilarga Corbelino II (2023). [RSDD: um Conjunto de Dados para Modelagem de Desmatamentos](https://doi.org/10.5753/wcama.2023.230675). *Anais do XIV WCAMA*, p. 159–162. [Texto integral](https://sol.sbc.org.br/index.php/wcama/article/view/25106/24927).

Segundo a seção 2, analistas da SEMA-MT validaram registros de desmatamento de 2017 identificados por comparação com 2016. A equipe do RSDD acrescentou pontos conservados, selecionou imagens Sentinel-2 e usou o Fmask para filtrar nuvens e água. O [gerador dos PNGs](https://github.com/demusis/srdesmatamentos/blob/1.0/snap.py) normaliza os canais de cor e inclui o entorno do ponto.

Há dois usos distintos do código 2 na [função de rotulagem](https://github.com/demusis/srdesmatamentos/blob/1.0/filters.py#L596-L683). Para uma imagem, indica que o índice de vegetação (NDVI) ficou entre os dois limiares regionais. Para um ponto em `points.csv`, indica a passagem de conservado a desmatado. O [manifesto](../dados/manifesto.csv) conserva o código do ponto e registra a classe binária da última imagem.

A conta `roguarienti` publicou o [código de preparação](https://github.com/demusis/srdesmatamentos/commit/7d7e5b0308c8e0915095b1b06bbc68e7da19e282) em 2020 e a [versão 1.0](https://github.com/demusis/srdesmatamentos/releases/tag/1.0) em 30 de janeiro de 2021. A [tag da distribuição](https://github.com/demusis/srdesmatamentos/tree/f3c78e12eaea7c2135cd57fd18b0e970aeb4073e) inclui o [notebook dos autores](https://github.com/demusis/srdesmatamentos/blob/1.0/notebooks/ann.ipynb), que usa bandas e índices. Neste projeto, os classificadores recebem somente os pixels RGB ou estatísticas de cor.

## Métodos e leituras

- Leo Breiman (2001). [Random Forests](https://doi.org/10.1023/A:1010933404324). *Machine Learning*, 45, 5–32. O modelo A combina 200 árvores. A implementação usa a média das [estimativas por árvore](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html#sklearn.ensemble.RandomForestClassifier.predict_proba).
- N. Karasiak, J.-F. Dejoux, C. Monteil e D. Sheeren (2022). [Spatial dependence between training and test sets: another pitfall of classification accuracy assessment in remote sensing](https://doi.org/10.1007/s10994-021-05972-1). *Machine Learning*, 111, 2715–2740. O artigo fundamenta a discussão sobre dependência espacial. O raio de 1 km é uma escolha deste projeto.
- Bianca Panacho Ferreira, Pedro Henrique Campos Moreira, Leandro Henrique Furtado Pinto Silva e João Fernando Mari (2025). [Evaluating Deep Learning Models for Effective Weed Classification in Agricultural Images](https://doi.org/10.22456/2175-2745.143490). *Revista de Informática Teórica e Aplicada*, 32(1), 265–272. A [apresentação](../apresentacao/) cita essa leitura do [XIX WVC](https://wvc2024.ufv.br/program.html) como exemplo de comparação de arquiteturas em outra base.

A [bibliografia em BibTeX](../artigo/referencias.bib) acompanha os fontes do artigo. A [documentação do Sentinel-2](https://sentiwiki.copernicus.eu/web/s2-mission) descreve as bandas de infravermelho mencionadas na proposta de trabalho futuro.

## Créditos e reutilização

**Contains modified Copernicus Sentinel data 2017.** O crédito abrange os recortes e as imagens derivadas usados na demonstração, no artigo e nos slides. Consulte o [aviso do Copernicus](https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice).

A [licença MIT](https://github.com/demusis/srdesmatamentos/blob/1.0/LICENSE) do repositório de origem trata de software e documentação. A [página da distribuição](https://github.com/demusis/srdesmatamentos/releases/tag/1.0) não explicita uma licença separada para o ZIP de imagens. O [HTML da demonstração](../index.html) contém os pesos da CNN D e os pixels, identificadores, datas e rótulos de 238 recortes. Confirme as condições com os responsáveis antes de redistribuir esse material.

O [modelo da SBC](../artigo/README.md) conserva os arquivos de estilo e seus avisos originais. O [modelo de slides](../apresentacao/modelo.pptx) e os logotipos são da UFMT. Consulte a instituição para outros usos.

As bibliotecas e fontes tipográficas seguem os termos de seus fornecedores. As licenças desses componentes não se estendem automaticamente ao código, aos pesos e aos textos deste projeto.
