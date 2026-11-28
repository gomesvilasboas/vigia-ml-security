"""Rede neural de referência do Vigia, treinada em GPU quando houver, senão em CPU."""

import os

import numpy as np
import torch
from torch import nn

from vigia.dados import FEATURES, SEMENTE_PADRAO


def dispositivo_torch() -> torch.device:
    """Seleciona o dispositivo do laboratório, que funciona em GPU ou em CPU.

    Parâmetros: variável ``VIGIA_DISPOSITIVO`` com ``auto`` (padrão), ``cuda`` ou
    ``cpu``. Retorno: dispositivo escolhido. Em ``auto``, a GPU é usada quando há
    uma disponível e a CPU nos demais casos, sem exigir hardware específico.
    """
    nome = os.environ.get("VIGIA_DISPOSITIVO", "auto").lower()
    if nome not in ("auto", "cuda", "cpu"):
        raise ValueError(
            f"Foi recebido VIGIA_DISPOSITIVO={nome}; era esperado auto, cuda ou cpu."
        )
    if nome == "auto":
        nome = "cuda" if torch.cuda.is_available() else "cpu"
    if nome == "cuda" and not torch.cuda.is_available():
        raise ValueError("Foi solicitada CUDA, mas nenhuma GPU está disponível para o PyTorch.")
    return torch.device(nome)


def nova_rede(n_features: int = len(FEATURES)) -> nn.Module:
    """Cria a arquitetura da rede sem treinar.

    Parâmetro: ``n_features`` é o número de atributos. Retorno: rede com dois logits.
    """
    if n_features < 1:
        raise ValueError(f"Foi recebido n_features={n_features}; era esperado inteiro positivo.")
    return nn.Sequential(nn.Linear(n_features, 32), nn.ReLU(), nn.Linear(32, 2))


def treinar_rede(
    X_treino: np.ndarray,
    y_treino: np.ndarray,
    epocas: int = 30,
    tamanho_lote: int = 256,
    taxa_aprendizado: float = 1e-3,
    peso_fraude: float = 10.0,
    semente: int = SEMENTE_PADRAO,
) -> tuple[nn.Module, nn.Module, torch.optim.Optimizer]:
    """Treina a rede e devolve rede, função de perda e otimizador.

    Parâmetros: ``X_treino`` e ``y_treino`` são os dados; ``epocas`` e
    ``tamanho_lote`` controlam o treino; ``taxa_aprendizado`` e ``peso_fraude``
    controlam a otimização; ``semente`` fixa a aleatoriedade.
    Retorno: rede em modo de avaliação, perda e otimizador.
    """
    if epocas < 1 or tamanho_lote < 1 or taxa_aprendizado <= 0 or peso_fraude <= 0:
        raise ValueError(
            "Foram recebidos parâmetros de treino não positivos; eram esperados positivos."
        )
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    dispositivo = dispositivo_torch()
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.set_num_threads(1)
    torch.manual_seed(semente)
    if dispositivo.type == "cuda":
        torch.cuda.manual_seed_all(semente)
    rede = nova_rede(X_treino.shape[1]).to(dispositivo)
    perda = nn.CrossEntropyLoss(
        weight=torch.tensor([1.0, peso_fraude], device=dispositivo)
    )
    otimizador = torch.optim.Adam(rede.parameters(), lr=taxa_aprendizado)
    atributos = torch.from_numpy(X_treino.astype(np.float32, copy=False)).to(dispositivo)
    rotulos = torch.from_numpy(y_treino.astype(np.int64, copy=False)).to(dispositivo)
    rede.train()
    for _ in range(epocas):
        ordem = torch.randperm(len(atributos), device=dispositivo)
        for inicio in range(0, len(atributos), tamanho_lote):
            indices = ordem[inicio : inicio + tamanho_lote]
            otimizador.zero_grad()
            erro = perda(rede(atributos[indices]), rotulos[indices])
            erro.backward()
            otimizador.step()
    rede.train(False)
    return rede, perda, otimizador
