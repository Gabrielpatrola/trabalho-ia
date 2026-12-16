# Demonstração de 1 minuto

**CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2**

[Demonstração pública](https://gabrielpatrola.github.io/trabalho-ia/) · QR para a mesma página em [PNG](../figuras/QR-RSDD.png) e [SVG](../figuras/QR-RSDD.svg).

O roteiro da aula usa o Streamlit local. Após a [instalação e a aquisição](../README.md), inicie o servidor na raiz do projeto e abra `http://127.0.0.1:8501` no próprio computador. O link do slide 9 no [roteiro simplificado](../output/pdf/roteiro-simplificado.pdf) abre esse servidor local.

```bash
python -m streamlit run app.py
```

Selecione **Teste** e **Caso 01** e deixe **Revelar referência** desligado. A cada seleção, a aplicação executa a CNN D com os pesos escolhidos pelo F1 macro de validação.

## Roteiro do slide 9

Comece aos **11 minutos**. O primeiro minuto serve para a demonstração. Reserve mais 15 segundos para voltar ao slide 10.

| Tempo na demonstração | Ação e fala sugerida |
|---|---|
| 0 a 15 s | Mostre o **Caso 01**. “A imagem pequena tem 20 por 20 pixels. A ampliação só facilita a leitura.” |
| 15 a 30 s | Ative **Revelar referência**. “A CNN indicou Conservada com escore 0,8794. A referência confirma o acerto.” |
| 30 a 50 s | Mantenha a referência visível e selecione o **Caso 03**. “A CNN indicou Desmatada com escore 0,8057. O RSDD indica Conservada. É um falso positivo.” |
| 50 a 60 s | Aponte **Enviar PNG**. “O leitor convertia imagens de 16 bits sem avisar. Agora a aplicação confere o cabeçalho e só aceita 8 bits por canal.” |
| 60 a 75 s | Volte à apresentação. Comece o slide 10 aos **12 min 15 s**. |

Se já tiverem passado 12 minutos ao chegar ao slide 9, use a captura do Caso 03 do próprio slide. Em 20 segundos, explique o falso positivo e diga que o escore não representa uma probabilidade calibrada de acerto. Passe ao slide 10.

## Se a demonstração ao vivo falhar

Use a captura do slide 9. As outras imagens abaixo ficam disponíveis para perguntas. A interface calcula os dois escores e os exibe com quatro casas decimais. Os valores abaixo conferem com [teste.csv](../resultados/teste.csv).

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
