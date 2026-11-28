import numpy as np
import pandas as pd
import pytest

from vigia import ALVO, FEATURES, gerar_transacoes, separar_treino_teste


def test_colunas_proporcao_e_sementes():
    dados = gerar_transacoes(n=2000)
    assert list(dados) == FEATURES + [ALVO]
    assert 0.02 <= dados[ALVO].mean() <= 0.04
    pd.testing.assert_frame_equal(dados, gerar_transacoes(n=2000))
    assert not dados.equals(gerar_transacoes(n=2000, semente=43))


def test_separacao_estratificada():
    treino, teste, rotulos_treino, rotulos_teste = separar_treino_teste(
        gerar_transacoes(n=2000)
    )
    assert treino.dtype == teste.dtype == np.float32
    assert rotulos_treino.dtype == rotulos_teste.dtype == np.int64
    assert abs(rotulos_treino.mean() - rotulos_teste.mean()) < 0.01


def test_rejeita_amostra_pequena():
    with pytest.raises(ValueError):
        gerar_transacoes(n=500)
