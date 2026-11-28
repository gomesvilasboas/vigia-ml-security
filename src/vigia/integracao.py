"""Adaptação dos modelos para ART e Foolbox."""

import numpy as np
import torch
from art.attacks.evasion import FastGradientMethod
from art.estimators.classification import PyTorchClassifier, SklearnClassifier
from foolbox import PyTorchModel

from vigia.avaliacao import taxa_deteccao
from vigia.dados import FEATURES


def estimador_art_sklearn(modelo) -> SklearnClassifier:
    """Embrulha a regressão logística para a ART.

    Parâmetro: ``modelo`` é um classificador scikit-learn ajustado.
    Retorno: estimator da ART limitado ao intervalo [0, 1].
    """
    return SklearnClassifier(model=modelo, clip_values=(0.0, 1.0))


def estimador_art_torch(
    rede: torch.nn.Module, perda: torch.nn.Module, otimizador: torch.optim.Optimizer
) -> PyTorchClassifier:
    """Embrulha a rede PyTorch para a ART, no mesmo dispositivo da rede.

    Parâmetros: rede, perda e otimizador do treino. Retorno: estimator da ART.
    """
    # Sem device_type, a ART usa a GPU sempre que houver uma, mesmo com a rede em
    # CPU, e o ataque falha com tensores em dispositivos diferentes.
    tipo = "gpu" if next(rede.parameters()).device.type == "cuda" else "cpu"
    return PyTorchClassifier(
        model=rede, loss=perda, optimizer=otimizador,
        input_shape=(len(FEATURES),), nb_classes=2, clip_values=(0.0, 1.0),
        device_type=tipo,
    )


def modelo_foolbox(rede: torch.nn.Module) -> PyTorchModel:
    """Embrulha a rede diferenciável para o Foolbox.

    Parâmetro: ``rede`` deve ser uma rede PyTorch. Retorno: modelo com bounds [0, 1].
    """
    if not isinstance(rede, torch.nn.Module):
        raise TypeError(
            "O Foolbox trabalha apenas com modelos diferenciáveis; "
            "o modelo scikit-learn deve ser usado apenas na ART."
        )
    dispositivo = next(rede.parameters()).device
    return PyTorchModel(rede, bounds=(0, 1), device=dispositivo)


def verificar_integracao(
    estimador, X_fraudes: np.ndarray, epsilon: float = 0.1
) -> dict[str, float]:
    """Executa uma perturbação mínima e mede detecção antes e depois.

    Parâmetros: ``estimador`` é da ART; ``X_fraudes`` contém casos positivos
    normalizados; ``epsilon`` define a magnitude da perturbação.
    Retorno: taxas de detecção ``antes`` e ``depois``.
    """
    if len(X_fraudes) == 0 or not 0 <= epsilon <= 1:
        raise ValueError(
            "Foram recebidos exemplos vazios ou epsilon inválido; "
            "esperavam-se casos e 0 ≤ epsilon ≤ 1."
        )
    antes = np.argmax(estimador.predict(X_fraudes), axis=1)
    perturbados = FastGradientMethod(estimator=estimador, eps=epsilon).generate(x=X_fraudes)
    depois = np.argmax(estimador.predict(perturbados), axis=1)
    return {"antes": taxa_deteccao(antes), "depois": taxa_deteccao(depois)}
