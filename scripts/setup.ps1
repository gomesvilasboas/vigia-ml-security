#Requires -Version 5.1

# Os pacotes vem de duas origens distintas, em dois comandos separados.
# Misturar indices permitiria que um nome publicado em outra origem fosse
# escolhido no lugar do pacote esperado. O incidente torchtriton, em dezembro
# de 2022, mostrou esse risco na pratica: um pacote com o mesmo nome de uma
# dependencia interna do PyTorch foi publicado no PyPI e instalado no lugar dela.
# Por isso o PyTorch vem do indice oficial e todo o resto vem do PyPI.

param(
    [ValidateSet("auto", "cpu", "cuda")]
    [string]$Dispositivo = "auto"
)

$ErrorActionPreference = "Stop"

Set-Location (Join-Path $PSScriptRoot "..")

if ($Dispositivo -eq "auto") {
    if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
        $Dispositivo = "cuda"
    } else {
        $Dispositivo = "cpu"
    }
}

if ($Dispositivo -eq "cuda") {
    $indice = "https://download.pytorch.org/whl/cu134"
} else {
    $indice = "https://download.pytorch.org/whl/cpu"
}
Write-Output "Instalando o PyTorch para: $Dispositivo"

if (-not $env:VIRTUAL_ENV -and -not $env:CONDA_PREFIX) {
    Write-Error "Nenhum ambiente ativo. Crie e ative um antes de instalar: py -3.12 -m venv .venv; .venv\Scripts\Activate.ps1"
}

$versaoPython = (python -c 'import sys; print("%s.%s" % sys.version_info[:2])')
if ($versaoPython -ne "3.12") {
    Write-Error "Python 3.12 era esperado; o ambiente ativo tem $versaoPython."
}

python -m pip install --upgrade pip
python -m pip install -r requirements-torch.txt --index-url $indice
python -m pip install -r requirements.txt
python -m pip freeze > requirements.lock

Write-Output ""
Write-Output "Ambiente pronto. Verifique com: python scripts/verificar_ambiente.py"
