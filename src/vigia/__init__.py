"""Núcleo didático do sistema Vigia."""

from vigia.avaliacao import metricas_fraude, relatorio, taxa_deteccao
from vigia.dados import ALVO, FEATURES, SEMENTE_PADRAO, gerar_transacoes, separar_treino_teste
from vigia.decisao import decidir, faixa_de_risco
from vigia.integracao import (
    estimador_art_sklearn,
    estimador_art_torch,
    modelo_foolbox,
    verificar_integracao,
)
from vigia.modelo_sklearn import treinar_logreg
from vigia.modelo_torch import dispositivo_torch, nova_rede, treinar_rede
from vigia.persistencia import (
    IntegridadeError,
    carregar_rede,
    carregar_sklearn,
    salvar_tudo,
    verificar_hashes,
)
from vigia.preparacao import ajustar_normalizador, normalizar

__all__ = [
    "ALVO", "FEATURES", "SEMENTE_PADRAO", "IntegridadeError", "gerar_transacoes",
    "separar_treino_teste", "ajustar_normalizador", "normalizar", "treinar_logreg",
    "dispositivo_torch", "nova_rede", "treinar_rede", "relatorio", "metricas_fraude",
    "taxa_deteccao",
    "decidir", "faixa_de_risco", "salvar_tudo", "verificar_hashes", "carregar_rede",
    "carregar_sklearn", "estimador_art_sklearn", "estimador_art_torch", "modelo_foolbox",
    "verificar_integracao",
]
