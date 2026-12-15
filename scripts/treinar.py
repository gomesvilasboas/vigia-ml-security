"""Treina e salva os dois modelos de referência do Vigia."""

import argparse
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from vigia import (  # noqa: E402
    ajustar_normalizador, gerar_transacoes, normalizar, relatorio,
    salvar_tudo, separar_treino_teste, treinar_logreg, treinar_rede,
)


def main() -> None:
    """Executa o pipeline completo a partir dos argumentos de linha de comando."""
    argumentos = argparse.ArgumentParser(description="Treina os modelos do Vigia.")
    argumentos.add_argument("--n", type=int, default=20_000)
    argumentos.add_argument("--semente", type=int, default=42)
    argumentos.add_argument("--epocas", type=int, default=30)
    argumentos.add_argument(
        "--saida", type=Path, default=Path(__file__).resolve().parents[1] / "models"
    )
    opcoes = argumentos.parse_args()

    dados = gerar_transacoes(opcoes.n, opcoes.semente)
    print(f"Transações: {len(dados)}; fraudes: {dados['fraude'].mean():.2%}")
    X_treino, X_teste, y_treino, y_teste = separar_treino_teste(
        dados, semente=opcoes.semente
    )
    normalizador = ajustar_normalizador(X_treino)
    X_treino = normalizar(normalizador, X_treino)
    X_teste = normalizar(normalizador, X_teste)
    regressao = treinar_logreg(X_treino, y_treino, opcoes.semente)
    print("Regressão logística:\n" + relatorio(y_teste, regressao.predict(X_teste)))
    rede, _, _ = treinar_rede(X_treino, y_treino, epocas=opcoes.epocas,
                              semente=opcoes.semente)
    with torch.no_grad():
        dispositivo = next(rede.parameters()).device
        previsoes = rede(torch.from_numpy(X_teste).to(dispositivo)).argmax(dim=1).cpu().numpy()
    print(f"Dispositivo da rede: {dispositivo}")
    print("Rede PyTorch:\n" + relatorio(y_teste, previsoes))
    hashes = salvar_tudo(regressao, normalizador, rede, opcoes.saida)
    print(f"Artefatos salvos em: {opcoes.saida.resolve()}")
    for nome, resumo in hashes.items():
        print(f"{nome}: {resumo}")


if __name__ == "__main__":
    main()
