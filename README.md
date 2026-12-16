# RSDD · Classificação de áreas conservadas e desmatadas

**Gabriel Almeida · Universidade Federal de Mato Grosso · PPG em Computação Aplicada**<br>
Tópicos Avançados em Inteligência Artificial · Projeto de aplicação

Uma CNN compacta acerta mais que um Random Forest baseado em estatísticas de cor? Comparamos os modelos em recortes Sentinel-2 de Mato Grosso de 2017. Para cada ponto do RSDD, usamos a última imagem RGB de 20 × 20 pixels e atribuímos uma classe ao recorte inteiro, **Conservada (0)** ou **Desmatada (1)**.

A CNN D acertou **209 de 238** recortes de teste (87,82%, F1 macro de 0,8781). **229 dos 238** vieram de imagens de origem usadas também no treino. Os resultados permitem comparar os modelos nessa divisão. O desempenho em origens inéditas permanece em aberto.

## Materiais da disciplina

| Material | Acesso |
|---|---|
| Proposta | [PDF](output/pdf/proposta.pdf) · [Texto](docs/proposta.md) |
| Artigo SBC revisado | [PDF de oito páginas](output/pdf/artigo.pdf) · [LaTeX](artigo/main.tex) · [Bibliografia](artigo/referencias.bib) · [Revisão científica](docs/revisao_artigo.md) |
| Aula de 15/12/2026 | [Slides em PDF](apresentacao/RSDD.pdf) · [PowerPoint editável](apresentacao/RSDD.pptx) · [Roteiro](apresentacao/roteiro.md) · [Versão simplificada](output/pdf/roteiro-simplificado.pdf) |
| Demonstração | [Abrir no navegador](https://gabrielpatrola.github.io/trabalho-ia/) · [Guia de um minuto](docs/demo.md) · [Exemplo de falso positivo](figuras/app_caso_03.png) |
| Ensaio | [Fala completa](apresentacao/fala.pdf) · [Guia de uma página](apresentacao/guia.pdf) · [Perguntas](docs/perguntas.md) |
| Documentos anteriores | [Relatório técnico de quatro páginas](output/pdf/relatorio.pdf) · [Revisão crítica](docs/revisao_critica.md) · [Histórico da execução](PROGRESSO.md) |

O artigo de **Gabriel Augusto Queiroz de Almeida, Thiago Meirelles Ventura e Josiel Maimone de Figueiredo** tem seis figuras e três tabelas. O link da demonstração está na página 6. O relatório de 15/12/2026 (versão `bbf3513`) documenta a mesma execução antes da revisão do artigo. Para interpretar os resultados, use o artigo revisado. Os [slides da aula](apresentacao/README.md) mantêm dez slides de fala e um de referências, com a bibliografia daquele momento.

## Onde encontrar os arquivos

| Local | Conteúdo |
|---|---|
| Raiz e [testes](tests/) | [Configuração](config.json), [aquisição](aquisicao.py), [preparação](preparacao.py), [treino](treino.py), [avaliação](avaliacao.py), [inferência](inferencia.py), [aplicação](app.py) e [pipeline](pipeline.py) |
| [Dados](dados/README.md) | [Manifesto](dados/manifesto.csv) com pontos, datas, grupos espaciais, partições e hashes dos pixels |
| [Modelos](modelos/README.md) | [Random Forest A](modelos/A.joblib) e pesos das CNNs [B](modelos/B.pt), [C](modelos/C.pt) e [D](modelos/D.pt) |
| [Resultados](resultados/) e [figuras](figuras/) | Métricas, previsões, históricos, [seleção](resultados/selecao.json), [auditoria](resultados/auditoria.json), gráficos e capturas |
| [Análises](analises/) e [scripts](scripts/) | Conferência independente, estudo das origens, validação do artigo e criação do pacote SBC |
| [Documentação](docs/), [artigo](artigo/README.md), [PDFs](output/pdf/) e [apresentação](apresentacao/README.md) | Proposta, revisões, fontes dos documentos, modelo institucional e entregas finais |
| [Aplicação web](pages/README.md) | Modelo HTML e scripts para gerar e verificar a versão offline |

## Instalação, dados e aplicação local

Para obter o projeto completo em uma pasta nova, clone o branch `master` do [repositório no GitHub](https://github.com/gabrielpatrola/trabalho-ia). Se já tiver uma cópia atual, entre na raiz do projeto e pule esta etapa.

```bash
git clone --branch master --single-branch https://github.com/gabrielpatrola/trabalho-ia.git rsdd
cd rsdd
```

O [index.html](index.html) da raiz mantém a demonstração do GitHub Pages. Para experimentar a CNN sem instalar Python, abra esse arquivo no navegador ou acesse a [versão pública](https://gabrielpatrola.github.io/trabalho-ia/). Os códigos curtos de commits nos registros históricos identificam revisões locais anteriores à integração com o site.

Com Python 3.12, execute na raiz do repositório. Os comandos usam um shell de Linux ou macOS. No PowerShell, ative o ambiente com `.venv\Scripts\Activate.ps1`. As [versões das dependências](requirements.txt) correspondem ao [ambiente original](resultados/ambiente.json), macOS arm64 com Python 3.12.16. A disponibilidade dos pacotes, especialmente PyTorch, depende da plataforma.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python aquisicao.py
python pipeline.py --rapido
python -m streamlit run app.py
```

O [RSDD de Ventura et al.](https://doi.org/10.5753/wcama.2023.230675) está disponível no [projeto dos autores](https://github.com/demusis/srdesmatamentos). O script baixa [rsdd20210130_dataset.zip](https://github.com/demusis/srdesmatamentos/releases/download/1.0/rsdd20210130_dataset.zip) da [versão 1.0](https://github.com/demusis/srdesmatamentos/releases/tag/1.0), confere o SHA-256 do arquivo de 13.252.788 bytes e extrai três CSVs e 6.400 PNGs em `dados/brutos/`. Para uso offline, coloque o ZIP já obtido nessa pasta com o nome original e execute o mesmo script. Ele reutiliza a cópia se o hash conferir.

```text
1b4492cfe5a68ca171517c7544911326870a99159f7fafad5071fa1b75e4d7e3
```

Com o servidor ativo, abra `http://127.0.0.1:8501` no próprio computador. Em **Teste**, revele a referência dos casos 01 a 04 para ver dois acertos, um falso positivo e um falso negativo. O CSV ordena os exemplos. A aplicação confere o hash dos pesos de D e calcula os escores a partir dos pixels em CPU. Em **Enviar PNG**, use RGB de 8 bits por canal, 20 × 20 pixels, sem animação nem transparência, até 1 MB. Os escores softmax não são probabilidades calibradas de acerto.

## Conferir a execução arquivada

Depois da aquisição, `python pipeline.py --rapido` confere os vínculos de integridade e uma inferência. Para aprofundar a conferência, escolha os comandos abaixo conforme a finalidade. Execute sem a opção `-O`. Use apenas arquivos joblib de origem confiável.

```bash
python inferencia.py dados/brutos/Snaps/00040-04-09-2017.png
python preparacao.py --conferir
python auditoria.py --conferir
python scripts/conferir_entrega.py
python analises/conferir_origens.py
```

A preparação recompõe o manifesto em pasta temporária. A auditoria compara a extração, as partições e o [registro de origens](docs/auditoria_revisao.json). O [verificador independente](scripts/conferir_entrega.py) valida os hashes e recalcula 972 decisões de validação e 714 de teste em CPU. A CNN C participou apenas da validação. A [análise de origens](analises/conferir_origens.py) confere também os erros pareados. Os [testes de integração](tests/test_app.py) podem ser executados com `python -m pytest -q tests/test_app.py`.

### Novo treinamento em destino separado

Para iniciar deliberadamente outro experimento, use o comando abaixo. A conferência dos pesos fornecidos dispensa esse passo.

```bash
python pipeline.py --nova-execucao
```

O comando cria uma pasta exclusiva em `reproducoes/`, copia código, configuração, testes e o ZIP disponível e executa preparação, piloto, treino, seleção, teste, gráficos e verificações. Os geradores avulsos podem gravar resultados na pasta em que estão instalados. Use o modo isolado para preservar a entrega. As CNNs usam CUDA, MPS ou CPU conforme a disponibilidade. Em Linux ou macOS, `RSDD_DEVICE=cpu python pipeline.py --nova-execucao` força CPU. A semente sozinha não garante pesos idênticos entre plataformas.

## Protocolo e resultados

Selecionamos a maior data de cada um dos 1.600 pontos, sem propagar a classe para datas anteriores. Os códigos 0 e 2 do ponto tornam-se, respectivamente, 0 e 1 na última data. Os 1.149 componentes de vizinhança de até 1 km ficaram inteiros em treino (1.119), validação (243) ou teste (238). A floresta usa 54 estatísticas de cor. As [CNNs](redes.py) recebem valores RGB divididos por 255, sem aumento de dados. Nenhum classificador recebe ID, coordenadas, nome de arquivo, data, NDVI ou bandas adicionais.

### Validação

| Modelo | Configuração | Época selecionada | Acurácia | F1 macro |
|---|---|---:|---:|---:|
| A | Random Forest, 200 árvores | — | 84,36% | 0,8432 |
| B | 2 blocos, taxa 0,001 | 25 | 87,65% | 0,8762 |
| C | 2 blocos, taxa 0,0003 | 27 | 84,36% | 0,8432 |
| D | 3 blocos, taxa 0,001 | 29 | 89,71% | 0,8971 |

O F1 macro de [validação](resultados/metricas_validacao.csv) definiu B entre as redes de dois blocos e D para a aplicação. O mesmo critério escolheu os pesos, com desempate por menor perda e depois pela primeira época. [Seleção arquivada](resultados/selecao.json) · [Históricos](figuras/curvas.png).

### Teste

| Modelo | Acertos | Acurácia | Precisão de Desmatada | Recall de Desmatada | F1 macro | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 187 | 78,57% | 78,81% | 78,15% | 0,7857 | 25 | 26 |
| B | 198 | 83,19% | 83,19% | 83,19% | 0,8319 | 20 | 20 |
| D | 209 | 87,82% | 87,50% | 88,24% | 0,8781 | 15 | 14 |

[Previsões](resultados/teste.csv) · [Métricas](resultados/metricas.csv) · [Matrizes](figuras/matrizes.png) · [Galeria](figuras/galeria.png). A comparação entre a floresta e as CNNs muda a representação e o classificador. B e D diferem na profundidade e no número de parâmetros. A evidência se limita a uma semente, uma partição e uma amostra balanceada de 2017. Não foi avaliada significância estatística.

As três CNNs completaram 30 épocas. Só B atingiu o critério de parada, na última época. O [cruzamento por ponto e data](docs/auditoria_revisao.json) identificou 83 das 90 origens do teste também no treino. Os nove recortes das sete origens restantes são insuficientes para medir transferência. Delimitação de polígonos, cálculo de áreas, avaliação de legalidade e previsão de desmatamento futuro ficam fora do escopo.

**Estudo de viabilidade.** Unir pontos por proximidade de até 1 km **ou** por imagem de origem comum produz 114 componentes. A [análise](analises/conferir_origens.py) encontrou uma distribuição possível de 1.120, 240 e 240 pontos com classes equilibradas. Essa alternativa não foi usada para treinar ou medir desempenho. A divisão avaliada continua sendo a do manifesto.

## Regenerar documentos e demonstração

Os PDFs e o PPTX prontos podem ser consultados diretamente. As dependências de sistema, fontes e ferramentas de autoria abaixo são adicionais ao `requirements.txt`. Para preservar os originais, rode os geradores que substituem arquivos em uma cópia de trabalho separada.

- **[Artigo SBC](artigo/README.md)** — `bash artigo/compilar.sh` usa Bash e Tectonic com LaTeX e BibTeX. Os quatro fragmentos e nove PNGs acompanham os fontes. `python scripts/validar_artigo.py` requer Poppler. Com `--compilar`, também recompila uma cópia dos fontes e uma do ZIP em diretórios temporários. `python scripts/empacotar_artigo.py` cria o ZIP em `output/fontes/` para uma eventual Release. Se já existir, escolha outro arquivo com `--saida`.
- **[Apresentação](apresentacao/README.md)** — a geração usa Node.js, Artifact Tool, Sharp, validadores de apresentação, LibreOffice, Poppler e Times New Roman. A conferência completa usa também [pypdf](apresentacao/requirements.txt). O [roteiro simplificado](apresentacao/roteiro_simplificado/gerar.py) regenera miniaturas dos slides com Poppler e usa ReportLab e Arial.
- **[Proposta e relatório](documentos.py)** — `python documentos.py` usa ReportLab e Matplotlib. Para atualizar as capturas, `python capturas.py` requer Chrome ou Chromium do Playwright.
- **[Demonstração offline](pages/README.md)** — depois da aquisição, `python pages/gerar.py` gera um HTML local com pesos e recortes. `python pages/testar.py` usa Chrome ou Chromium, instalável com `python -m playwright install chromium`. Esses comandos não publicam o site.

## Referências, créditos e condições de uso

- [Ventura et al. (2023)](https://doi.org/10.5753/wcama.2023.230675) descrevem o RSDD. Os recortes e seus derivados em figuras, slides e páginas usam Sentinel-2. **Contains modified Copernicus Sentinel data 2017**. Consulte o [aviso do Copernicus](https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice).
- A [licença MIT do projeto de origem](https://github.com/demusis/srdesmatamentos/blob/1.0/LICENSE) trata de software e documentação. A [distribuição 1.0](https://github.com/demusis/srdesmatamentos/releases/tag/1.0) não explicita licença separada para o ZIP. A demonstração da raiz inclui os pixels e rótulos dos 238 recortes de teste e os pesos de D. Confirme as condições com os responsáveis antes de redistribuir esse material.
- O [modelo da SBC](artigo/README.md) preserva os arquivos e avisos originais. O [modelo de slides PPGCOMP](apresentacao/modelo.pptx) e os logotipos são institucionais da UFMT. Verifique as condições da instituição antes de reutilizá-los. Fontes tipográficas e bibliotecas seguem os termos de seus fornecedores.
- A aplicação, os pesos e os textos desta entrega não recebem automaticamente a licença dos componentes acima. Veja as [notas de leitura e créditos](docs/referencias.md) e a [bibliografia do artigo](artigo/referencias.bib), incluindo Breiman (2001) e Karasiak et al. (2022).
