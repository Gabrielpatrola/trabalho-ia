# Demonstração no navegador

[Abrir a demonstração](https://gabrielpatrola.github.io/trabalho-ia/) · [HTML do site](../index.html) · [Aplicação em Streamlit](../app.py)

A versão web executa a CNN D, época 29, em JavaScript. O navegador calcula convoluções, ReLU, max pooling, média global, camada linear e softmax. O modelo recebe apenas os pixels RGB. O processamento de um PNG enviado acontece no dispositivo do visitante.

## Gerar para uso local

Na raiz do projeto, ative o [ambiente Python](../README.md) e execute os comandos abaixo. O primeiro recupera os dados, e o segundo gera ou substitui `pages/index.html`. Abra esse arquivo em um navegador para usar a aplicação offline.

```bash
python aquisicao.py
python pages/gerar.py
```

O [gerador](gerar.py) combina o [modelo HTML](pagina.html.in), os [pesos](../modelos/D.pt), os pixels dos 238 recortes de teste, seus IDs, datas e rótulos. A exportação não contém coordenadas nem uma tabela de previsões. O CSV serve para ordenar os exemplos. Os comandos acima mantêm intacto o arquivo da raiz que atende ao GitHub Pages.

## Conferir o HTML gerado

Use Chrome instalado ou instale o Chromium correspondente à versão do Playwright com `python -m playwright install chromium`. Depois execute `python pages/testar.py`. A conferência compara as 238 decisões com [teste.csv](../resultados/teste.csv), exige erro absoluto de escore inferior a 0,00001 e verifica envio de imagens, navegação, tela móvel e ausência de requisições externas durante o uso. As capturas de teste ficam em `tmp/pages/`.

## Créditos e distribuição

O HTML contém parte da base. A [versão 1.0](https://github.com/demusis/srdesmatamentos/releases/tag/1.0) não explicita uma licença própria para o arquivo de imagens. A [licença MIT](https://github.com/demusis/srdesmatamentos/blob/1.0/LICENSE) do software de origem não foi estendida aqui aos pixels, rótulos ou pesos. A demonstração já publicada em `master` permanece em [index.html](../index.html) na raiz. A nova exportação de trabalho em `pages/index.html` fica fora do Git. Confirme as condições com os responsáveis antes de redistribuir esse conteúdo, inclusive em uma Release.

Dados de [Ventura et al. (2023)](https://doi.org/10.5753/wcama.2023.230675). **Contains modified Copernicus Sentinel data 2017**. [Condições do Copernicus](https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice). Modelo, treinamento e implementação da demonstração pelo projeto de Gabriel Almeida (UFMT).

A [edição publicada originalmente](https://github.com/gabrielpatrola/trabalho-ia/commit/f4834b6bf893a461c17a8ef9e2606015d080f4fc) é anterior ao aviso de créditos ampliado no modelo local. A versão pública permanece no endereço acima.
