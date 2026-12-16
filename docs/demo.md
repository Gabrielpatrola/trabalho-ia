# Demonstração da classificação de recortes

**CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2**

[Demonstração pública](https://gabrielpatrola.github.io/trabalho-ia/) · QR para a mesma página em [PNG](../figuras/QR-RSDD.png) e [SVG](../figuras/QR-RSDD.svg).

Para usar o Streamlit após a [instalação e a aquisição](../README.md), inicie o servidor na raiz do projeto e abra `http://127.0.0.1:8501` no próprio computador.

```bash
python -m streamlit run app.py
```

## Exemplos de classificação

Em **Teste**, escolha um caso e ative **Revelar referência** para comparar a decisão da CNN D com o rótulo do RSDD. No Caso 03, por exemplo, a rede indicou Desmatada com escore de 0,8057 para um ponto de referência Conservada. Esse falso positivo mostra que o escore não é uma probabilidade calibrada de acerto.

A interface calcula os dois escores e os exibe com quatro casas decimais. Os valores abaixo conferem com [teste.csv](../resultados/teste.csv).

| Captura | Ponto | Data | Conservada | Desmatada | Conferência |
|---|---|---|---:|---:|---|
| [Caso 01](../figuras/app_caso_01.png) | 12639 | 04/09/2017 | 0,8794 | 0,1206 | Acerto em Conservada |
| [Caso 02](../figuras/app_caso_02.png) | 00040 | 04/09/2017 | 0,0914 | 0,9086 | Acerto em Desmatada |
| [Caso 03](../figuras/app_caso_03.png) | 13958 | 11/09/2017 | 0,1943 | 0,8057 | Falso positivo. Referência Conservada |
| [Caso 04](../figuras/app_caso_04.png) | 02951 | 24/09/2017 | 0,8313 | 0,1687 | Falso negativo. Referência Desmatada |

## Como os casos são escolhidos

A lista oferece os 238 pontos de teste. Após a avaliação, o menor identificador de cada categoria de acerto ou erro foi colocado no início, na ordem da tabela. Os demais seguem em ordem crescente de identificador. Esses quatro casos ilustram decisões diferentes da CNN. A frequência dos erros deve ser lida na matriz de confusão do teste completo.

O CSV de previsões serve apenas para ordenar a lista. Em **Enviar PNG**, escolha um recorte RGB de 20 × 20 pixels, com 8 bits por canal, sem animação nem transparência, de até 1 MB. Aguarde o carregamento antes de trocar o arquivo. A interface não usa o nome para buscar o rótulo.

Para atualizar as capturas em um computador com Google Chrome ou Chromium do Playwright, execute `.venv/bin/python capturas.py`. O script abre um servidor temporário apenas na máquina local, revela as referências e registra a janela da aplicação.
