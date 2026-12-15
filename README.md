# Vigia — Aula 3: riscos OWASP ML Top 10

O Vigia é o núcleo de um sistema antifraude **fictício** para fins didáticos. Ele
recebe uma transação, estima um score de fraude e indica aprovação, revisão ou bloqueio.

## Ponto do curso

Esta branch, `aula-3-owasp`, corresponde à Aula 3. Para seguir:
`git switch aula-4-ambiente`.

## Instalação

O ambiente Python é introduzido na Aula 4, e roda em CPU ou em GPU NVIDIA.
Você pode usar `venv` ou conda; os dois caminhos estão descritos em
[docs/ambiente.md](docs/ambiente.md) a partir daquela aula.

Com `venv`, em Linux ou macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
bash scripts/setup.sh
```

Com conda, em qualquer sistema:

```bash
conda create -p ./.conda python=3.12
conda activate ./.conda
bash scripts/setup.sh
```

No Windows, ative o ambiente com `.venv\Scripts\Activate.ps1` (ou
`conda activate .\.conda`) e rode `.\scripts\setup.ps1`.

PyTorch e os demais pacotes são instalados por comandos separados para manter a
origem de cada pacote explícita.

## Verificação e treino

Na branch `aula-4-ambiente`, rode `python scripts/verificar_ambiente.py` e depois
`python scripts/treinar.py`.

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
