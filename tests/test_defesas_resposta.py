"""Defesas de pos-processamento: o que cada formato de resposta entrega.

Cobre os comportamentos que o video 4.2b mede no notebook
42b_defesas_resposta.ipynb.
"""

import numpy as np
import pytest
from art.defences.postprocessor import ClassLabels, Rounded
from art.estimators.classification import SklearnClassifier

from vigia import (
    ajustar_normalizador, faixa_de_risco, gerar_transacoes, normalizar,
    separar_treino_teste, treinar_logreg,
)
from vigia.decisao import LIMIAR_BLOQUEIO, LIMIAR_REVISAO

LOTE_MISTO = np.array([[0.9, 0.1], [0.2, 0.8], [0.7, 0.3]])


@pytest.fixture
def modelo_e_teste():
    treino, teste, rotulos_treino, _ = separar_treino_teste(gerar_transacoes(n=2000))
    normalizador = ajustar_normalizador(treino)
    treino, teste = normalizar(normalizador, treino), normalizar(normalizador, teste)
    return treinar_logreg(treino, rotulos_treino), teste


def test_class_labels_acerta_uma_linha_por_vez():
    """Consultada linha a linha, a defesa devolve a classe vencedora."""
    defesa = ClassLabels()
    esperado = [[1.0, 0.0], [0.0, 1.0], [1.0, 0.0]]
    for linha, alvo in zip(LOTE_MISTO, esperado):
        assert defesa(linha.reshape(1, -1))[0].tolist() == alvo


def test_class_labels_corrompe_lote_misto():
    """Sentinela do defeito da ART: em lote misto a defesa devolve [1, 1].

    Em art/defences/postprocessor/class_labels.py a atribuicao marca a coluna
    inteira em vez de uma celula por linha. Se este teste falhar, a biblioteca
    corrigiu o defeito e o notebook 42b_defesas_resposta.ipynb precisa ser
    revisto.
    """
    assert ClassLabels()(LOTE_MISTO).tolist() == [[1.0, 1.0]] * 3


def test_arredondar_reduz_o_que_a_resposta_entrega(modelo_e_teste):
    """Uma casa decimal corta as respostas distintas em mais de uma ordem."""
    modelo, teste = modelo_e_teste
    cru = SklearnClassifier(model=modelo, clip_values=(0.0, 1.0))
    arredondado = SklearnClassifier(model=modelo, clip_values=(0.0, 1.0),
                                    postprocessing_defences=Rounded(decimals=1))
    distintas_cru = len(np.unique(cru.predict(teste)[:, 1]))
    distintas_arredondadas = len(np.unique(arredondado.predict(teste)[:, 1]))
    assert distintas_arredondadas <= 11
    assert distintas_cru > 10 * distintas_arredondadas


def test_faixa_de_risco_nao_revela_a_fronteira():
    """A faixa divulgada tem tres valores e nao localiza o limiar de bloqueio."""
    scores = np.linspace(0.0, 1.0, 1001)
    faixas = {faixa_de_risco(float(score)) for score in scores}
    assert faixas == {"baixo", "medio", "alto"}
    # Dentro de uma faixa a resposta nao muda, entao ela nao aponta o limiar.
    dentro = [faixa_de_risco(float(s)) for s in np.linspace(LIMIAR_REVISAO, 0.79, 50)]
    assert set(dentro) == {"medio"}
    assert faixa_de_risco(LIMIAR_BLOQUEIO) == "alto"
