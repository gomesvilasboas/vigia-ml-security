# Vigia — Aula 5: threat model completo

O Vigia é o núcleo de um sistema antifraude **fictício** para fins didáticos. Ele
recebe uma transação, estima um score de fraude e indica aprovação, revisão ou bloqueio.

## Ponto do curso

Esta branch, `aula-5-threat-model`, corresponde à Aula 5. Este é o estado final
do curso. Para voltar ao laboratório: `git switch aula-4-ambiente`.

## Instalação

O laboratório roda em CPU ou em GPU NVIDIA, em Linux, macOS ou Windows. Use
Python 3.12.

Escolha **uma** das duas formas de criar o ambiente. As duas levam ao mesmo
resultado; os scripts de instalação funcionam igual nas duas.

**Com `venv`,** que vem com o próprio Python, em Linux ou macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
bash scripts/setup.sh
```

**Com conda,** em Linux ou macOS:

```bash
conda create -p ./.conda python=3.12
conda activate ./.conda
bash scripts/setup.sh
```

No Windows, troque o comando de ativação e use o script do PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
.\scripts\setup.ps1
```

```powershell
conda create -p .\.conda python=3.12
conda activate .\.conda
.\scripts\setup.ps1
```

Os scripts detectam a placa e escolhem o índice do PyTorch: CPU por padrão e
CUDA quando há GPU NVIDIA. Para forçar um dos dois, passe `cpu` ou `cuda`
(`bash scripts/setup.sh cpu`, ou `.\scripts\setup.ps1 -Dispositivo cpu`).
PyTorch e os demais pacotes são instalados por comandos separados, para manter a
origem de cada pacote explícita.

O passo a passo completo das duas formas, com ativação, conferência e remoção do
ambiente, está em [docs/ambiente.md](docs/ambiente.md).

Em tempo de execução, o dispositivo vem da variável `VIGIA_DISPOSITIVO`, com
`auto` como padrão: GPU quando há uma, CPU caso contrário. `cpu` e `cuda` forçam
um dos dois. `python scripts/verificar_ambiente.py` mostra qual foi usado.
O comando para executar o notebook `45_classificador.ipynb` em uma cópia temporária,
sem alterar os modelos versionados, está em [docs/ambiente.md](docs/ambiente.md).

## Verificação e treino

Rode `python scripts/verificar_ambiente.py` e depois `python scripts/treinar.py`.
O conjunto de dados é gerado localmente e não é versionado.

Os modelos versionados foram treinados em CPU, que é o resultado que qualquer
máquina reproduz. Treinar em GPU produz a mesma regressão logística e uma rede
com pesos um pouco diferentes, e portanto outro hash: cada retreino regrava os
artefatos e o manifesto juntos. O CI roda em Linux e em Windows, sempre em CPU.

Os quatro arquivos em `models/` são versionados para a Aula 5. `hashes.json` é a
referência de integridade; retreinar regrava os modelos e seus hashes juntos.

## Pastas

- `docs/`: arquitetura e, a partir da Aula 4, decisões de ambiente.
- `atlas/`: cenários de ameaça desenhados na Aula 2; o arquivo é escrito no
  laboratório 5.2.
- `owasp/`: riscos priorizados na Aula 3; o arquivo é escrito no laboratório 5.2.
- `src/`, `scripts/`, `notebooks/`, `models/`, `tests/`: laboratório da Aula 4.
- `threat-model/`: análise consolidada da Aula 5.

## Mapa das branches

`main` → `aula-2-atlas` → `aula-3-owasp` → `aula-4-ambiente` →
`aula-5-threat-model`. Cada branch preserva o ponto correspondente do curso.

As Aulas 2 e 3 são teóricas: suas branches guardam o resultado da análise, que nos
vídeos é escrita no laboratório 5.2. Elas não são digitadas em aula e ficam aqui como
material de estudo.

## Segurança

O material explica ataques a ML sem incluir artefatos maliciosos. A demonstração
`scripts/demo_pickle.py`, disponível a partir da Aula 4, é inerte e apenas imprime
uma mensagem.

## Licença

MIT. Consulte [LICENSE](LICENSE).
