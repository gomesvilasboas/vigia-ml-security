import json
import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]


def test_atlas():
    camada = json.loads((RAIZ / "atlas/vigia-atlas-layer.json").read_text(encoding="utf-8"))
    assert all(campo in camada for campo in ("name", "domain", "description", "techniques"))
    # A versão do ATLAS é declarada no README do mapa; a camada precisa citar a mesma.
    leia_me = (RAIZ / "atlas/README.md").read_text(encoding="utf-8")
    versao = re.search(r"ATLAS (\d{4}\.\d{2})", leia_me)
    assert versao, "o README do mapa ATLAS precisa declarar a versão consultada"
    assert versao.group(1) in camada["description"]
    assert len(camada["legendItems"]) == 3
    cores = {item["color"] for item in camada["legendItems"]}
    assert len(cores) == 3
    for tecnica in camada["techniques"]:
        assert re.fullmatch(r"AML\.T\d{4}(\.\d{3})?", tecnica["techniqueID"])
        mitigacoes = re.findall(r"AML\.M[^\s.,;]+", tecnica["comment"])
        assert mitigacoes
        assert all(re.fullmatch(r"AML\.M\d{4}", item) for item in mitigacoes)
        assert all(campo in tecnica for campo in ("tactic", "color", "comment", "score"))
        assert tecnica["color"] in cores


def test_owasp():
    texto = (RAIZ / "owasp/vigia-owasp-ml-top10.md").read_text(encoding="utf-8")
    linhas = [linha for linha in texto.splitlines() if linha.startswith("| ML")]
    assert len(linhas) == 10
    for indice in range(1, 11):
        assert sum(f"ML{indice:02d}:" in linha for linha in linhas) == 1
    prioridades = []
    for linha in linhas:
        colunas = [coluna.strip() for coluna in linha.strip("|").split("|")]
        probabilidade, impacto, prioridade = map(int, colunas[-3:])
        assert prioridade == probabilidade * impacto
        prioridades.append(prioridade)
    assert prioridades == sorted(prioridades, reverse=True)


def test_checklist():
    caminho = RAIZ / "threat-model/checklist.md"
    if not caminho.exists():
        pytest.skip("O checklist só existe na Aula 5.")
    texto = caminho.read_text(encoding="utf-8")
    for etapa in ("Coleta", "Preparação", "Treinamento", "Validação", "Deploy",
                  "Serving (entrada)", "Serving (saída)", "Consumo"):
        assert f"| {etapa} |" in texto


def test_threat_model():
    caminho = RAIZ / "threat-model/README.md"
    if not caminho.exists():
        pytest.skip("O threat model só existe na Aula 5.")
    texto = caminho.read_text(encoding="utf-8")
    titulos = [linha for linha in texto.splitlines() if linha.startswith("## ")]
    assert len(titulos) == 8
