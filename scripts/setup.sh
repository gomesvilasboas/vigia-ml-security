#!/usr/bin/env bash
set -euo pipefail

# Os pacotes vem de duas origens distintas, em dois comandos separados.
# Misturar indices permitiria que um nome publicado em outra origem fosse
# escolhido no lugar do pacote esperado. O incidente torchtriton, em dezembro
# de 2022, mostrou esse risco na pratica: um pacote com o mesmo nome de uma
# dependencia interna do PyTorch foi publicado no PyPI e instalado no lugar dela.
# Por isso o PyTorch vem do indice oficial e todo o resto vem do PyPI.

cd "$(dirname "$0")/.."

dispositivo="${1:-auto}"
if [[ "$dispositivo" == "auto" ]]; then
    if command -v nvidia-smi >/dev/null 2>&1 && nvidia-smi >/dev/null 2>&1; then
        dispositivo="cuda"
    else
        dispositivo="cpu"
    fi
elif [[ "$dispositivo" != "cpu" && "$dispositivo" != "cuda" ]]; then
    echo "Uso: bash scripts/setup.sh [auto|cpu|cuda]" >&2
    exit 1
fi

if [[ "$dispositivo" == "cuda" ]]; then
    indice="https://download.pytorch.org/whl/cu134"
else
    indice="https://download.pytorch.org/whl/cpu"
fi
echo "Instalando o PyTorch para: $dispositivo"

if [[ -z "${VIRTUAL_ENV:-}" && -z "${CONDA_PREFIX:-}" ]]; then
    echo "Nenhum ambiente ativo. Crie e ative um antes de instalar:" >&2
    echo "  python3.12 -m venv .venv && source .venv/bin/activate" >&2
    echo "ou ative um ambiente conda com Python 3.12." >&2
    exit 1
fi

versao_python=$(python -c 'import sys; print("%s.%s" % sys.version_info[:2])')
if [[ "$versao_python" != "3.12" ]]; then
    echo "Python 3.12 era esperado; o ambiente ativo tem $versao_python." >&2
    exit 1
fi

python -m pip install --upgrade pip
python -m pip install -r requirements-torch.txt --index-url "$indice"
python -m pip install -r requirements.txt
python -m pip freeze > requirements.lock

echo
echo "Ambiente pronto. Verifique com: python scripts/verificar_ambiente.py"
