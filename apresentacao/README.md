# CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2

**Apresentação de 15/12/2026.** O [artigo revisado](../output/pdf/artigo.pdf) usa Karasiak et al. (2022) para discutir dependência espacial. A aula preserva Panacho Ferreira et al. (2025), leitura sobre classificação agrícola. Os quatro itens em comum são Ventura et al., Breiman, a versão 1.0 dos dados e o código de rotulagem. As métricas descrevem a mesma execução. A CNN B atingiu a paciência na 30ª época, sem abreviar o treinamento.

[Slides em PDF](RSDD.pdf) · [PowerPoint editável](RSDD.pptx) · [Referências em slide avulso](Referencias.pptx)

Os slides 1 a 4 apresentam o problema, os rótulos e a divisão espacial. Os slides 5 a 8 comparam os modelos e detalham os resultados. O slide 9 mostra um dos [exemplos da aplicação](../docs/demo.md). O slide 10 ilustra a limitação da divisão com dois pontos a 1,05 km de distância que compartilham a mesma imagem de origem. O slide 11 reúne as referências.

A apresentação preserva a capa, os dois formatos de conteúdo e o encerramento do [template original PPGCOMP](modelo.pptx). Textos, cinco tabelas e o gráfico do slide 6 são objetos editáveis. A planilha das curvas está incorporada ao PPTX. A captura do slide 9 mostra o [falso positivo do caso 03](../figuras/app_caso_03.png).

## Conferir as curvas sem gerar a apresentação

Na raiz de `rsdd`, use Python 3.10 ou posterior. Esta conferência usa apenas a biblioteca padrão.

```bash
python3 apresentacao/conferir.py --grafico
```

O verificador segue os vínculos do slide 6 até o gráfico e a planilha incorporada. Para cada CNN, confere o nome, as referências de células, as épocas e os valores de F1 macro em três locais. A comparação usa o histórico em CSV, o valor armazenado na série nativa e a célula da planilha, com tolerância absoluta de 10⁻¹². Também confere o hash de cada histórico e a posição do marcador de seleção.

| Série | Histórico da execução | Épocas da planilha | F1 macro da planilha | Época selecionada |
|---|---|---|---|---:|
| CNN B | [historico_B.csv](../resultados/historico_B.csv) | A2 a A31 | B2 a B31 | 25 |
| CNN C | [historico_C.csv](../resultados/historico_C.csv) | C2 a C31 | D2 a D31 | 27 |
| CNN D | [historico_D.csv](../resultados/historico_D.csv) | E2 a E31 | F2 a F31 | 29 |

As três curvas totalizam 90 medidas de validação. Cada época usa os mesmos 243 recortes. As medidas de teste estão em outra tabela, no slide 7.

## Conferir os documentos distribuídos

Com o ambiente do projeto ativado e os brutos extraídos por `python aquisicao.py`, execute na raiz do projeto.

```bash
python -m pip install -r apresentacao/requirements.txt
python apresentacao/conferir.py
```

O verificador confere títulos, fontes nas notas, tabelas, gráfico, imagens e links dos arquivos finais. A opção `--bibliografia` usa só a biblioteca padrão. Ela compara as [referências da aula](referencias.json) com o [BibTeX](../artigo/referencias.bib) por chave, autor, ano, título e destino, tanto em `\url` quanto em `\href`. O gerador usa a mesma conferência. O PDF e o PPTX preservam as cinco entradas da aula.

## Gerar novamente no ambiente de autoria

Na raiz de `rsdd`, execute o comando seguinte com os PNGs originais já extraídos, os artefatos da execução arquivada, a [auditoria da revisão](../docs/auditoria_revisao.json) e a captura da interface disponíveis.

```bash
bash apresentacao/gerar.sh
```

O script de autoria não instala essas ferramentas. O gerador usa o runtime do Codex 26.1213.11034 em macOS, Node.js 24.24.0, `@oai/artifact-tool` 2.8.244, `sharp` 0.35.6, Python com `pypdf` 6.21.4, validadores da skill de apresentações, LibreOffice e Poppler. A fonte do template é Times New Roman. Para instalações em outras pastas, ajuste `CODEX_RUNTIME` e `SKILL_DIR`. A pasta indicada por `SKILL_DIR` precisa conter `container_tools/artifact_tool_utils.mjs` e os validadores Python usados por [slides.mjs](slides.mjs). O arquivo final pode ser editado diretamente no PowerPoint sem esse ambiente.

- `slides.mjs` importa o modelo institucional e prepara os slides e registra as fontes nas notas. Amplia os recortes por vizinho mais próximo.
- `dados_grafico.py` identifica as colunas e a origem dos dados na planilha incorporada. Marca as épocas escolhidas no gráfico.
- `conferir.py` verifica as séries, as fontes, os títulos, a captura e os logotipos. Confere as tabelas de validação e teste por linha e verifica a orientação e os valores da matriz de confusão da CNN D.

O comando guarda os intermediários em `.build/`, fora do Git. Ao concluir as verificações, atualiza a apresentação, o PDF e o slide avulso. A geração usa os resultados arquivados e dispensa novo treinamento.

A inspeção visual cobriu as onze páginas renderizadas a partir do PPTX pelo LibreOffice e rasterizadas pelo Poppler. O Artifact Tool reimportou o PPTX. A revisão não incluiu o Microsoft PowerPoint.
