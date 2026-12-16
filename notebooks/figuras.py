"""Paleta e ajudantes de desenho compartilhados pelos notebooks das Aulas 4 e 5.

Os notebooks importam daqui para que todos os diagramas do curso usem as mesmas
cores e as mesmas formas. O módulo não calcula nada e não conhece o Vigia: ele
apenas desenha. Uso, na célula de setup de um notebook:

    from figuras import CORES, GALHO, TINTA, TINTA_FRACA, caixa, nova_tela, seta
"""

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

# Quatro cores categóricas, sempre atribuídas nesta ordem e nunca recicladas.
CORES = ["#257de0", "#f47230", "#00b894", "#f2a600"]

# Os três tons de tinta: texto, texto secundário e traço de ligação.
TINTA = "#191919"
TINTA_FRACA = "#666666"
GALHO = "#cfcfcf"


def nova_tela(largura: float, altura: float, colunas: int = 1):
    """Cria uma figura sem eixos, apropriada para diagramas.

    Parâmetros: ``largura`` e ``altura`` em polegadas; ``colunas`` é o número de
    painéis lado a lado. Retorno: a figura e o eixo, ou a figura e a lista de
    eixos quando houver mais de uma coluna.
    """
    if largura <= 0 or altura <= 0 or colunas < 1:
        raise ValueError(
            "Foram recebidas dimensões não positivas ou número de colunas menor "
            "que um; eram esperados valores positivos."
        )
    figura, eixos = plt.subplots(1, colunas, figsize=(largura, altura))
    # Com uma coluna, subplots devolve o eixo solto; com várias, devolve um array.
    for eixo in ([eixos] if colunas == 1 else eixos):
        # Diagrama não tem escala a mostrar, então os eixos são desligados.
        eixo.axis("off")
    return figura, eixos


def caixa(eixo, x: float, y: float, largura: float, altura: float, texto: str,
          cor_borda: str, cor_fundo: str = "white", negrito: bool = False,
          tamanho: float = 10) -> None:
    """Desenha uma caixa de cantos arredondados com o texto centralizado.

    Parâmetros: ``eixo`` é o eixo do matplotlib; ``x`` e ``y`` são o canto
    inferior esquerdo; ``largura`` e ``altura`` são as dimensões da caixa;
    ``texto`` é o rótulo; as demais controlam a aparência. Sem retorno.
    """
    eixo.add_patch(FancyBboxPatch(
        (x, y), largura, altura,
        # O preenchimento zero mantém a caixa exatamente no tamanho pedido.
        boxstyle="round,pad=0,rounding_size=0.10",
        linewidth=1.4, edgecolor=cor_borda, facecolor=cor_fundo, zorder=2))
    eixo.text(x + largura / 2, y + altura / 2, texto, ha="center", va="center",
              fontsize=tamanho, color=TINTA, zorder=3,
              weight="bold" if negrito else "normal")


def seta(eixo, inicio: tuple[float, float], fim: tuple[float, float],
         cor: str | None = None, espessura: float = 1.5,
         curvatura: float = 0.0) -> None:
    """Liga dois pontos com uma seta fina.

    Parâmetros: ``inicio`` e ``fim`` são pares ``(x, y)``; ``cor`` assume o tom
    de ligação quando omitida; ``curvatura`` arqueia a seta. Sem retorno.
    """
    eixo.annotate("", xy=fim, xytext=inicio, zorder=4, arrowprops={
        "arrowstyle": "-|>", "color": cor or TINTA_FRACA,
        "linewidth": espessura, "connectionstyle": f"arc3,rad={curvatura}",
        "shrinkA": 1, "shrinkB": 1})


def rotulo(eixo, x: float, y: float, texto: str, cor: str | None = None,
           tamanho: float = 9, alinhamento: str = "center",
           vertical: str = "center") -> None:
    """Escreve um texto de apoio, no tom secundário por padrão.

    Parâmetros: ``x`` e ``y`` são a posição; ``alinhamento`` e ``vertical``
    seguem os valores de ``ha`` e ``va`` do matplotlib. Sem retorno.
    """
    eixo.text(x, y, texto, ha=alinhamento, va=vertical, fontsize=tamanho,
              color=cor or TINTA_FRACA, zorder=3)
