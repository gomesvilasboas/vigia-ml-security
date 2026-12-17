# Threat model do Vigia

Versão do documento: **1.0**. ATLAS: **2026.11**. OWASP Machine Learning
Security Top 10: **edição preliminar de 2023**. Revisão: 28/11/2026.

## 1. Escopo e ativos

O Vigia é fictício. O escopo executável inclui dados sintéticos, normalização,
treino, avaliação, decisão e persistência. Os ativos são o conjunto de rótulos,
os pesos dos modelos, o normalizador, o manifesto de hashes, as previsões e as
decisões antifraude. API, fila e parceiros existem apenas na descrição da
[arquitetura](../docs/arquitetura-vigia.md).

## 2. Pipeline e fronteiras de confiança

Coleta → preparação → treinamento → validação → deploy → serving → consumo.
O aplicativo, os parceiros da API externa, o bureau, o repositório público de
modelos e a fila de mensagens são origens separadas. Seus dados ou artefatos
cruzariam uma fronteira de confiança antes de serem usados pelo Vigia.

## 3. Cenários de ataque (ATLAS)

Os cenários A, B e C, suas etapas e seus IDs estão na
[camada do ATLAS](../atlas/vigia-atlas-layer.json) e na
[tabela de cenários](../atlas/README.md). A camada congela a análise na versão
2026.11; nenhum ataque completo é implementado neste curso.

## 4. Riscos priorizados (OWASP)

A [tabela OWASP](../owasp/vigia-owasp-ml-top10.md) contém as dez categorias,
suas localizações, notas e prioridades. As prioridades de 6 ou 9 exigem
mitigação proposta nesta análise.

## 5. Checklist aplicado

O [checklist](checklist.md) responde às oito perguntas do pipeline e atribui
responsáveis. Ele é o gabarito aplicado ao Vigia, não um formulário vazio.

## 6. Mitigações

As três prioridades mais altas da tabela OWASP recebem mitigação, responsável e a
família de ataque que as aprofunda, trabalhada em um curso próprio do Nível.

| Risco | Mitigações propostas | ID ATLAS | Responsável | Família de ataque |
| --- | --- | --- | --- | --- |
| ML05 (prioridade 9) | A API externa passa a devolver apenas a faixa de risco (baixo, médio, alto); limite de consultas por parceiro; alerta de volume anômalo. | AML.M0002, AML.M0004, AML.M0024 | Equipe de API | Extração e inferência |
| ML01 (prioridade 6) | Menos peso às features que o fraudador controla; detecção de sondagem (muitas tentativas parecidas); avaliação de robustez do modelo. | AML.M0015, AML.M0003 | Segurança de ML | Evasão |
| ML08 (prioridade 6) | Contestação só vira rótulo depois de análise, ou com peso limitado; limite de contestações por conta; monitorar mudanças na distribuição dos rótulos. | AML.M0007, AML.M0019 | Equipe de dados | Poisoning |

A ementa do Nível registra que o curso seguinte a este é o de poisoning. A numeração dos
demais depende da ordem em que a coordenação publicar os cursos, e por isso a coluna nomeia
a família em vez do número.

A mitigação do ML05 já existe em código: `faixa_de_risco()`, em
[`src/vigia/decisao.py`](../src/vigia/decisao.py), é a saída reduzida que
substituiria o score detalhado na API externa.

Três controles de engenharia atravessam o restante da lista e já estão aplicados
no laboratório: verificação de hash antes de desserializar (ML06, ML10), modelos
salvos apenas com os pesos (ML10) e instalação com origem e versão fixadas (ML06).

## 7. Riscos aceitos

Aceitos nesta versão, com a justificativa e a data de revisão. Aceitar por escrito
é uma decisão; esquecer é um acidente.

| Risco | Justificativa | Data de revisão |
| --- | --- | --- |
| ML03 | Prioridade 4. O curso não usa dados pessoais reais; reavaliar antes de qualquer uso com dados de clientes. | 28/02/2027 |
| ML04 | Prioridade 4. Mesma razão do ML03; o impacto sob a LGPD muda assim que houver dados reais. | 28/02/2027 |
| ML02 | Prioridade 3. Exige comprometer o bureau ou o histórico de transações, o que pede acesso que o fraudador comum não tem. | 28/02/2027 |
| ML06 | Prioridade 3. Tratado pelos controles de engenharia da seção 6, não por uma mitigação específica de ML. | 28/02/2027 |
| ML09 | Prioridade 3. Depende de acesso interno à fila; coberto por autenticação entre serviços. | 28/02/2027 |
| ML10 | Prioridade 3. Depende de acesso de escrita ao repositório de modelos; coberto pela verificação de hash. | 28/02/2027 |
| ML07 | Prioridade 2. O modelo pré-treinado entra apenas como embeddings de comerciantes, sem fine-tuning neste curso. | 28/02/2027 |

## 8. Próximos passos

Os Cursos 2, 3 e 4 aprofundam poisoning, evasão, extração e inferência,
respectivamente, cada um partindo da branch deixada pelo anterior e usando o
classificador da Aula 4 como alvo. Antes da gravação, revisar as versões
declaradas dos frameworks e repetir as verificações do laboratório.

Resumo de consistência: dez riscos OWASP; três com mitigação proposta; sete
aceitos com justificativa e data de revisão; os três cenários ATLAS aparecem na
tabela OWASP; todas as prioridades de 6 ou mais têm mitigação.
