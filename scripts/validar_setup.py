#!/usr/bin/env python3
"""Valida um script de setup antes de executá-lo.

Material do curso Fundamentos de segurança de Machine Learning, Aula 4, vídeo 4.4.
Aplica as cinco perguntas do checklist a um script de shell, sem executá-lo e sem
acesso à rede: a referência de pacotes e versões são os arquivos de requisitos do
próprio projeto.

Uso: python scripts/validar_setup.py scripts/exemplos/setup_gerado.sh
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REQUISITOS = ("requirements.txt", "requirements-torch.txt")
# Ferramentas de empacotamento: atualizá-las é prática normal e não entra na conferência.
ISENTOS = {"pip", "setuptools", "wheel"}

PADROES_PERIGOSOS = {
    "--extra-index-url": "índice adicional no mesmo comando",
    "--trusted-host": "desativa a verificação do certificado do índice",
    "sudo": "executa com privilégio administrativo",
    "--break-system-packages": "instala fora do ambiente isolado",
}
PADRAO_BAIXA_E_EXECUTA = re.compile(r"(curl|wget)[^|]*\|\s*(ba)?sh")
PADRAO_PACOTE = re.compile(r"^\s*(?:python\s+-m\s+)?pip\s+install\s+(?!-r\b|-e\b)(.+)$")
OPCOES_COM_VALOR = {
    "--index-url", "-i", "--extra-index-url", "--trusted-host", "--find-links",
    "-f", "--target", "-t", "--constraint", "-c", "--requirement", "-r",
}
PADRAO_NOME = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)(?:==([^\s]+))?$")


def pacotes_do_projeto() -> dict[str, str]:
    """Nome normalizado -> versão fixada, lidos dos arquivos de requisitos."""
    conhecidos: dict[str, str] = {}
    for nome in REQUISITOS:
        caminho = RAIZ / nome
        if not caminho.exists():
            continue
        for linha in caminho.read_text(encoding="utf-8").splitlines():
            linha = linha.split("#")[0].strip()
            if not linha or linha.startswith("-"):
                continue
            pacote, _, versao = linha.partition("==")
            conhecidos[normalizar(pacote)] = versao.strip()
    return conhecidos


def normalizar(nome: str) -> str:
    return re.sub(r"[-_.]+", "-", nome.strip()).lower()


def pacotes_citados(linhas: list[str]) -> list[tuple[int, str, str]]:
    """(linha, pacote, versão) de cada pacote instalado por nome, não por -r."""
    achados = []
    for numero, linha in enumerate(linhas, start=1):
        encontrado = PADRAO_PACOTE.match(linha)
        if not encontrado:
            continue
        pular = False
        for parte in encontrado.group(1).split():
            if pular:
                pular = False
                continue
            if parte.startswith("-"):
                pular = parte in OPCOES_COM_VALOR
                continue
            nome = PADRAO_NOME.match(parte)
            if nome:
                achados.append((numero, nome.group(1), nome.group(2) or ""))
    return achados


def validar(caminho: Path) -> list[tuple[int, str]]:
    """Lista de (linha, problema). Lista vazia significa script aprovado."""
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    conhecidos = pacotes_do_projeto()
    problemas: list[tuple[int, str]] = []
    if not conhecidos:
        problemas.append((0, "nenhum arquivo de requisitos encontrado na raiz do projeto"))

    for numero, linha in enumerate(linhas, start=1):
        for padrao, motivo in PADROES_PERIGOSOS.items():
            if padrao in linha:
                problemas.append((numero, f"{padrao}: {motivo}"))
        if PADRAO_BAIXA_E_EXECUTA.search(linha):
            problemas.append((numero, "baixa conteúdo da internet e executa"))
        if linha.count("--index-url") > 1:
            problemas.append((numero, "mais de um índice no mesmo comando"))

    for numero, pacote, versao in pacotes_citados(linhas) if conhecidos else []:
        chave = normalizar(pacote)
        if chave in ISENTOS:
            continue
        if chave not in conhecidos:
            problemas.append((numero, f"{pacote}: não está nos requisitos do projeto"))
        elif not versao:
            problemas.append((numero, f"{pacote}: instalado sem versão fixada"))
        elif conhecidos[chave] and versao != conhecidos[chave]:
            problemas.append(
                (numero, f"{pacote}: versão {versao} difere de {conhecidos[chave]}")
            )
    return sorted(problemas)


def main() -> None:
    if len(sys.argv) != 2:
        print(__doc__)
        raise SystemExit(2)
    caminho = Path(sys.argv[1])
    problemas = validar(caminho)
    print(f"Script analisado: {caminho}")
    if problemas:
        print(f"{len(problemas)} ponto(s) a tratar antes de executar:")
        for numero, motivo in problemas:
            print(f"  linha {numero}: {motivo}")
    else:
        print("Nenhum problema encontrado nas quatro verificações automáticas.")
    print("Quinta verificação, manual: já foi testado em ambiente descartável?")
    raise SystemExit(1 if problemas else 0)


if __name__ == "__main__":
    main()
