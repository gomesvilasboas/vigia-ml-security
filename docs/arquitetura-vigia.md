# Arquitetura do Vigia

O Vigia é um sistema antifraude **fictício**, criado para estudar segurança de ML.
Este repositório implementa somente o núcleo de geração de dados, treino, avaliação,
decisão e persistência dos modelos. Aplicativo, APIs, fila e parceiros são elementos
da arquitetura descrita, sem serviços executáveis neste projeto.

## Pipeline

| Etapa | Papel |
| --- | --- |
| Coleta | Receber transações do aplicativo, sinais dos parceiros e score do bureau. |
| Preparação | Validar atributos e normalizar as entradas. |
| Treinamento | Ajustar os classificadores com transações rotuladas. |
| Validação | Medir precisão, recall e F1 da classe fraude. |
| Deploy | Publicar artefatos de modelo e normalizador após conferir integridade. |
| Serving | Calcular score, decidir e responder ao solicitante. |
| Consumo | Usar a decisão em aprovação, revisão manual ou bloqueio. |

## Fronteiras de confiança

- **Aplicativo → Vigia:** dados da transação chegam de um cliente controlado externamente.
- **Parceiros da API externa → Vigia:** atributos complementares têm outra origem e
  exigem validação antes de integrar o conjunto de treino ou a inferência.
- **Bureau → Vigia:** o score de crédito vem de uma organização separada.
- **Repositório público de modelos → pipeline de treino:** um modelo pré-treinado de
  terceiros seria um artefato de supply chain e não deve ser carregado sem confiança.
- **Fila de mensagens → rotulagem:** contestações e decisões humanas podem retornar
  como rótulos, criando uma entrada indireta no treino.

## Decisões intencionais para análise de ameaça

1. A API externa inicialmente expõe o score detalhado com três casas decimais.
2. Contestações podem virar rótulos de treino.
3. O desenho considera um modelo pré-treinado de terceiros.

Essas três escolhas pertencem ao cenário didático. A API, a fila e o carregamento de
modelos de terceiros não são implementados neste repositório.
