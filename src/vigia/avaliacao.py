"""Métricas para a classe fraude."""

import numpy as np
from sklearn.metrics import classification_report, precision_recall_fscore_support


def relatorio(y_verdadeiro: np.ndarray, y_previsto: np.ndarray) -> str:
    """Devolve o relatório de classificação com três casas decimais.

    Parâmetros: rótulos verdadeiros e previstos. Retorno: relatório em texto.
    """
    return classification_report(y_verdadeiro, y_previsto, digits=3, zero_division=0)


def metricas_fraude(y_verdadeiro: np.ndarray, y_previsto: np.ndarray) -> dict[str, float]:
    """Calcula precisão, recall e F1 da classe fraude.

    Parâmetros: rótulos verdadeiros e previstos. Retorno: mapa das três métricas.
    """
    # Com 97% de transações legítimas, a acurácia esconde erros na classe fraude.
    precisao, recall, f1, _ = precision_recall_fscore_support(
        y_verdadeiro, y_previsto, average="binary", pos_label=1, zero_division=0
    )
    return {"precisao": float(precisao), "recall": float(recall), "f1": float(f1)}


def taxa_deteccao(previsoes: np.ndarray, classe_alvo: int = 1) -> float:
    """Calcula a proporção prevista como classe alvo.

    Parâmetros: ``previsoes`` contém as classes; ``classe_alvo`` é a classe contada.
    Retorno: fração das previsões na classe alvo.
    """
    if len(previsoes) == 0:
        raise ValueError("Foram recebidas previsões vazias; era esperado ao menos um exemplo.")
    return float(np.mean(previsoes == classe_alvo))
