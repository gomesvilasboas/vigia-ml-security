"""Coerência entre os artefatos de análise de ameaça do Vigia.

O test_artefatos.py confere o esquema de cada arquivo; este confere se eles
concordam entre si. São as invariantes demonstradas no vídeo 5.3.
"""

import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CATEGORIAS_VALIDAS = {f"ML{numero:02d}" for numero in range(1, 11)}


def ler(caminho: str) -> str:
    """Lê um artefato do repositório como texto."""
    return (RAIZ / caminho).read_text(encoding="utf-8")


def riscos_do_owasp() -> dict[str, int]:
    """Mapa de cada categoria do OWASP para a prioridade registrada."""
    riscos = {}
    for linha in ler("owasp/vigia-owasp-ml-top10.md").splitlines():
        if linha.startswith("| ML"):
            colunas = [celula.strip() for celula in linha.strip("|").split("|")]
            identificador = re.search(r"ML\d{2}", colunas[0]).group()
            riscos[identificador] = int(colunas[-1])
    return riscos


def secao(nome_inicial: str, nome_final: str) -> str:
    """Recorta uma seção do threat model entre dois títulos."""
    documento = ler("threat-model/README.md")
    return documento.split(nome_inicial)[1].split(nome_final)[0]


def categorias_da_secao(texto: str) -> set[str]:
    """Categorias do OWASP citadas nas linhas de tabela de uma seção."""
    return {re.search(r"ML\d{2}", linha).group()
            for linha in texto.splitlines() if linha.startswith("| ML")}


def test_todas_as_categorias_existem():
    """Nenhum identificador inventado nos três artefatos de análise."""
    textos = (ler("owasp/vigia-owasp-ml-top10.md"),
              ler("threat-model/README.md"),
              ler("threat-model/checklist.md"))
    for texto in textos:
        citadas = set(re.findall(r"ML\d{2}", texto))
        assert citadas <= CATEGORIAS_VALIDAS, citadas - CATEGORIAS_VALIDAS


def test_as_dez_categorias_estao_priorizadas():
    """A tabela do OWASP cobre as dez categorias, sem repetir nenhuma."""
    assert set(riscos_do_owasp()) == CATEGORIAS_VALIDAS


def test_risco_de_prioridade_alta_tem_mitigacao():
    """Prioridade 6 ou mais exige mitigação escrita na seção 6."""
    mitigados = categorias_da_secao(secao("## 6. Mitigações", "## 7."))
    for identificador, prioridade in riscos_do_owasp().items():
        if prioridade >= 6:
            assert identificador in mitigados, f"falta mitigação para {identificador}"


def test_todo_risco_foi_mitigado_ou_aceito():
    """Nenhum risco pode ficar fora das duas listas."""
    mitigados = categorias_da_secao(secao("## 6. Mitigações", "## 7."))
    aceitos = categorias_da_secao(secao("## 7. Riscos aceitos", "## 8."))
    assert set(riscos_do_owasp()) == mitigados | aceitos


def test_risco_aceito_tem_justificativa_e_revisao():
    """Aceitar risco sem justificativa ou sem data de revisão não vale."""
    for linha in secao("## 7. Riscos aceitos", "## 8.").splitlines():
        if linha.startswith("| ML"):
            colunas = [celula.strip() for celula in linha.strip("|").split("|")]
            assert all(colunas), f"campo vazio em: {colunas}"
            # A última coluna é a data de revisão, no formato dd/mm/aaaa.
            assert re.fullmatch(r"\d{2}/\d{2}/\d{4}", colunas[-1]), colunas[-1]


def test_tecnicas_citadas_existem_no_mapa_do_atlas():
    """Toda técnica citada nos documentos consta de atlas/README.md."""
    conhecidas = set(re.findall(r"AML\.T\d{4}(?:\.\d{3})?", ler("atlas/README.md")))
    citadas = set(re.findall(r"AML\.T\d{4}(?:\.\d{3})?",
                             ler("threat-model/README.md")))
    assert citadas <= conhecidas, citadas - conhecidas


def test_cada_cenario_aparece_nos_documentos():
    """Os três cenários da camada são citados pelos documentos de análise.

    O documento não repete a cadeia inteira de cada cenário, e sim as técnicas
    que caracterizam o ataque. A invariante é que nenhum cenário mapeado fique
    sem representação no threat model.
    """
    camada = json.loads(ler("atlas/vigia-atlas-layer.json"))
    por_cenario: dict[str, set[str]] = {}
    for tecnica in camada["techniques"]:
        letra = re.search(r"Cenário (\w)", tecnica["comment"]).group(1)
        por_cenario.setdefault(letra, set()).add(tecnica["techniqueID"])
    assert len(por_cenario) == 3, sorted(por_cenario)

    documento = ler("threat-model/README.md") + ler("owasp/vigia-owasp-ml-top10.md")
    citadas = set(re.findall(r"AML\.T\d{4}(?:\.\d{3})?", documento))
    for letra, tecnicas in por_cenario.items():
        assert tecnicas & citadas, f"cenário {letra} não é citado nos documentos"


def test_o_mapa_e_a_camada_listam_as_mesmas_tecnicas():
    """atlas/README.md documenta exatamente as técnicas que a camada carrega.

    Os documentos de análise citam técnicas além dos três cenários, como
    exame adicional, e por isso não entram nesta conferência. O que precisa
    bater é o mapa com a camada: são dois registros do mesmo trabalho.
    """
    camada = json.loads(ler("atlas/vigia-atlas-layer.json"))
    da_camada = {tecnica["techniqueID"] for tecnica in camada["techniques"]}
    do_mapa = set(re.findall(r"AML\.T\d{4}(?:\.\d{3})?", ler("atlas/README.md")))
    assert da_camada == do_mapa, da_camada ^ do_mapa


def test_identificadores_de_mitigacao_bem_formados():
    """Toda mitigação citada no threat model tem o formato do ATLAS."""
    citadas = re.findall(r"AML\.M[^\s.,;)]*", ler("threat-model/README.md"))
    assert citadas, "o threat model precisa citar mitigações do ATLAS"
    for identificador in citadas:
        assert re.fullmatch(r"AML\.M\d{4}", identificador), identificador

def test_checklist_cobre_as_oito_etapas():
    """O checklist aplicado tem uma linha por etapa do pipeline."""
    linhas = [linha for linha in ler("threat-model/checklist.md").splitlines()
              if linha.startswith("| ") and "---" not in linha]
    # A primeira linha é o cabeçalho; as oito seguintes são as etapas.
    assert len(linhas) == 9, f"esperadas 8 etapas, encontradas {len(linhas) - 1}"
