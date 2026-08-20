"""Erros da biblioteca.

Todo erro carrega onde aconteceu — linha e campo — porque arquivo posicional
quebra em um campo específico de uma linha específica, e a mensagem "erro ao
converter" sem coordenada não ajuda ninguém às duas da manhã.
"""
from __future__ import annotations


class ErroPosicional(Exception):
    """Base de todos os erros da biblioteca."""


class LayoutInvalido(ErroPosicional):
    """O layout em si está mal formado — antes mesmo de ler qualquer arquivo."""


class ErroDeCampo(ErroPosicional):
    """Um campo não pôde ser convertido para o tipo declarado."""

    def __init__(self, campo: str, valor: str, motivo: str, linha: int | None = None):
        self.campo = campo
        self.valor = valor
        self.motivo = motivo
        self.linha = linha
        onde = f"linha {linha}, " if linha is not None else ""
        super().__init__(f"{onde}campo {campo!r}: {motivo} (valor bruto: {valor!r})")


class LarguraIncorreta(ErroPosicional):
    """A linha não tem a largura que o layout declara."""

    def __init__(self, esperada: int, encontrada: int, linha: int):
        self.esperada = esperada
        self.encontrada = encontrada
        self.linha = linha
        super().__init__(
            f"linha {linha}: esperava {esperada} caracteres, encontrou {encontrada}"
        )
