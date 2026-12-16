# Classificação de recortes do RSDD

[Slides em PDF](RSDD.pdf) · [PowerPoint editável](RSDD.pptx) · [Referências em slide avulso](Referencias.pptx)

Na apresentação de 15 de dezembro de 2026, os slides 6 a 8 mostram a escolha da rede, os resultados do teste e os erros por classe. O [caso 03](../docs/demo.md) aparece no slide 9. No slide 10, dois pontos a 1,05 km de distância ilustram como o treino e o teste podem compartilhar a mesma imagem de origem.

O PowerPoint usa o [modelo do PPGCOMP](modelo.pptx). Os textos, as cinco tabelas e o gráfico são editáveis. Os valores do gráfico ficam em uma planilha incorporada ao arquivo. As notas identificam as fontes de cada slide.

## Verificar os slides

Com Python 3.10 ou posterior, execute os comandos na raiz do repositório. As duas verificações abaixo usam apenas a biblioteca padrão.

```bash
python apresentacao/conferir.py --grafico
python apresentacao/conferir.py --bibliografia
```

A primeira compara as 90 medidas de F1 macro no gráfico, na planilha e nos históricos de [B](../resultados/historico_B.csv), [C](../resultados/historico_C.csv) e [D](../resultados/historico_D.csv). Também confere as épocas marcadas, 25, 27 e 29, respectivamente.

A segunda compara as [referências dos slides](referencias.json) com a [bibliografia do artigo](../artigo/referencias.bib). Quatro fontes são comuns aos dois trabalhos. A apresentação inclui a leitura de Panacho Ferreira et al. sobre classificação agrícola. O [artigo revisado](../output/pdf/artigo.pdf) cita Karasiak et al. na discussão sobre dependência espacial.

Para verificar também os textos, as imagens, as tabelas e os links, siga a [instalação do projeto](../README.md#como-experimentar), baixe os recortes e execute os comandos a seguir.

```bash
python -m pip install -r apresentacao/requirements.txt
python apresentacao/conferir.py
```

## Gerar o PowerPoint e o PDF

Para editar os slides manualmente, basta abrir [RSDD.pptx](RSDD.pptx). A geração automática com `bash apresentacao/gerar.sh` depende do ambiente de autoria e dos dados originais.

O [script](gerar.sh) usa o runtime do Codex 26.1213.11034 em macOS, Node.js 24.24.0, `@oai/artifact-tool` 2.8.244, `sharp` 0.35.6, Python com `pypdf` 6.21.4, LibreOffice, Poppler e Times New Roman. Se os caminhos forem diferentes, ajuste `CODEX_RUNTIME` e `SKILL_DIR`. O segundo deve apontar para a pasta que contém `container_tools/artifact_tool_utils.mjs` e os validadores usados em [slides.mjs](slides.mjs).

O gerador monta os slides a partir do modelo institucional e dos resultados arquivados. [dados_grafico.py](dados_grafico.py) vincula as curvas à planilha. O script mantém os intermediários em `.build/` e só substitui os arquivos finais após as verificações.
