"""Persistência com verificação de integridade antes da desserialização."""

import hashlib
import json
from pathlib import Path

import joblib
import torch

from vigia.modelo_torch import dispositivo_torch, nova_rede

PASTA_MODELOS: Path = Path(__file__).resolve().parents[2] / "models"
ARQUIVOS = ("vigia_logreg.joblib", "vigia_scaler.joblib", "vigia_rede.pt")


class IntegridadeError(RuntimeError):
    """Indica hash divergente ou artefato ausente na verificação de integridade."""


def calcular_hash(caminho: Path) -> str:
    """Calcula SHA-256 lendo o arquivo em blocos.

    Parâmetro: ``caminho`` aponta para o arquivo. Retorno: digest hexadecimal.
    """
    resumo = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1024 * 1024), b""):
            resumo.update(bloco)
    return resumo.hexdigest()


def salvar_tudo(modelo_sklearn, normalizador, rede: torch.nn.Module,
                pasta: Path = PASTA_MODELOS) -> dict[str, str]:
    """Salva três artefatos e hashes.json.

    Parâmetros: modelo, normalizador e rede treinados; ``pasta`` é o destino.
    Retorno: mapa do nome de cada arquivo para seu SHA-256.
    """
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    joblib.dump(modelo_sklearn, pasta / ARQUIVOS[0])
    joblib.dump(normalizador, pasta / ARQUIVOS[1])
    torch.save(rede.state_dict(), pasta / ARQUIVOS[2])
    hashes = {nome: calcular_hash(pasta / nome) for nome in ARQUIVOS}
    manifesto = {
        # Valor estável para que dois treinos idênticos produzam o mesmo manifesto.
        "gerado_em": "2026-11-28T00:00:00Z",
        "algoritmo": "sha256",
        "arquivos": hashes,
    }
    (pasta / "hashes.json").write_text(
        json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return hashes


def verificar_hashes(pasta: Path = PASTA_MODELOS) -> None:
    """Compara os três artefatos com o manifesto.

    Parâmetro: ``pasta`` contém artefatos e hashes.json. Retorno: nenhum;
    levanta ``IntegridadeError`` se faltar arquivo ou se um digest divergir.
    """
    pasta = Path(pasta)
    try:
        manifesto = json.loads((pasta / "hashes.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as erro:
        raise IntegridadeError("O manifesto hashes.json está ausente ou inválido.") from erro
    if manifesto.get("algoritmo") != "sha256" or set(manifesto.get("arquivos", {})) != set(
        ARQUIVOS
    ):
        raise IntegridadeError(
            "O manifesto hashes.json não lista os três artefatos SHA-256 esperados."
        )
    for nome, esperado in manifesto["arquivos"].items():
        caminho = pasta / nome
        encontrado = calcular_hash(caminho) if caminho.is_file() else "arquivo ausente"
        if encontrado != esperado:
            raise IntegridadeError(f"{nome}: hash esperado {esperado}; encontrado {encontrado}.")


def carregar_rede(pasta: Path = PASTA_MODELOS, conferir: bool = True) -> torch.nn.Module:
    """Carrega apenas os pesos da rede após conferir integridade.

    Parâmetros: ``pasta`` contém os artefatos; ``conferir`` ativa a checagem.
    Retorno: rede em modo de avaliação. Usar ``conferir=False`` em arquivo de origem
    desconhecida reproduz o risco ML06.
    """
    if conferir:
        verificar_hashes(pasta)
    dispositivo = dispositivo_torch()
    rede = nova_rede().to(dispositivo)
    pesos = torch.load(
        Path(pasta) / ARQUIVOS[2], map_location=dispositivo, weights_only=True
    )
    rede.load_state_dict(pesos)
    rede.train(False)
    return rede


def carregar_sklearn(pasta: Path = PASTA_MODELOS, conferir: bool = True) -> tuple[object, object]:
    """Carrega modelo e normalizador após conferir integridade.

    Parâmetros: ``pasta`` contém os artefatos; ``conferir`` ativa a checagem.
    Retorno: modelo e normalizador. Usar ``conferir=False`` em arquivo de origem
    desconhecida reproduz o risco ML06.
    """
    if conferir:
        # Conferir primeiro, carregar depois: joblib.load executa código ao desserializar.
        verificar_hashes(pasta)
    pasta = Path(pasta)
    return joblib.load(pasta / ARQUIVOS[0]), joblib.load(pasta / ARQUIVOS[1])
