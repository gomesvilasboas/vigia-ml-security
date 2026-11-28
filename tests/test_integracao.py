import numpy as np
import pytest
import torch

from vigia import (
    ajustar_normalizador, dispositivo_torch, estimador_art_sklearn, estimador_art_torch,
    gerar_transacoes, modelo_foolbox, normalizar, separar_treino_teste,
    treinar_logreg, treinar_rede, verificar_integracao,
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


def test_art_e_foolbox(amostra):
    treino, teste, (rotulos_treino, rotulos_teste, _) = amostra
    logreg = treinar_logreg(treino, rotulos_treino)
    rede, perda, otimizador = treinar_rede(treino, rotulos_treino, epocas=5)
    sklearn_art = estimador_art_sklearn(logreg)
    torch_art = estimador_art_torch(rede, perda, otimizador)
    assert sklearn_art.predict(teste[:5]).shape == (5, 2)
    assert torch_art.predict(teste[:5]).shape == (5, 2)
    dispositivo = next(rede.parameters()).device
    with torch.no_grad():
        saida = modelo_foolbox(rede)(torch.from_numpy(teste[:5]).to(dispositivo))
    assert tuple(saida.shape) == (5, 2)
    with pytest.raises(TypeError, match="diferenciáveis"):
        modelo_foolbox(logreg)
    fraudes = teste[rotulos_teste == 1]
    taxas = verificar_integracao(torch_art, fraudes)
    assert set(taxas) == {"antes", "depois"}
    assert all(0 <= taxa <= 1 for taxa in taxas.values())


@pytest.mark.parametrize("dispositivo_pedido", ["cpu", "cuda"])
def test_integracao_nos_dois_dispositivos(amostra, monkeypatch, dispositivo_pedido):
    """O laboratório roda igual em CPU e em GPU, inclusive numa máquina com placa."""
    if dispositivo_pedido == "cuda" and not torch.cuda.is_available():
        pytest.skip("Sem GPU NVIDIA nesta máquina.")
    monkeypatch.setenv("VIGIA_DISPOSITIVO", dispositivo_pedido)
    treino, teste, (rotulos_treino, rotulos_teste, _) = amostra
    rede, perda, otimizador = treinar_rede(treino, rotulos_treino, epocas=5)
    assert next(rede.parameters()).device.type == dispositivo_pedido
    estimador = estimador_art_torch(rede, perda, otimizador)
    # A ART precisa ficar no mesmo dispositivo da rede, ou o ataque falha
    # numa máquina que tem GPU mas foi configurada para CPU.
    taxas = verificar_integracao(estimador, teste[rotulos_teste == 1])
    assert all(0 <= taxa <= 1 for taxa in taxas.values())


def test_dispositivo_invalido(monkeypatch):
    """Um valor fora de auto, cuda e cpu é recusado com mensagem clara."""
    monkeypatch.setenv("VIGIA_DISPOSITIVO", "tpu")
    with pytest.raises(ValueError, match="auto, cuda ou cpu"):
        dispositivo_torch()
