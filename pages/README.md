# Demonstração no navegador

[Abrir a aplicação](https://gabrielpatrola.github.io/trabalho-ia/) · [Ver exemplos](../docs/demo.md)

O navegador executa a CNN de três blocos com os [pesos da época 29](../modelos/D.pt). A implementação em JavaScript calcula a previsão a partir dos pixels RGB. Um PNG enviado pelo visitante fica no dispositivo.

Há dois arquivos com funções diferentes.

- [`index.html` na raiz](../index.html) é a versão publicada no GitHub Pages. Também funciona offline.
- `pages/index.html` é a cópia que o [gerador](gerar.py) cria para testes. O Git ignora esse arquivo. Gerá-lo não altera o site.

## Gerar e testar uma cópia

Na raiz do repositório, com o [ambiente Python](../README.md#como-experimentar) ativo, execute os comandos abaixo. O teste precisa de Chrome instalado ou de Chromium, disponível com `python -m playwright install chromium`.

```bash
python aquisicao.py
python pages/gerar.py
python pages/testar.py
```

O gerador combina o [modelo HTML](pagina.html.in) com os pesos da CNN e os 238 recortes de teste. Para cada recorte, inclui o identificador, a data e a classe de referência. O [CSV de previsões](../resultados/teste.csv) define a ordem dos quatro primeiros casos. Os escores são calculados no navegador.

O [teste](testar.py) compara cada decisão com a previsão em Python e exige diferença absoluta inferior a 0,00001 nos escores. Também verifica o envio de PNG, a navegação, a tela móvel e a ausência de requisições externas. As capturas ficam em `tmp/pages/`.

## Distribuição

O HTML inclui parte da base de [Ventura et al. (2023)](https://doi.org/10.5753/wcama.2023.230675). Contains modified Copernicus Sentinel data 2017. Consulte as [condições de uso](../docs/referencias.md) antes de redistribuí-lo. O modelo local contém um aviso de créditos mais detalhado que a [edição publicada](https://github.com/Gabrielpatrola/trabalho-ia/commit/f4834b6bf893a461c17a8ef9e2606015d080f4fc).
