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
| adversarial-robustness-toolbox | 1.20.1 | Integração ART. |
| foolbox | 3.3.4 | Última versão consultada: março de 2024. |
| pytest | 8.3.4 | Testes automatizados. |

Cada pacote acima tem uso no laboratório: PyTorch e scikit-learn são os modelos;
NumPy e pandas são os dados; matplotlib e JupyterLab são o notebook; ART e
Foolbox são as integrações; pytest é a validação. O `requirements.lock` registra
também as versões transitivas instaladas no ambiente conda do projeto.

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
em CPU. O notebook 04 foi
executado por completo em uma cópia temporária do projeto, em CPU, sem alterar
os modelos versionados; a conferência final das previsões passou.
Em seguida, o notebook 04 foi executado em cópia temporária com
`VIGIA_DISPOSITIVO=cuda`. O `nbconvert` concluiu a execução e a conferência
das saídas encontrou `Dispositivo: cuda` e `Previsões idênticas.`:
`NOTEBOOK GPU OK`.

O teste reduzido da rede usa `peso_fraude=30`: com 2.000 amostras e cinco
épocas, o peso padrão 10 não produziu nenhuma previsão positiva. O treino
completo preserva o padrão 10. A execução do CI hospedado fica para quando
o repositório tiver um remoto configurado.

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

## Execução local

Crie e ative o ambiente pela seção "Criando o ambiente: venv ou conda" acima.
Com ele ativo, a sequência completa do laboratório é a mesma nos dois caminhos:

```bash
python scripts/verificar_ambiente.py
pytest
python scripts/treinar.py
```

Para executar o laboratório 04 sem alterar os modelos versionados, crie uma cópia
temporária do código e do notebook. O exemplo força a GPU; troque por
`VIGIA_DISPOSITIVO=cpu`, ou omita a variável para deixar a escolha automática:

```bash
laboratorio_tmp=$(mktemp -d)
mkdir -p "$laboratorio_tmp/notebooks"
cp -R src "$laboratorio_tmp/src"
cp notebooks/04_classificador_referencia.ipynb "$laboratorio_tmp/notebooks/"
VIGIA_DISPOSITIVO=cuda jupyter nbconvert --to notebook --execute \
  "$laboratorio_tmp/notebooks/04_classificador_referencia.ipynb" \
  --output "$laboratorio_tmp/04-executado.ipynb"
echo "$laboratorio_tmp/04-executado.ipynb"
```

O notebook 04 foi validado integralmente em CPU e em CUDA. A cópia executada
ficou em `/tmp`, sem alterar os notebooks ou os modelos versionados.
