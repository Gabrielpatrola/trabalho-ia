# Como reproduzir o experimento

Siga a [instalação](../README.md#como-experimentar) até `python aquisicao.py`. Execute os comandos deste guia na raiz do projeto com o ambiente Python ativo. O servidor do Streamlit pode ficar desligado.

No Windows, crie o ambiente com `py -3.12 -m venv .venv` e ative-o no PowerShell com `.venv\Scripts\Activate.ps1`. A partir de `python -m pip install -r requirements.txt`, os comandos Python são os mesmos.

## Conferir os resultados publicados

Comece com uma imagem. O primeiro comando verifica a integridade dos modelos e compara uma inferência com o CSV. O segundo mostra a previsão da aplicação para o ponto 40.

```bash
python pipeline.py --rapido
python inferencia.py dados/brutos/Snaps/00040-04-09-2017.png
```

A classe esperada é **Desmatada**, com escore de aproximadamente 0,9086. Para conferir o conjunto inteiro, execute as etapas que interessam à sua análise.

| O que conferir | Comando |
|---|---|
| Seleção da última data e divisão dos pontos | `python preparacao.py --conferir` |
| Integridade da extração e origens comuns ao treino e ao teste | `python auditoria.py --conferir` |
| Classes, escores e métricas recalculados em CPU | `python scripts/conferir_entrega.py` |
| Erros por ponto e viabilidade de outra divisão | `python scripts/conferir_origens.py` |
| Interface do Streamlit e envio de PNG | `python -m pytest -q tests/test_app.py` |

O [verificador independente](../scripts/conferir_entrega.py) lê os pixels do ZIP, reconstrói os grupos de vizinhança e calcula as previsões diretamente com os pesos. São 972 decisões na validação e 714 no teste. Ele confirma o hash de `A.joblib` antes de carregá-lo. Use apenas arquivos joblib de procedência confiável e mantenha as verificações do Python ativas, sem `-O`.

Para investigar uma divergência, compare primeiro o [manifesto](../dados/manifesto.csv) e a [configuração](../config.json) com os hashes em [selecao.json](../resultados/selecao.json). Os [testes do experimento](../tests/test_experimento.py) verificam também as transformações dos pixels e as métricas por classe.

## Treinar de novo

```bash
python pipeline.py --nova-execucao
```

O [pipeline](../pipeline.py) cria uma pasta em `reproducoes/` e imprime o caminho no terminal. A nova execução usa uma cópia do código e da configuração. Se o ZIP já estiver disponível, o pipeline também o copia. Os pesos e as previsões da publicação ficam nos diretórios originais.

Para mudar um hiperparâmetro, trabalhe em uma cópia separada do projeto. Alterar o `config.json` da execução publicada invalida os hashes que ligam os modelos às previsões.

O [treino original](../resultados/ambiente.json) usou Python 3.12.16 em um Mac com chip M3 Pro, com MPS para as CNNs e CPU para a floresta. O código também aceita CUDA e CPU. Em Linux ou macOS, `RSDD_DEVICE=cpu python pipeline.py --nova-execucao` força o uso da CPU. Mesmo com a semente 42, os pesos podem variar entre plataformas.

## Onde está o código

- [Aquisição](../aquisicao.py), [preparação](../preparacao.py) e [auditoria](../auditoria.py) ligam os arquivos da base aos pontos do manifesto.
- [Redes e atributos de cor](../redes.py), [treino](../treino.py) e [avaliação](../avaliacao.py) definem a comparação entre os quatro [modelos](../modelos/).
- A [aplicação](../app.py) usa o mesmo código de [inferência](../inferencia.py) da avaliação. A [versão web](../pages/) implementa as operações da CNN em JavaScript.
- O diretório [resultados](../resultados/) reúne as previsões e os históricos. O [gerador de gráficos](../graficos.py) lê os CSVs e salva as imagens em [figuras](../figuras/). Os [scripts auxiliares](../scripts/) incluem as conferências independentes e a geração dos materiais.

## Gerar os materiais

Os PDFs e o PowerPoint já estão disponíveis no [README](../README.md). Os comandos de geração podem substituir arquivos. Para comparar versões, use uma cópia separada do projeto.

- **Artigo.** Execute `bash artigo/compilar.sh` com Bash e Tectonic. Os [fontes](../artigo/) incluem as tabelas e figuras. Com Poppler, `python scripts/validar_artigo.py` confere o PDF existente. Acrescente `--compilar` para comparar as páginas de duas compilações isoladas com o original. Para gerar o ZIP de fontes, use `python scripts/empacotar_artigo.py`.
- **Proposta.** Execute `python scripts/gerar_proposta.py` com ReportLab e Matplotlib, incluídos nas dependências Python. Consulte também a [proposta em texto](proposta.md).
- **Slides.** Para verificar o gráfico, basta `python apresentacao/conferir.py --grafico`. A [geração do PowerPoint](../apresentacao/) requer o ambiente de autoria com Node.js, Artifact Tool, Sharp, validadores, LibreOffice, Poppler e Times New Roman.
- **Aplicação.** Para gerar uma [cópia offline](../pages/), execute `python pages/gerar.py`. Tanto `python pages/testar.py` quanto `python scripts/capturar_app.py` precisam de Chrome ou Chromium do Playwright. Para instalar o Chromium, use `python -m playwright install chromium`.

A [revisão do artigo](revisao_artigo.md) explica as escolhas metodológicas. As [referências](referencias.md) identificam a origem dos dados e dos materiais de terceiros.
