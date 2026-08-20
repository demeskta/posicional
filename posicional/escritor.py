"""Escrita: transforma dicionário em linha de largura fixa.

Serve para gerar arquivo de envio e, principalmente, para gerar massa de teste.
Poder fabricar um arquivo sintético que respeita o layout é o que permite
desenvolver e demonstrar sem tocar em dado de pessoa real.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date
from decimal import Decimal
from typing import Any

from .erros import ErroDeCampo
from .layout import Campo, Layout


def formatar_campo(campo: Campo, valor: Any) -> str:
    """Formata um valor na largura e no alinhamento que o campo exige."""
    if valor is None:
        return " " * campo.largura if campo.tipo == "texto" else "0" * campo.largura

    if campo.tipo == "texto":
        texto = str(valor)[: campo.largura]
        return texto.ljust(campo.largura)

    if campo.tipo == "num":
        texto = str(int(valor))
    elif campo.tipo == "decimal":
        centavos = int((Decimal(str(valor)) * (Decimal(10) ** campo.decimais)).to_integral_value())
        texto = str(centavos)
    elif campo.tipo == "data":
        if not isinstance(valor, date):
            raise ErroDeCampo(campo.nome, str(valor), "esperava um objeto date")
        texto = valor.strftime(campo.formato_data)
    else:
        raise ErroDeCampo(campo.nome, str(valor), f"tipo desconhecido: {campo.tipo}")

    if len(texto) > campo.largura:
        raise ErroDeCampo(campo.nome, texto, f"não cabe em {campo.largura} posições")
    return texto.rjust(campo.largura, "0")


def escrever_linha(layout: Layout, registro: dict[str, Any], preenchimento: str = " ") -> str:
    """Monta uma linha completa a partir de um registro."""
    linha = [preenchimento] * layout.largura

    for campo in layout.campos:
        texto = formatar_campo(campo, registro.get(campo.nome))
        linha[campo.inicio : campo.fim] = list(texto)

    # O discriminador vem depois dos campos, de propósito. O tipo de registro
    # costuma ser também um campo declarado no layout; se o chamador não passar
    # esse valor, o campo vazio apagaria a marca. Escrevendo por último, o
    # discriminador sempre vence — que é o comportamento correto: sem ele a
    # linha não é roteável na leitura.
    if layout.discriminador and layout.valor_discriminador:
        ini, _ = layout.discriminador
        for i, c in enumerate(layout.valor_discriminador):
            linha[ini + i] = c

    return "".join(linha)


def escrever(layout: Layout, registros: Iterable[dict[str, Any]]) -> Iterable[str]:
    """Gera as linhas de um conjunto de registros."""
    for registro in registros:
        yield escrever_linha(layout, registro)
