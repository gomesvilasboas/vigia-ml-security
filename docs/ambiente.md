# Ambiente do laboratório Vigia

## Decisões

- **Python:** 3.12. O Python 3.14 do sistema não é usado para este laboratório.
- **Ambiente:** `venv` e conda são aceitos, e os scripts de instalação funcionam
  igual nos dois. O passo a passo de cada um está na seção "Criando o ambiente"
  abaixo. O desenvolvimento usou conda em `./.conda`; a especificação pedia `venv`.
- **Execução:** o laboratório atende aos dois cenários, CPU e GPU. O dispositivo
  vem de `VIGIA_DISPOSITIVO`, que aceita `auto` (padrão), `cuda` e `cpu`. Em
  `auto`, a GPU é usada quando existe e a CPU nos demais casos, de modo que o
  aluno sem placa roda tudo sem configurar nada. Comparações bit a bit valem no
  mesmo hardware e na mesma pilha de software, não entre CPU e GPU.
- **Instalação:** PyTorch sempre pelo índice oficial do projeto, com o índice de
  CPU ou o de CUDA 13.4 conforme a máquina; os demais pacotes pelo PyPI. Os dois
  comandos ficam separados para preservar a origem dos pacotes. A versão fixada
  não traz sufixo de build, então o mesmo `requirements-torch.txt` serve aos dois
  índices.
- **NumPy:** linha 1.26, explicitamente fixada para reduzir incompatibilidades com
  ART e Foolbox. A combinação foi exercitada nos testes locais.

## Criando o ambiente: venv ou conda

O laboratório aceita as duas formas de isolar o Python, e os scripts de
instalação funcionam igual nas duas. Escolha uma e siga até o fim; misturar as
duas na mesma pasta costuma terminar em pacotes instalados no lugar errado.

**Qual escolher.** Se você já tem Python 3.12 na máquina, o `venv` é o caminho
mais curto: vem com o próprio Python e não exige instalar nada antes. Se você
não tem o 3.12, ou já usa conda no seu dia a dia, o conda resolve a versão do
interpretador junto com o ambiente.

### Caminho 1: venv

O `venv` usa o Python que já está instalado, então a versão precisa ser a 3.12.
Confira com `python3.12 --version`.

Linux e macOS:

```bash
python3.12 -m venv .venv          # cria o ambiente na pasta .venv
source .venv/bin/activate         # ativa; o prompt passa a mostrar (.venv)
bash scripts/setup.sh             # instala tudo
```

Windows, no PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
.\scripts\setup.ps1
```

Se o PowerShell recusar o script de ativação, a política de execução está
restrita. Libere para a sessão atual com
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` e ative de novo.

Para sair do ambiente, use `deactivate`. Para recomeçar do zero, apague a pasta
`.venv` e repita os três comandos.

### Caminho 2: conda

O conda instala o próprio interpretador, então não é preciso ter o Python 3.12
antes. O ambiente fica dentro do repositório, em `./.conda`, e não é versionado.

Linux e macOS:

```bash
conda create -p ./.conda python=3.12    # cria o ambiente na pasta .conda
conda activate ./.conda                 # ativa
bash scripts/setup.sh                   # instala tudo
```

Windows, no PowerShell:

```powershell
conda create -p .\.conda python=3.12
conda activate .\.conda
.\scripts\setup.ps1
```

Para sair do ambiente, use `conda deactivate`. Para recomeçar do zero, use
`conda env remove -p ./.conda` e repita os três comandos.

Os pacotes são instalados com `pip` nos dois caminhos, inclusive no conda: o
laboratório fixa versões em `requirements-torch.txt` e `requirements.txt`, e
misturar `conda install` com `pip install` nas mesmas bibliotecas costuma
produzir versões difíceis de auditar.

### Conferindo o ambiente

Com o ambiente ativo, em qualquer um dos dois caminhos:

```bash
python scripts/verificar_ambiente.py
```

A saída mostra a versão de cada pacote, o dispositivo escolhido e termina em
`AMBIENTE OK` ou `AMBIENTE COM PROBLEMAS`, com a lista do que divergiu.

Se o comando `python` apontar para outro interpretador, o ambiente não está
ativo: confira com `python -c "import sys; print(sys.executable)"`, que deve
responder um caminho dentro de `.venv` ou de `.conda`.

No VS Code, escolha o interpretador do ambiente em **Python: Select
Interpreter** e o mesmo ambiente no seletor de kernel dos notebooks.

## Versões instaladas

| Pacote | Versão | Motivo |
| --- | --- | --- |
| Python | 3.12 | Linha definida para o laboratório. |
| torch | 2.15.0 | Wheel de CPU ou de CUDA 13.4, conforme o índice escolhido. |
| scikit-learn | 1.5.2 | Versão estável com suporte a Python 3.12. |
| pandas | 2.2.3 | DataFrame didático para a geração sintética. |
| numpy | 1.26.4 | Evita transição de ABI para NumPy 2. |
| matplotlib | 3.9.4 | Gráficos do notebook. |
| jupyterlab | 4.3.5 | Execução local dos notebooks. |
| ipywidgets | 8.1.9 | Barra de progresso do `tqdm` dentro do kernel. |
| adversarial-robustness-toolbox | 1.20.1 | Integração ART. |
| foolbox | 3.3.4 | Última versão consultada: março de 2024. |
| pytest | 8.3.4 | Testes automatizados. |

Cada pacote acima tem uso no laboratório: PyTorch e scikit-learn são os modelos;
NumPy e pandas são os dados; matplotlib e JupyterLab são o notebook; ART e
Foolbox são as integrações; pytest é a validação. O `requirements.lock` registra
também as versões transitivas instaladas no ambiente conda do projeto.

O `ipywidgets` é a única linha que não é usada diretamente por nenhum módulo do
pacote. Ele entrou em 16 de dezembro de 2026 porque a ART importa `tqdm.auto`,
e esse módulo detecta que está em um kernel Jupyter e procura o widget de barra
de progresso. Sem o `ipywidgets`, o primeiro `from vigia import` de cada
notebook imprime um `TqdmWarning` pedindo para atualizar o Jupyter, o que no
vídeo parece um erro de instalação logo depois de a aula afirmar que o ambiente
está conferido. Com ele, o aviso não aparece. A alternativa seria silenciar o
aviso em código, o que esconderia um sintoma em vez de resolver a causa.

## Registro de validação

Em 28/11/2026, o ambiente conda `./.conda` foi instalado em Linux com Python
3.12.16 e as versões da tabela. O usuário obteve `AMBIENTE OK` em CUDA,
**21 testes aprovados, 2 pulados em 3,59 s** (antes dos testes de dispositivo), e treinou os modelos em `cuda:0`.
Neste processo de automação, a GPU não é exposta; a mesma suíte passou em
CPU com `VIGIA_DISPOSITIVO=cpu` em **2,15 s**.
Os dois pulos ocorreram na Aula 4, antes da inclusão do threat model: são os
testes dos artefatos da Aula 5.

O treino completo em CPU foi executado duas vezes com 20.000 transações:
**3,20 s** e **3,15 s**. O manifesto `hashes.json` foi idêntico nas duas
execuções. As métricas da classe fraude foram:

| Modelo | Precisão | Recall | F1 |
| --- | ---: | ---: | ---: |
| Regressão logística | 0,156 | 0,807 | 0,262 |
| Rede PyTorch | 0,457 | 0,650 | 0,537 |

No treino CUDA informado pelo usuário, a rede obteve precisão **0,384**,
recall **0,686** e F1 **0,492**. Dois treinos CUDA sucessivos produziram o
mesmo `hashes.json` e os mesmos hashes dos três artefatos. Os modelos foram
salvos em `models/` e passaram na verificação de integridade e no carregamento
em CPU. O notebook `45_classificador.ipynb` foi
executado por completo em uma cópia temporária do projeto, em CPU, sem alterar
os modelos versionados; a conferência final das previsões passou.
Em seguida, o notebook `45_classificador.ipynb` foi executado em cópia temporária com
`VIGIA_DISPOSITIVO=cuda`. O `nbconvert` concluiu a execução e a conferência
das saídas encontrou `Dispositivo: cuda` e `Previsões idênticas.`:
`NOTEBOOK GPU OK`.

O teste reduzido da rede usa `peso_fraude=30`: com 2.000 amostras e cinco
épocas, o peso padrão 10 não produziu nenhuma previsão positiva. O treino
completo preserva o padrão 10. A execução do CI hospedado está
registrada na seção de revalidação de 14 de dezembro de 2026.

O usuário informou `NVIDIA-SMI 615.71.09` e CUDA UMD 13.4 no terminal local.
O [PyTorch estável 2.15.0](https://docs.pytorch.org/get-started/) oferece CUDA 13.4,
e o [índice oficial](https://download.pytorch.org/whl/torch/) lista wheel
`2.15.0+cu134` para Python 3.12. Neste processo de automação,
`nvidia-smi` e `torch.cuda.is_available()` não enxergam o dispositivo; o
caminho CUDA é testado no terminal do usuário.
O treino fixa sementes, configura cuBLAS e exige algoritmos determinísticos,
conforme a [documentação do PyTorch](https://docs.pytorch.org/docs/main/generated/torch.use_deterministic_algorithms.html).

Foi feita uma conferência documental no
[ATLAS 2026.10](https://raw.githubusercontent.com/mitre-atlas/atlas-data/main/dist/v6/ATLAS-2026.10.yaml):
os IDs AML.T0005, AML.T0015, AML.T0020, AML.T0042 e as mitigações citadas
na camada existem nessa versão. A leitura do
[código da ART 1.20.1](https://raw.githubusercontent.com/Trusted-AI/adversarial-robustness-toolbox/1.20.1/art/estimators/classification/scikitlearn.py)
mostra que `SklearnClassifier` seleciona o wrapper específico de `LogisticRegression`.
O teste executável de `FastGradientMethod` passou: em 14 fraudes do conjunto
reduzido, as taxas de detecção foram 0,714 antes e 0,500 depois da perturbação.

O campo `gerado_em` de `hashes.json` usa uma marca estável da versão didática,
de modo que a repetição do treino produza um manifesto idêntico. Ele não é o
horário real da execução.

## Adequação a CPU e GPU (28/11/2026)

O laboratório passou a atender aos dois cenários, a pedido da coordenação do
curso. O que mudou:

- `dispositivo_torch()` passou a aceitar `auto`, que é o padrão: usa GPU quando
  há uma e CPU nos demais casos. Antes o padrão era `cuda`, e a máquina sem placa
  parava no primeiro treino.
- `estimador_art_torch()` passou a informar o dispositivo à ART. Sem isso, a ART
  usava a GPU mesmo com a rede em CPU, e o ataque falhava com tensores em
  dispositivos diferentes numa máquina que tem placa e foi configurada para CPU.
- `requirements-torch.txt` deixou de fixar o sufixo de build. `scripts/setup.sh`
  e `scripts/setup.ps1` escolhem o índice de CPU ou o de CUDA conforme a máquina,
  e aceitam `cpu` ou `cuda` como argumento.
- `scripts/setup.ps1` foi criado; antes o Windows não tinha caminho de instalação.
- `scripts/verificar_ambiente.py` passou a comparar a versão do PyTorch sem o
  sufixo de build, de modo que as duas instalações são aceitas.
- O CI roda em Linux e em Windows, com `venv`, sempre em CPU. A conferência do
  `requirements.lock` por `git diff` foi retirada: `pip freeze` varia com o
  sistema operacional do runner.
- `tests/test_integracao.py` ganhou um teste parametrizado que roda a integração
  em CPU e em GPU; o caso de GPU é pulado onde não houver placa.
- Os modelos versionados foram retreinados em CPU, que é o resultado que qualquer
  máquina reproduz.

Validação em 28/11/2026, em Linux com Python 3.12.16 e GPU NVIDIA RTX 5050:

| Cenário | Resultado |
| --- | --- |
| `pytest` com GPU disponível (padrão `auto`) | 24 aprovados, 2 pulados |
| `pytest` com `VIGIA_DISPOSITIVO=cpu` na mesma máquina | 24 aprovados, 2 pulados |
| `pytest` com `VIGIA_DISPOSITIVO=cuda` | 24 aprovados, 2 pulados |
| `pytest` com a GPU oculta, simulando aluno sem placa | 23 aprovados, 3 pulados |
| `pytest` nesta branch, com os artefatos da Aula 5 | 26 aprovados com GPU; 25 aprovados e 1 pulado sem placa |
| `verificar_ambiente.py` nos quatro casos | `AMBIENTE OK` |
| `treinar.py` em CPU e em GPU | conclui nos dois; hashes iguais entre execuções no mesmo dispositivo |

Os hashes dos modelos versionados, treinados em CPU:

| Artefato | SHA-256 |
| --- | --- |
| vigia_logreg.joblib | aa10643532f06c112302e896a4c2f696df36c9ac4c1dcc4f90edb39765d7a33f |
| vigia_scaler.joblib | af836d945e8f49f1fb56f3b2800a24186f5f98cb30683c8ce88b4c6a53775741 |
| vigia_rede.pt | d0f360c1034e2731fa1002737a39bad7505dd560d628269c9f022bb3a2007b6f |

A regressão logística tem o mesmo hash em CPU e em GPU; a rede, não, porque os
dois caminhos de cálculo somam em ordens diferentes.

## Revalidação em 14 de dezembro de 2026 (Fedora)

O projeto mudou de máquina e de sistema operacional depois do registro de 28/11, e
o ambiente conda anterior ficou inutilizável: os shebangs apontavam para o caminho
antigo. Esta seção registra o que foi medido na máquina atual, com o ambiente
recriado do zero.

**Sistema e ambiente.** Linux Fedora, kernel 7.3.8-300.fc45. Não há Python 3.12 no
sistema (o interpretador do sistema é o 3.15.2), então o ambiente conda foi recriado
com `conda create -p ./.conda python=3.12` e `bash scripts/setup.sh`, que detectou a
GPU e escolheu o índice de CUDA sem argumento. Resultado: Python 3.12.16,
`torch 2.15.0+cu134`, GPU NVIDIA GeForce RTX 5050 Laptop com driver 620.85.02, CUDA
13.4 no PyTorch, e `AMBIENTE OK` em `verificar_ambiente.py`, com as nove
dependências fixadas conferindo com `requirements.txt`. Isso exercita os riscos R1
(NumPy 1.26.4 com ART 1.20.1 e Foolbox 3.3.4), R3 (Foolbox com torch 2.15.0) e R5
(Python 3.12 dedicado).

**Testes.** 26 aprovados, nenhum pulado, nos três modos de dispositivo:

| Execução | Resultado | Tempo |
| --- | --- | ---: |
| `pytest`, padrão `auto`, com GPU | 26 aprovados | 4,88 s |
| `VIGIA_DISPOSITIVO=cpu pytest` | 26 aprovados | 5,69 s |
| `VIGIA_DISPOSITIVO=cuda pytest` | 26 aprovados | 4,94 s |

**Treino.** `scripts/treinar.py` em CPU, duas execuções seguidas: 3,56 s e 3,43 s,
código de saída 0, `hashes.json` idêntico entre as duas e idêntico à tabela de
hashes desta mesma página. Os artefatos versionados continuam reproduzíveis bit a
bit depois da troca de hardware e de sistema operacional. Em GPU a rede diverge,
como já registrado, e fica em `e02128141043e594…`.

Métricas da classe fraude medidas nesta máquina, em CPU:

| Modelo | Precisão | Recall | F1 |
| --- | ---: | ---: | ---: |
| Regressão logística | 0,156 | 0,807 | 0,262 |
| Rede PyTorch | 0,457 | 0,650 | 0,537 |

São as mesmas da validação de 28/11. A verificação R2 também passou: o
`FastGradientMethod` sobre o `SklearnClassifier` levou a taxa de detecção de 0,807
para 0,407, e sobre a rede, de 0,650 para 0,329.

**Notebooks.** Os notebooks versionados desta branch foram executados do começo ao
fim com `jupyter nbconvert --to notebook --execute`, em GPU e com
`VIGIA_DISPOSITIVO=cpu`, sem erro e sem alterar os notebooks do repositório. Em CPU,
o notebook do laboratório regrava `models/` com conteúdo idêntico ao versionado, de
modo que `git status` fica limpo depois da execução; em GPU a rede muda de hash, e
por isso a execução em GPU pede uma cópia temporária do projeto.

**Integração contínua.** O workflow rodou no GitHub Actions em 14/12/2026 nas duas
branches de laboratório, com sucesso em `ubuntu-latest` e em `windows-latest`, entre
1,5 min e 2,3 min por job. Duas mudanças entraram nesse dia:

- o workflow passou a executar os notebooks depois dos testes, em CPU, com as cópias
  executadas indo para fora da área de trabalho;
- o `scripts/setup.ps1` foi corrigido: o bloco `param(...)` estava depois de uma
  instrução, e o PowerShell exige que ele seja a primeira instrução do script. Antes
  disso o job de Windows falhava no primeiro passo, e nenhuma instalação em Windows
  jamais havia funcionado. O defeito só apareceu porque o CI passou a ser exercitado.

Uma ressalva sobre o próprio CI: neste repositório as execuções disparadas por
`push` não estão sendo criadas pelo GitHub, por motivo externo ao código. As
validações acima foram disparadas por `workflow_dispatch`.

**Conferência dos IDs do ATLAS (critério 13.6).** Em 14/12/2026 o arquivo
`dist/v6/ATLAS-2026.11.yaml` do repositório `mitre-atlas/atlas-data` foi baixado
(1.277.908 bytes; `collection.version: '2026.11'`, `modified-date: '2026-11-27'`) e os
24 identificadores citados em `atlas/`, `owasp/` e `threat-model/` foram conferidos um a
um contra o texto do arquivo, com o nome oficial de cada um. Todos existem na versão
declarada pelos artefatos, e nenhum está ausente:

- Técnicas: AML.T0005 (Replicate AI Model Behavior), AML.T0010 (Supply Chain
  Compromise), AML.T0015 (Evade AI Model), AML.T0020 (Training Data Poisoning),
  AML.T0021 (Establish Accounts), AML.T0040 (AI Model Inference API Access),
  AML.T0042 (Verify Attack), AML.T0043 (Craft Adversarial Data), AML.T0047 (AI-Enabled
  Product or Service), AML.T0048.000 (Financial Harm), AML.T0135 (Outputs from AI
  Models) e AML.T0137 (Training Data Information from AI Models).
- Mitigações: AML.M0002, M0003, M0004, M0007, M0008, M0014, M0015, M0019, M0023,
  M0024, M0025 e M0040, todas com o nome conferido.

Os nomes exibidos na tabela de `atlas/README.md` batem com os oficiais. A única
diferença de forma é `AML.T0048.000`, que a tabela nomeia como "External Harms:
Financial Harm", juntando o nome da técnica-mãe ao da subtécnica; no arquivo do ATLAS a
subtécnica se chama apenas "Financial Harm".

**`requirements.lock`.** O lock versionado é o da máquina anterior. Regenerado aqui,
ele difere em 15 pacotes transitivos — entre eles `nbconvert`, `jupyter_server`,
`idna` e `platformdirs`, e o `bleach` deixa de aparecer. Nenhuma das nove
dependências fixadas mudou de versão. O lock foi regravado nesta máquina em
16/12, junto com a entrada do `ipywidgets`, e desde então corresponde ao ambiente
testado aqui.

## Verificação dos critérios de aceite (14 de dezembro de 2026)

Entregável 4 da seção 17 da especificação. Cada linha diz o que foi verificado e como.
Os itens marcados como pendentes dependem de decisão, não de execução.

### 13.1 Por branch

| Critério | Situação |
| --- | --- |
| As cinco branches existem, cada uma inaugurada pelo commit da seção 5 | Verificado em 14/12: a história foi consolidada em uma linha reta, com um commit por aula e as mensagens da seção 5. A regra de correção mudou na versão 1.3 da especificação, em 16/12: correção posterior entra como commit novo, e a branch seguinte recebe `git merge` da anterior. |
| Cada branch contém os arquivos previstos, sem arquivo de aula posterior | Verificado por listagem das cinco branches. A divergência sobre as Aulas 2 e 3 foi resolvida em 14/12: as cinco branches ficam, e os `README.md` registram que as branches das aulas teóricas guardam o resultado da análise como material de estudo, não um passo digitado em vídeo. |
| O `README.md` de cada branch indica a aula e o comando para a próxima | Verificado nas cinco branches, com a cadeia `main` → `aula-2-atlas` → `aula-3-owasp` → `aula-4-ambiente` → `aula-5-threat-model`. |

### 13.2 Ambiente

| Critério | Situação |
| --- | --- |
| `bash scripts/setup.sh` funciona em máquina limpa, Linux com GPU NVIDIA | Verificado em 14/12, ambiente recriado do zero. |
| Nenhum arquivo contém `--extra-index-url` nem `--trusted-host` | Verificado por busca em toda a árvore. |
| `requirements.lock` corresponde ao ambiente testado | Verificado: regerado por `setup.sh` nesta máquina e versionado em 14/12. |
| `verificar_ambiente.py` imprime `AMBIENTE OK` | Verificado em CPU e em GPU. |

### 13.3 Código

| Critério | Situação |
| --- | --- |
| `treinar.py` roda do zero e termina com código 0 | Verificado, 3,56 s e 3,43 s em CPU. |
| Duas execuções produzem `hashes.json` idêntico | Verificado, e idêntico também ao manifesto versionado. |
| `pytest` passa inteiro em menos de dois minutos | Verificado: 26 aprovados em 4,88 s. |
| Nenhuma função do pacote imprime na saída padrão | Verificado por busca em `src/`. |
| Sem `os.system`, `subprocess`, `eval(` ou `exec(` em `src/` e `scripts/` | Verificado por busca. |

### 13.4 Integração com as ferramentas

| Critério | Situação |
| --- | --- |
| O modelo scikit-learn funciona como estimator da ART | Verificado. |
| A rede PyTorch funciona na ART e no Foolbox | Verificado nos dois dispositivos. |
| Passar o modelo scikit-learn ao Foolbox levanta `TypeError` didático | Verificado. |
| `verificar_integracao` devolve as taxas antes e depois | Verificado: 0,807 para 0,407 no scikit-learn e 0,650 para 0,329 na rede. |

### 13.5 Persistência

| Critério | Situação |
| --- | --- |
| A rede é salva como `state_dict` e carregada com `weights_only=True` | Verificado. |
| Adulterar um byte de qualquer artefato faz a verificação falhar | Verificado nos três artefatos. |
| `carregar_sklearn` confere o hash antes de desserializar | Verificado. |

### 13.6 Artefatos

| Critério | Situação |
| --- | --- |
| `test_artefatos.py` passa nesta branch | Verificado. |
| Todo ID do ATLAS citado existe na versão declarada | Verificado em 14/12 contra o ATLAS 2026.11, que é a versão declarada pelos artefatos: os 24 identificadores citados conferem, com o nome oficial de cada um. A conferência anterior, de 28/11, usava a 2026.10. |
| Os notebooks estão versionados sem saídas | Verificado, e conferido pelo CI a cada execução. |

### 13.7 Didático

| Critério | Situação |
| --- | --- |
| Todo arquivo que aparece em vídeo cabe na tela sem rolagem horizontal | Verificado nos `.py` (nenhuma linha acima de 100 caracteres). Markdown e notebooks dependem de revisão com o editor na resolução da gravação. |
| Nenhum código exibido depende de conhecimento não apresentado | **Pendente.** Revisão editorial, não automatizável. |

## Revalidação em 16 de dezembro de 2026

Depois da gravação da Aula 4, o `ipywidgets` entrou no `requirements.txt` e o
`requirements.lock` foi regravado. O que foi verificado neste dia, na mesma máquina
Fedora com RTX 5050 Laptop e CUDA 13.4:

| Verificação | Resultado |
| --- | --- |
| `python scripts/verificar_ambiente.py` | `AMBIENTE OK`, e o verificador já cobre o `ipywidgets`, porque lê os arquivos de requisitos em vez de trazer a lista no código. |
| `requirements.lock` corresponde ao ambiente testado | Regravado com `python -m pip freeze`, como faz o `setup.sh`. O diff tem três linhas somadas, `ipywidgets`, `jupyterlab_widgets` e `widgetsnbextension`, e nenhuma linha alterada. |
| Conferência do laboratório 4.1 | Dez pacotes pedidos, 144 no lock, `OK` em todos, nenhum `AUSENTE` nem `DIVERGE`. |
| `TqdmWarning` do primeiro `from vigia import` | Reproduzido antes da mudança em um kernel, com `tqdm/auto.py:21: IProgress not found`; ausente depois, na execução completa do `41_ambiente.ipynb`. |
| `pytest` com `VIGIA_DISPOSITIVO=cpu` | Passa nas duas branches com código: 30 testes na `aula-4-ambiente`, dois pulados por ausência de GPU no processo, e 40 na `aula-5-threat-model`. |
| Execução dos notebooks | Os nove executam por completo com `jupyter nbconvert --execute`, e `git status` depois acusa apenas os próprios notebooks, sem regravar `models/`. |
| Notebooks versionados sem saídas | Verificado nos nove: nenhuma célula de código com `outputs` ou `execution_count`. |

Os artefatos de `models/` não foram regerados neste dia: `test_artefatos.py` confere os
três arquivos versionados contra o `hashes.json`, e passa.

## Execução local

Crie e ative o ambiente pela seção "Criando o ambiente: venv ou conda" acima.
Com ele ativo, a sequência completa do laboratório é a mesma nos dois caminhos:

```bash
python scripts/verificar_ambiente.py
pytest
python scripts/treinar.py
```

Para executar o laboratório do notebook `45_classificador.ipynb` sem alterar os modelos
versionados, crie uma cópia temporária do código, do notebook e do módulo de figuras
que ele importa na célula de setup. O exemplo força a GPU; troque por
`VIGIA_DISPOSITIVO=cpu`, ou omita a variável para deixar a escolha automática:

```bash
laboratorio_tmp=$(mktemp -d)
mkdir -p "$laboratorio_tmp/notebooks"
cp -R src "$laboratorio_tmp/src"
cp notebooks/45_classificador.ipynb notebooks/figuras.py "$laboratorio_tmp/notebooks/"
VIGIA_DISPOSITIVO=cuda jupyter nbconvert --to notebook --execute \
  "$laboratorio_tmp/notebooks/45_classificador.ipynb" \
  --output "$laboratorio_tmp/45-executado.ipynb"
echo "$laboratorio_tmp/45-executado.ipynb"
```

O notebook `45_classificador.ipynb` foi validado integralmente em CPU e em CUDA. A
cópia executada ficou em `/tmp`, sem alterar os notebooks ou os modelos versionados.
