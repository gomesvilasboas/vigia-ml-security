# Riscos do Vigia — OWASP Machine Learning Security Top 10

Referência: **OWASP ML Top 10, edição preliminar de 2023**. O projeto ainda é um
rascunho: serve como taxonomia, não como padrão consolidado, e a numeração das
categorias não é ordem de gravidade. As notas abaixo avaliam o sistema fictício
Vigia, e não a gravidade universal de cada categoria.

**Critério:** prioridade = probabilidade (1-3) × impacto (1-3).

- **Probabilidade**, pelo acesso que o ataque exige: 1 = exige acesso interno;
  2 = exige ser parceiro ou manter contas; 3 = basta ser cliente do app.
- **Impacto**, pelo que se perde: 1 = efeito limitado; 2 = prejuízo operacional;
  3 = perda financeira, de privacidade ou de confiança no modelo.

Os cenários A, B e C são os mapeados no ATLAS na Aula 2, em
[../atlas/README.md](../atlas/README.md).

| Categoria | Localização no Vigia | Cenário ATLAS | Prob. | Impacto | Prioridade |
| --- | --- | --- | ---: | ---: | ---: |
| ML05: Model Theft | 6. Serving, API externa com score de três casas | C: AML.T0040, AML.T0135, AML.T0005 | 3 | 3 | 9 |
| ML01: Input Manipulation Attack | 6. Serving, compras pelo app | A: AML.T0043, AML.T0015 | 3 | 2 | 6 |
| ML08: Model Skewing | 3. Treinamento, contestações pelo app | B: AML.T0021, AML.T0020 | 2 | 3 | 6 |
| ML03: Model Inversion Attack | 6. Serving, API externa | AML.T0137 | 2 | 2 | 4 |
| ML04: Membership Inference Attack | 6. Serving, API externa | AML.T0137 | 2 | 2 | 4 |
| ML02: Data Poisoning Attack | 1. Coleta, bureau e histórico de transações | AML.T0020 | 1 | 3 | 3 |
| ML06: AI Supply Chain Attacks | 1, 2 e 5: bureau, hub de modelos, bibliotecas | AML.T0010 | 1 | 3 | 3 |
| ML09: Output Integrity Attack | 7. Consumo, fila de mensagens | — | 1 | 3 | 3 |
| ML10: Model Poisoning | 5. Deploy, repositório de modelos | — | 1 | 3 | 3 |
| ML07: Transfer Learning Attack | 2. Preparação, embeddings do hub público | AML.T0010 | 1 | 2 | 2 |

## Lendo o resultado

As três primeiras são **ML05, ML01 e ML08**. As duas primeiras são exatamente o
que aconteceu no caso Proofpoint, estudado nesta aula: a cópia do modelo e, com
ela, os e-mails que passavam pelo filtro.

Uma única decisão de desenho explica o topo da lista: a API externa devolve o
score com três casas decimais. É ela que põe o ML05 em 9, e a cópia do modelo que
o ML05 permite é o que torna o ML01 mais barato de explorar.

O ML08 fica logo atrás por outro motivo: o canal é legítimo. O fraudador não
precisa invadir nada, basta abrir contestações pelo app e esperar o retreino
semanal. Por isso ele é tratado aqui como deslocamento da distribuição (ML08), e
não como contaminação direta do dataset (ML02), que no Vigia exigiria comprometer
o bureau de crédito ou o histórico de transações.

A lista de prioridades não é a lista do OWASP em ordem: é a lista deste sistema.
