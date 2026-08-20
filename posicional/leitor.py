"""Leitura: transforma linha de largura fixa em dicionário tipado."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from .erros import ErroDeCampo, LarguraIncorreta
from .layout import Campo, Layout


def converter(campo: Campo, bruto: str, linha_num: int | None = None) -> Any:
    """Converte o pedaço bruto da linha para o tipo declarado no campo."""
    texto = bruto.strip()

    if not texto:
        if campo.obrigatorio:
            raise ErroDeCampo(campo.nome, bruto, "campo obrigatório vazio", linha_num)
        return None

    if campo.tipo == "texto":
        return texto

    if campo.tipo == "num":
        if not texto.isdigit():
            raise ErroDeCampo(campo.nome, bruto, "esperava apenas dígitos", linha_num)
        return int(texto)

    if campo.tipo == "decimal":
        # Convenção universal em arquivo posicional: o valor vem sem separador
        # e as últimas N casas são a parte decimal. Decimal, não float —
        # dinheiro em float rende diferença de centavo na conciliação.
        if not texto.isdigit():
            raise ErroDeCampo(campo.nome, bruto, "esperava apenas dígitos", linha_num)
        return Decimal(texto) / (Decimal(10) ** campo.decimais)

    if campo.tipo == "data":
        # Data zerada é a forma de dizer "sem data" em praticamente todo layout.
        if set(texto) == {"0"}:
            return None
        try:
            return datetime.strptime(texto, campo.formato_data).date()
        except ValueError as e:
            raise ErroDeCampo(campo.nome, bruto, f"data inválida ({e})", linha_num) from e

    raise ErroDeCampo(campo.nome, bruto, f"tipo desconhecido: {campo.tipo}", linha_num)


def ler_linha(layout: Layout, linha: str, linha_num: int | None = None) -> dict[str, Any]:
    """Lê uma linha inteira segundo o layout."""
    linha = linha.rstrip("\r\n")

    if len(linha) != layout.largura:
        # Linha curta costuma ser truncamento no transporte; linha longa,
        # layout errado. Os dois merecem parar a leitura.
        raise LarguraIncorreta(layout.largura, len(linha), linha_num or 0)

    return {
        campo.nome: converter(campo, linha[campo.inicio : campo.fim], linha_num)
        for campo in layout.campos
    }


def ler(
    origem: str | Path | Iterable[str],
    layouts: Layout | Iterable[Layout],
    *,
    encoding: str = "latin-1",
    ignorar_vazias: bool = True,
) -> Iterator[tuple[Layout, dict[str, Any]]]:
    """Percorre o arquivo devolvendo (layout que casou, registro lido).

    Aceita vários layouts: em arquivo com header, detalhe e trailer, cada linha
    é roteada pelo discriminador. Linha que não casa com nenhum layout é pulada
    silenciosamente — é o comportamento certo para os filler e brancos que
    aparecem no fim de arquivo gerado por mainframe.

    O encoding padrão é latin-1 porque é o que sai de mainframe brasileiro.
    """
    if isinstance(layouts, Layout):
        layouts = [layouts]
    layouts = list(layouts)

    if isinstance(origem, (str, Path)):
        with open(origem, encoding=encoding) as fh:
            yield from _percorrer(fh, layouts, ignorar_vazias)
    else:
        yield from _percorrer(origem, layouts, ignorar_vazias)


def _percorrer(
    linhas: Iterable[str], layouts: list[Layout], ignorar_vazias: bool
) -> Iterator[tuple[Layout, dict[str, Any]]]:
    for numero, linha in enumerate(linhas, start=1):
        crua = linha.rstrip("\r\n")
        if ignorar_vazias and not crua.strip():
            continue
        for layout in layouts:
            if layout.casa_com(crua):
                yield layout, ler_linha(layout, crua, numero)
                break
