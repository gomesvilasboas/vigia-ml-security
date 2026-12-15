import numpy as np
import pytest

from vigia import ajustar_normalizador, gerar_transacoes, normalizar, separar_treino_teste


@pytest.fixture
def amostra():
    treino, teste, rotulos_treino, rotulos_teste = separar_treino_teste(
        gerar_transacoes(n=2000)
    )
    normalizador = ajustar_normalizador(treino)
    return normalizar(normalizador, treino), normalizar(normalizador, teste), (
        rotulos_treino, rotulos_teste, normalizador
    )


def test_intervalo_e_tipo(amostra):
    treino, teste, (_, _, normalizador) = amostra
    assert treino.dtype == teste.dtype == np.float32
    assert np.all((0 <= treino) & (treino <= 1))
    extremos = normalizar(normalizador, np.full((2, 8), 1e9, dtype=np.float32))
    assert np.all((0 <= extremos) & (extremos <= 1))
