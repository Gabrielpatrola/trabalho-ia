# Histórico da execução e das revisões

## Estado da entrega científica de 15/12/2026

O [artigo revisado](output/pdf/artigo.pdf) tem oito páginas, seis figuras, três tabelas e o link público na página 6. Os [detalhes da revisão](docs/revisao_artigo.md) registram as correções. A [aula de 15/12/2026](apresentacao/README.md) tem dez slides de fala e um de referências. As listas bibliográficas diferem em uma leitura. O [relatório técnico](output/pdf/relatorio.pdf) é o complemento anterior, da versão `bbf3513`. A [análise de origens](analises/conferir_origens.py) explora a viabilidade de outro agrupamento sem treinar modelos ou substituir as partições.

Abaixo estão os registros históricos. As [instruções atuais](README.md) usam os arquivos disponíveis no repositório.

## Execução original de 14/12/2026

Estados acompanhados durante a execução: Pendente, Em execução, Concluído e Bloqueado.

| Etapa | Estado final | Evidência e decisão |
|---|---|---|
| Inspeção e aquisição | Concluído | Release 1.0 de 13.252.788 bytes com SHA-256 conferido. |
| Auditoria e partições | Concluído | 1.600 pontos, 1.149 componentes. A imagem preta era intermediária. Sem exclusões e sem mudanças nos pixels. [Auditoria](resultados/auditoria.json) |
| Piloto, A e B | Concluído | Piloto MPS de 5,07 s incluindo inicialização, pesos descartados. Teto de 30 épocas mantido. Recarga B em outro processo com diferença máxima zero. |
| C, D e seleção | Concluído | B superou C na validação. D selecionada na época 29. [Seleção](resultados/selecao.json) salva antes de abrir o teste. |
| Teste final | Concluído | A, B e D, 238 pontos por modelo. [Escores individuais](resultados/teste.csv) e métricas reproduzidas a partir das contagens. |
| Interface e demo | Concluído | Streamlit com inferência em CPU. Quatro capturas no navegador, teste de upload e [demo](docs/demo.md) com exemplos de acerto e erro. |
| Documentação e slides | Concluído | Proposta, relatório, fichas e 10 slides no template PPGCOMP original, com notas de fala. |
| Revisão original | Concluído | Cinco testes passaram. Na retomada, os quatro modelos e o teste foram reutilizados. Inspeção dos PDFs renderizados e conferência do PPTX no LibreOffice. |

A entrega foi preparada localmente. Não havia remoto Git selecionado. O PPTX foi inspecionado por renderização no LibreOffice, sem teste específico no Microsoft PowerPoint. Não há etapa experimental pendente.

## Revisão de 15/12/2026

A [revisão crítica](docs/revisao_critica.md) tomou o commit a1e8cdb como referência, preservou pesos, previsões e métricas e documentou as cenas compartilhadas. A conferência revisada passou com seis testes. A primeira versão do artigo SBC tinha cinco páginas. Os [slides PPGCOMP](apresentacao/RSDD.pptx) e o [roteiro](apresentacao/roteiro.md) foram atualizados. O tempo é estimado, sem ensaio oral cronometrado.

## Adequação à última aula de 15/12

O limite por grupo passou a 15 minutos. A [versão para a aula](apresentacao/RSDD.pptx) preserva os dez slides de fala e prevê 13 min 30 s, incluindo a demonstração. Foram atualizadas as notas, a distribuição do tempo, a explicação do treinamento e os exemplos de dificuldade e solução em cada etapa. O fechamento compara dois recortes de uma mesma cena. O [texto para fala](apresentacao/fala.pdf) usa as notas do PPTX. A conferência do PPTX inclui os intervalos, as tabelas, os marcadores e os 90 valores da curva. O [guia para ensaio](apresentacao/guia.pdf) tem uma página. Nenhum modelo foi retreinado.

O slide 11 acrescenta as cinco referências da edição do artigo disponível na aula, com hiperlinks e texto editável. Os dez slides de fala permanecem iguais. [Referências em slide avulso](apresentacao/Referencias.pptx).

## Artigo ilustrado e demonstração pública

A versão ilustrada anterior (`73ff882`) incluía os três autores informados, oito figuras e três tabelas em oito páginas. Naquela edição, o endereço da [aplicação](https://gabrielpatrola.github.io/trabalho-ia/) ficava na página 7. As previsões, os pesos e as partições da execução original foram preservados.
