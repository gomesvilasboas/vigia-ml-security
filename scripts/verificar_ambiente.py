"""Diagnóstico offline do ambiente do laboratório."""

import importlib.metadata
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))


def versoes_esperadas() -> dict[str, str]:
    """Lê versões fixadas nos dois arquivos de requisitos."""
    versoes = {}
    for nome in ("requirements-torch.txt", "requirements.txt"):
        for linha in (RAIZ / nome).read_text(encoding="utf-8").splitlines():
            if not linha or linha.startswith("#"):
                continue
            pacote, versao = linha.split("==", maxsplit=1)
            versoes[pacote] = versao
    return versoes


def main() -> None:
    """Confere versões e uma predição mínima nos dois frameworks."""
    problemas = []
    print(f"Python: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    if sys.version_info[:2] != (3, 12):
        problemas.append("Python 3.12 era esperado.")
    esperado = versoes_esperadas()
    for pacote, versao in esperado.items():
        try:
            instalado = importlib.metadata.version(pacote)
        except importlib.metadata.PackageNotFoundError:
            instalado = "ausente"
        print(f"{pacote}: {instalado} (esperado: {versao})")
        # O sufixo de build do PyTorch (+cpu ou +cu134) muda com o indice usado
        # e nao e comparado: as duas instalacoes sao validas para o laboratorio.
        if instalado.split("+")[0] != versao.split("+")[0]:
            problemas.append(f"{pacote}: instalado {instalado}; esperado {versao}.")
    if not problemas:
        try:
            import numpy as np
            import torch
            from vigia import dispositivo_torch, estimador_art_torch, modelo_foolbox, nova_rede

            dispositivo = dispositivo_torch()
            print(f"Dispositivo: {dispositivo}")
            if dispositivo.type == "cuda":
                print(f"GPU: {torch.cuda.get_device_name(dispositivo)}")
                print(f"CUDA do PyTorch: {torch.version.cuda}")
            else:
                print("Executando em CPU; o laboratorio inteiro funciona assim.")
            rede = nova_rede().to(dispositivo)
            perda = torch.nn.CrossEntropyLoss().to(dispositivo)
            otimizador = torch.optim.Adam(rede.parameters())
            entrada = np.zeros((1, 8), dtype=np.float32)
            estimador = estimador_art_torch(rede, perda, otimizador)
            if estimador.predict(entrada).shape != (1, 2):
                problemas.append("ART não devolveu dois scores.")
            with torch.no_grad():
                saida = modelo_foolbox(rede)(torch.from_numpy(entrada).to(dispositivo))
            if tuple(saida.shape) != (1, 2):
                problemas.append("Foolbox não devolveu dois scores.")
        except Exception as erro:
            problemas.append(f"Integração falhou: {type(erro).__name__}: {erro}")
    if problemas:
        print("AMBIENTE COM PROBLEMAS")
        for problema in problemas:
            print(f"- {problema}")
        raise SystemExit(1)
    print("AMBIENTE OK")


if __name__ == "__main__":
    main()
