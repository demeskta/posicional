"""posicional — leitura e escrita de arquivos de largura fixa a partir de layout declarativo."""

from .erros import ErroDeCampo, ErroPosicional, LarguraIncorreta, LayoutInvalido
from .escritor import escrever, escrever_linha, formatar_campo
from .layout import Campo, Layout, carregar_layout, layout_de_dict
from .leitor import converter, ler, ler_linha

__version__ = "0.1.0"

__all__ = [
    "Campo",
    "Layout",
    "carregar_layout",
    "layout_de_dict",
    "ler",
    "ler_linha",
    "converter",
    "escrever",
    "escrever_linha",
    "formatar_campo",
    "ErroPosicional",
    "LayoutInvalido",
    "ErroDeCampo",
    "LarguraIncorreta",
]
