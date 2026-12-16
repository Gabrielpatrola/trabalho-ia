# CNNs compactas e Random Forest na classificação de recortes de áreas conservadas e desmatadas do RSDD

O artigo de Gabriel Augusto Queiroz de Almeida, Thiago Meirelles Ventura e Josiel Maimone de Figueiredo (UFMT) tem oito páginas A4, seis figuras e três tabelas. A demonstração está vinculada na página 6. A página 7 apresenta o compartilhamento de imagens de origem e inicia a seção 4, Trabalhos futuros. A página 8 desenvolve a proposta de previsão de risco e traz a conclusão e as referências.

## Compilar o artigo

A partir da pasta que contém `artigo/`, no projeto ou depois de extrair o pacote de fontes, execute com Bash e Tectonic (versão conferida 0.17.0).

```bash
bash artigo/compilar.sh
```

O script compila [main.tex](main.tex) com o BibTeX integrado e repete as passagens necessárias para resolver as referências. O PDF fica em `output/pdf/artigo.pdf`. Os logs ficam em `tmp/latex/main.log` e `tmp/latex/main.blg`. O cache de pacotes TeX é `tmp/tex-cache/`, salvo se a variável `TECTONIC_CACHE_DIR` indicar outro local. Na primeira execução pode ser preciso acesso à rede para baixar pacotes. Se o cache estiver completo, use o comando abaixo.

```bash
bash artigo/compilar.sh --only-cached
```

Para gerar apenas `main.pdf` na própria pasta `artigo/`, execute nela `tectonic --keep-logs main.tex`. O texto está em UTF-8. Edite [referencias.bib](referencias.bib) para mudar as referências. A compilação usa os fragmentos `particoes.tex`, `validacao.tex`, `teste.tex` e `casos.tex`, os nove PNGs citados nos fontes e os dois arquivos da SBC. Não exige os dados brutos, o ambiente Python ou os modelos.

## Modelo SBC

O [portal da SBC](https://www.sbc.org.br/documentosinstitucionais/) distribui os [modelos para publicação de artigos](https://www.sbc.org.br/wp-content/uploads/2024/07/modelosparapublicaodeartigos.zip). Os dois arquivos locais coincidem byte a byte com os da pasta `modelosparapublicaodeartigos/Template_SBC/template-latex/` do ZIP consultado na revisão. A estrutura segue o [exemplo SBC no Overleaf](https://www.overleaf.com/latex/templates/sbc-conferences-template/blbxwjwzdngr), com classe article de 12 pontos, margens e tipografia do estilo. O campo `note` torna os links visíveis na bibliografia, pois o estilo não imprime o campo `doi` por conta própria.

| Arquivo | SHA-256 |
|---|---|
| ZIP da SBC | `2c4524a43fa1a6cc20b2f444448bb74ba42a3d33d56e9c8a4aba4654fdc6731a` |
| [sbc-template.sty](sbc-template.sty) | `dbe513d56dde32bedc53dcf7b9efba052ff1b3b747037ed2f284f7095a91e895` |
| [sbc.bst](sbc.bst) | `d884c6793e4ea54d13f5c751b3d6f4ea529a62d0906cd9774f2ec350b394691f` |

## Regenerar tabelas e figuras no projeto completo

Etapa opcional para quem tem o repositório `rsdd`, os arquivos de `dados/brutos/`, os pesos e a execução arquivada. Com as dependências do projeto instaladas, execute na raiz de `rsdd`.

```bash
.venv/bin/python preparacao.py --conferir
.venv/bin/python auditoria.py --conferir
.venv/bin/python -m pytest -q tests/test_experimento.py
.venv/bin/python artigo/gerar.py
bash artigo/compilar.sh --only-cached
```

O gerador reescreve os fragmentos das tabelas e as imagens derivadas. Também confere as contagens pareadas A/D e B/D, as origens compartilhadas e a seleção dos exemplos. Não treina modelos. A figura de matrizes separada e a captura da interface da versão anterior não entram no PDF atual. Se editar os fragmentos manualmente, a regeneração substituirá essas edições.

| Elemento | Origem e leitura |
|---|---|
| Figura 1 | Quatro PNGs do ponto 14 em ordem cronológica. Apenas o de 04/09/2017 foi selecionado. |
| Figura 2 | Coordenadas e partições do manifesto. A árvore geradora mínima mostra um subconjunto das ligações do componente 295. Os deslocamentos locais são aproximados. |
| Figura 3 | Recorte final do ponto 14, histogramas de A e canais 1 a 4 da primeira convolução de D após ReLU, antes do pooling, em escala comum. |
| Figura 4 | Trinta valores de F1 macro por CNN e perdas de D. A perda de treino pondera os lotes pelo tamanho. |
| Figura 5 | Menor ID por categoria no teste de D. O escore se refere a Desmatada. A ampliação preserva os pixels por vizinho mais próximo. |
| Figura 6 | Par de treino e teste mais próximo entre os de mesma origem, sem seleção por acerto. Os recortes dos pontos 3654 e 3649 vêm da origem 2190061, de 24/09/2017. A vista central usa deslocamentos locais calculados a partir das coordenadas, com o norte para cima. A distância indicada foi calculada por haversine. A barra de escala de 500 m vale só para o esquema central. |
| Tabelas 1 a 3 | Partições da auditoria e métricas de validação e teste. Na Tabela 3, as quatro contagens de cada linha são verdadeiro negativo, falso positivo, falso negativo e verdadeiro positivo, nessa ordem. |

O relatório da revisão está em `docs/revisao_artigo.md` no projeto completo.
