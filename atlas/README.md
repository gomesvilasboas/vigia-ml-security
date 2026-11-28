# Mapa ATLAS do Vigia

Versão consultada: **ATLAS 2026.11**, em 28 de novembro de 2026. As técnicas e as
mitigações citadas aqui foram conferidas nessa versão.

Abra [o ATLAS Navigator](https://mitre-atlas.github.io/atlas-navigator/) e importe
`vigia-atlas-layer.json` como camada local. O JSON é o registro congelado desta
análise; nomes de técnicas mudam entre versões do ATLAS, mas os identificadores não.

## Três cenários de ataque ao Vigia

| Cenário | Etapa do pipeline | Cadeia de técnicas | Mitigações candidatas |
| --- | --- | --- | --- |
| **A. Evasão no serving**: o fraudador ajusta a transação até ela passar | 6. Serving | AML.T0047 → AML.T0043 → AML.T0015 → AML.T0048.000 | AML.M0024, AML.M0015, AML.M0003 |
| **B. Poisoning pelo ciclo de feedback**: contestações falsas viram rótulos | 1. Coleta → 3. Treinamento | AML.T0021 → AML.T0020 | AML.M0019, AML.M0007, AML.M0025 |
| **C. Extração pela API de parceiros**: consultas em massa treinam uma cópia | 6. Serving | AML.T0040 → AML.T0135 → AML.T0005 | AML.M0019, AML.M0024, AML.M0040, AML.M0002, AML.M0004 |

## As técnicas, uma a uma

| ID | Nome no ATLAS 2026.11 | Tática | Cenário |
| --- | --- | --- | --- |
| AML.T0047 | AI-Enabled Product or Service | AI Model Access | A |
| AML.T0043 | Craft Adversarial Data | AI Attack Adaptation | A |
| AML.T0015 | Evade AI Model | Impact | A |
| AML.T0048.000 | External Harms: Financial Harm | Impact | A |
| AML.T0021 | Establish Accounts | Resource Development | B |
| AML.T0020 | Training Data Poisoning | Persistence | B |
| AML.T0040 | AI Model Inference API Access | AI Model Access | C |
| AML.T0135 | Outputs from AI Models | Collection | C |
| AML.T0005 | Replicate AI Model Behavior | AI Attack Adaptation | C |

A técnica AML.T0015 aparece em três táticas no ATLAS: Initial Access, Defense
Evasion e Impact. Aqui ela está em Impact, porque o objetivo do fraudador do
Vigia é a transação aprovada, e não entrar num sistema ou escapar de uma defesa.

O cenário C alimenta o cenário A: com a cópia do modelo, o fraudador passa a
trabalhar em caixa-branca. Essa ligação é retomada na Aula 3, ao priorizar riscos.

As cadeias representam hipóteses didáticas para um sistema fictício; nenhum ataque
foi executado. As mitigações são avaliadas no threat model da Aula 5.
