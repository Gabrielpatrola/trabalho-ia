# Como interpretar uma previsão

Na [demonstração](https://gabrielpatrola.github.io/trabalho-ia/), abra o **Caso 03**. A CNN atribui escore de 0,8057 à classe Desmatada. Ao ativar **Revelar referência**, aparece a classificação do RSDD para o mesmo ponto, Conservada. Esse é um dos 15 falsos positivos da rede.

![Caso 03 na aplicação local. A classe prevista é Desmatada e a referência do RSDD é Conservada.](../figuras/app_caso_03.png)

O maior dos dois escores determina a classe. O valor 0,8057 não significa que a rede tenha 80,57% de chance de acertar. Para medir a frequência de acertos, consulte os [resultados dos 238 recortes](../resultados/).

## Quatro exemplos do teste

A aplicação começa pelo ponto de menor ID em cada tipo de decisão. Depois, apresenta os demais pontos em ordem crescente de ID. Os links abrem capturas da versão em Streamlit.

| Caso | Ponto | Referência | Previsão | Escore de Desmatada |
|---|---:|---|---|---:|
| [01](../figuras/app_caso_01.png) | 12639 | Conservada | Conservada | 0,1206 |
| [02](../figuras/app_caso_02.png) | 40 | Desmatada | Desmatada | 0,9086 |
| [03](../figuras/app_caso_03.png) | 13958 | Conservada | Desmatada | 0,8057 |
| [04](../figuras/app_caso_04.png) | 2951 | Desmatada | Conservada | 0,1687 |

O [CSV de teste](../resultados/teste.csv) define a ordem inicial dos casos. A cada seleção, a aplicação calcula os escores a partir dos pixels.

## Enviar uma imagem

Em **Enviar PNG**, escolha um recorte RGB de 20 × 20 pixels, com 8 bits por canal, sem transparência ou animação e de até 1 MB. A versão web processa o arquivo no navegador. Como a imagem enviada não traz um rótulo de referência, a interface mostra apenas a previsão.

Para usar o [Streamlit local](../README.md#como-experimentar), instale as dependências e execute `python -m streamlit run app.py`. O comando `python scripts/capturar_app.py` recria as quatro capturas com Chrome ou Chromium do Playwright.

O QR da demonstração está disponível em [PNG](../figuras/QR-RSDD.png) e [SVG](../figuras/QR-RSDD.svg).
