"""Decisões de negócio fictícias do Vigia."""

import math

LIMIAR_BLOQUEIO: float = 0.80
LIMIAR_REVISAO: float = 0.40


def _validar_score(score: float) -> None:
    if not math.isfinite(score) or not 0 <= score <= 1:
        raise ValueError(f"Foi recebido score={score}; era esperado valor finito entre 0 e 1.")


def decidir(score: float) -> str:
    """Converte score em aprovação, revisão ou bloqueio.

    Parâmetro: ``score`` é a probabilidade de fraude entre 0 e 1.
    Retorno: ``aprovar`` abaixo de 0,40, ``revisar`` até 0,80, ou ``bloquear``.
    """
    _validar_score(score)
    if score >= LIMIAR_BLOQUEIO:
        return "bloquear"
    if score >= LIMIAR_REVISAO:
        return "revisar"
    return "aprovar"


def faixa_de_risco(score: float) -> str:
    """Reduz o score a uma faixa para mitigar ML05 na API externa.

    Parâmetro: ``score`` é a probabilidade de fraude entre 0 e 1.
    Retorno: ``baixo``, ``medio`` ou ``alto`` nos mesmos limiares de decisão.
    """
    return {"aprovar": "baixo", "revisar": "medio", "bloquear": "alto"}[decidir(score)]
