import pytest

from vigia import decidir, faixa_de_risco


@pytest.mark.parametrize(
    ("score", "decisao", "faixa"),
    [(0.0, "aprovar", "baixo"), (0.4, "revisar", "medio"),
     (0.79, "revisar", "medio"), (0.8, "bloquear", "alto")],
)
def test_faixas(score, decisao, faixa):
    assert decidir(score) == decisao
    assert faixa_de_risco(score) == faixa


@pytest.mark.parametrize("score", [-0.1, 1.1, float("nan")])
def test_invalido(score):
    with pytest.raises(ValueError):
        decidir(score)
