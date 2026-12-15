"""Normalização das entradas do Vigia."""

import numpy as np
from sklearn.preprocessing import MinMaxScaler


def ajustar_normalizador(X_treino: np.ndarray) -> MinMaxScaler:
    """Ajusta o normalizador com dados de treino.

    Parâmetro: ``X_treino`` contém os atributos de treino. Retorno: MinMaxScaler ajustado.
    """
    if X_treino.ndim != 2 or len(X_treino) == 0:
        raise ValueError("Foi recebido um treino vazio ou não matricial; era esperada matriz 2D.")
    return MinMaxScaler().fit(X_treino)


def normalizar(normalizador: MinMaxScaler, X: np.ndarray) -> np.ndarray:
    """Normaliza e recorta atributos no intervalo [0, 1].

    Parâmetros: ``normalizador`` foi ajustado no treino e ``X`` é uma matriz de
    atributos. Retorno: matriz float32 limitada ao intervalo [0, 1].
    """
    # O intervalo atende ao clip_values da ART e ao bounds do Foolbox, não ao modelo.
    return np.clip(normalizador.transform(X), 0.0, 1.0).astype(np.float32)
