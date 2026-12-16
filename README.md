# Áreas conservadas e desmatadas no RSDD

[Abrir a demonstração](https://gabrielpatrola.github.io/trabalho-ia/) · [Artigo](output/pdf/artigo.pdf) · [Proposta](output/pdf/proposta.pdf) · [Slides em PDF](apresentacao/RSDD.pdf) ou [PowerPoint](apresentacao/RSDD.pptx)

Se embaralharmos os 400 pixels de um recorte do Sentinel-2, o histograma de cores continua igual. O Random Forest deste estudo usa esse histograma, a média e o desvio padrão de cada canal de cor. Uma rede neural convolucional (CNN) também pode aprender padrões na disposição dos pixels.

Comparamos os dois métodos na classificação de áreas **conservadas** e **desmatadas** em Mato Grosso. O [Remote Sensing Deforestation Dataset (RSDD)](dados/) traz quatro imagens de 2017 para cada um dos 1.600 pontos estudados. Usamos a última imagem de cada ponto porque a classe indica o estado da área no fim do período.

![Quatro recortes do ponto 14, de julho a setembro de 2017. A última data, 4 de setembro, aparece em destaque.](artigo/figuras/serie.png)

*No ponto 14, a área estava conservada em julho e desmatada em setembro. Só a imagem de 4 de setembro entrou no treino. Cada recorte tem 20 × 20 pixels RGB.*

## Resultados

A CNN de três blocos acertou **209 dos 238** recortes de teste, 22 a mais que o Random Forest. O conjunto de teste tinha 119 exemplos de cada classe.

| Modelo | Acertos | Acurácia | F1 macro |
|---|---:|---:|---:|
| A · Random Forest | 187 | 78,57% | 0,7857 |
| B · CNN de dois blocos | 198 | 83,19% | 0,8319 |
| D · CNN de três blocos | 209 | 87,82% | 0,8781 |

Pontos separados por 1 km ou menos ficaram sempre na mesma partição. Mesmo assim, **229 dos 238 recortes de teste** vieram de imagens de satélite também usadas no treino. Os nove recortes restantes são insuficientes para avaliar o desempenho em imagens inéditas.

Nos [resultados por modelo](resultados/), veja por que a CNN C ficou fora do teste e quais erros as duas redes tiveram em comum.

## Como experimentar

Na [demonstração](https://gabrielpatrola.github.io/trabalho-ia/), selecione **Caso 03** e ative **Revelar referência**. A rede indica desmatamento onde o RSDD registra uma área conservada. Os [outros exemplos](docs/demo.md) permitem comparar esse erro com os acertos da mesma rede.

Para rodar a versão em Streamlit com os [modelos já treinados](modelos/), use Python 3.12. No Linux ou macOS, execute os comandos abaixo.

```bash
git clone https://github.com/Gabrielpatrola/trabalho-ia.git rsdd
cd rsdd
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python aquisicao.py
python pipeline.py --rapido
python -m streamlit run app.py
```

Abra `http://127.0.0.1:8501` no computador que executa o Streamlit. O script de aquisição baixa o [RSDD 1.0](https://github.com/demusis/srdesmatamentos/releases/tag/1.0) e verifica o [SHA-256 do arquivo](dados/README.md). A opção `--rapido` carrega a CNN D e compara uma previsão com o registro original.

Para treinar de novo, use `python pipeline.py --nova-execucao`. Os novos arquivos ficam em `reproducoes/`. O [guia de reprodução](docs/) explica como conferir as previsões originais e gerar os documentos.

## Autoria e dados

Projeto de Gabriel Almeida para a disciplina Tópicos Avançados em Inteligência Artificial do PPG em Computação Aplicada da Universidade Federal de Mato Grosso. O [artigo](artigo/) é de Gabriel Augusto Queiroz de Almeida, Thiago Meirelles Ventura e Josiel Maimone de Figueiredo.

Dados de [Ventura et al. (2023)](https://doi.org/10.5753/wcama.2023.230675). Contains modified Copernicus Sentinel data 2017. Consulte as [referências e condições de uso](docs/referencias.md).
