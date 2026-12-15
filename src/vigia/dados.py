"""Dados sintéticos para o laboratório do Vigia.

Os nomes descrevem uma transação real, mas os valores são sintéticos e não têm
unidade física: ``valor`` não representa reais nem ``hora`` a hora do dia.
"""

import numpy as np
import pandas as pd
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split

FEATURES: list[str] = [
    "valor",
    "hora",
    "distancia_ultima_compra_km",
    "idade_conta_dias",
    "compras_ultimas_24h",
    "score_bureau",
    "dispositivo_novo",
    "comerciante_risco",
]
ALVO: str = "fraude"
SEMENTE_PADRAO: int = 42


def gerar_transacoes(n: int = 20_000, semente: int = SEMENTE_PADRAO) -> pd.DataFrame:
    """Gera transações sintéticas rotuladas.

    Parâmetros: ``n`` é o número de linhas, no mínimo 1.000; ``semente`` fixa a geração.
    Retorno: tabela com os oito atributos e o rótulo binário ``fraude``.
    """
    if n < 1_000:
        raise ValueError(f"Foi solicitado n={n}; eram esperadas pelo menos 1.000 transações.")
    atributos, rotulos = make_classification(
        n_samples=n,
        n_features=len(FEATURES),
        n_informative=6,
        n_redundant=1,
        weights=[0.97, 0.03],
        flip_y=0.01,
        class_sep=1.2,
        random_state=semente,
    )
    tabela = pd.DataFrame(atributos.astype(np.float32), columns=FEATURES)
    tabela[ALVO] = rotulos.astype(np.int64)
    return tabela


def separar_treino_teste(
    df: pd.DataFrame, proporcao_teste: float = 0.2, semente: int = SEMENTE_PADRAO
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Separa atributos e rótulos, preservando a proporção de fraudes.

    Parâmetros: ``df`` é a tabela gerada; ``proporcao_teste`` é a fração de teste;
    ``semente`` fixa a separação. Retorno: X treino, X teste, y treino e y teste.
    """
    if not 0 < proporcao_teste < 1:
        raise ValueError(
            f"Foi recebida proporcao_teste={proporcao_teste}; era esperada fração entre 0 e 1."
        )
    ausentes = [coluna for coluna in [*FEATURES, ALVO] if coluna not in df.columns]
    if ausentes:
        raise ValueError(f"Faltam as colunas {ausentes}; eram esperadas FEATURES e ALVO.")
    atributos = df[FEATURES].to_numpy(dtype=np.float32)
    rotulos = df[ALVO].to_numpy(dtype=np.int64)
    return train_test_split(
        atributos, rotulos, test_size=proporcao_teste, random_state=semente,
        stratify=rotulos,
    )
