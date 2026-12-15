"""Classificador linear de referência."""

import numpy as np
from sklearn.linear_model import LogisticRegression

from vigia.dados import SEMENTE_PADRAO


def treinar_logreg(
    X_treino: np.ndarray, y_treino: np.ndarray, semente: int = SEMENTE_PADRAO
) -> LogisticRegression:
    """Treina a regressão logística do Vigia.

    Parâmetros: ``X_treino`` e ``y_treino`` são os dados rotulados; ``semente`` fixa
    a aleatoriedade. Retorno: modelo ajustado com pesos balanceados por classe.
    """
    return LogisticRegression(max_iter=1000, class_weight="balanced", random_state=semente).fit(
        X_treino, y_treino
    )
