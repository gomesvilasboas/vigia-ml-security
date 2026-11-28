import json

import numpy as np
import pytest
import torch

from vigia import (
    IntegridadeError, ajustar_normalizador, carregar_rede, carregar_sklearn,
    gerar_transacoes, normalizar, salvar_tudo, separar_treino_teste,
    treinar_logreg, treinar_rede, verificar_hashes,
)


@pytest.fixture
def amostra():
    treino, teste, rotulos_treino, rotulos_teste = separar_treino_teste(
        gerar_transacoes(n=2000)
    )
    normalizador = ajustar_normalizador(treino)
    return normalizar(normalizador, treino), normalizar(normalizador, teste), (
        rotulos_treino, rotulos_teste, normalizador
    )


@pytest.fixture
def artefatos(amostra, tmp_path):
    treino, teste, (rotulos_treino, _, normalizador) = amostra
    modelo = treinar_logreg(treino, rotulos_treino)
    rede, _, _ = treinar_rede(treino, rotulos_treino, epocas=5)
    salvar_tudo(modelo, normalizador, rede, tmp_path)
    return modelo, rede, teste, tmp_path


def test_ida_e_volta_e_hash(artefatos):
    modelo, rede, teste, pasta = artefatos
    verificar_hashes(pasta)
    carregado, _ = carregar_sklearn(pasta)
    outra_rede = carregar_rede(pasta)
    assert np.array_equal(modelo.predict(teste), carregado.predict(teste))
    dispositivo = next(rede.parameters()).device
    with torch.no_grad():
        entrada = torch.from_numpy(teste).to(dispositivo)
        assert torch.equal(rede(entrada), outra_rede(entrada))
    assert set(json.loads((pasta / "hashes.json").read_text())["arquivos"]) == {
        "vigia_logreg.joblib", "vigia_scaler.joblib", "vigia_rede.pt"
    }


@pytest.mark.parametrize(
    "nome", ["vigia_logreg.joblib", "vigia_scaler.joblib", "vigia_rede.pt"]
)
def test_adulteracao(artefatos, nome):
    _, _, _, pasta = artefatos
    caminho = pasta / nome
    caminho.write_bytes(caminho.read_bytes() + b"x")
    with pytest.raises(IntegridadeError, match=nome):
        verificar_hashes(pasta)


def test_ausente(artefatos):
    _, _, _, pasta = artefatos
    (pasta / "vigia_scaler.joblib").unlink()
    with pytest.raises(IntegridadeError, match="vigia_scaler.joblib"):
        verificar_hashes(pasta)
