import numpy as np
import pytest
import torch

from vigia import (
    ajustar_normalizador, dispositivo_torch, gerar_transacoes, metricas_fraude,
    normalizar, separar_treino_teste, treinar_logreg, treinar_rede,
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


def test_logreg_treina(amostra):
    treino, teste, (rotulos_treino, rotulos_teste, _) = amostra
    modelo = treinar_logreg(treino, rotulos_treino)
    assert metricas_fraude(rotulos_teste, modelo.predict(teste))["recall"] > 0.5


def test_rede_treina_e_repete(amostra):
    treino, teste, (rotulos_treino, rotulos_teste, _) = amostra
    # A amostra curta precisa de peso maior para revelar fraudes em cinco épocas.
    rede, _, _ = treinar_rede(treino, rotulos_treino, epocas=5, peso_fraude=30.0)
    outra, _, _ = treinar_rede(treino, rotulos_treino, epocas=5, peso_fraude=30.0)
    dispositivo = next(rede.parameters()).device
    # O padrão é automático: GPU onde houver, CPU nas demais máquinas.
    assert dispositivo.type == dispositivo_torch().type
    with torch.no_grad():
        entrada = torch.from_numpy(teste).to(dispositivo)
        saida = rede(entrada).cpu()
        repetida = outra(entrada).cpu()
    assert tuple(saida.shape) == (len(teste), 2)
    assert np.array_equal(saida.numpy().argmax(axis=1), repetida.numpy().argmax(axis=1))
    assert metricas_fraude(rotulos_teste, saida.numpy().argmax(axis=1))["recall"] > 0.5
