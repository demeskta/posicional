"""O layout: a descrição declarativa de um arquivo de largura fixa.

A tese da biblioteca está aqui. Layout é *dado*, não código. Quando a
processadora move um campo três posições para a direita, você edita um JSON —
não sai caçando fatia de string espalhada por um parser de mil linhas.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from typing import Any, Literal

from .erros import LayoutInvalido

Tipo = Literal["texto", "num", "decimal", "data"]


@dataclass(frozen=True)
class Campo:
    """Um campo do registro.

    `inicio` é 0-based e inclusivo, `fim` é exclusivo — a mesma convenção do
    slice de Python, para não precisar somar ou subtrair 1 mentalmente.
    Especificações de banco costumam vir 1-based; `Campo.de_posicao_1` converte.
    """

    nome: str
    inicio: int
    fim: int
    tipo: Tipo = "texto"
    decimais: int = 0
    formato_data: str = "%Y%m%d"
    obrigatorio: bool = False
    sensivel: bool = False
    descricao: str = ""

    def __post_init__(self) -> None:
        if self.fim <= self.inicio:
            raise LayoutInvalido(
                f"campo {self.nome!r}: fim ({self.fim}) deve ser maior que inicio ({self.inicio})"
            )
        if self.tipo == "decimal" and self.decimais <= 0:
            raise LayoutInvalido(
                f"campo {self.nome!r}: tipo decimal exige 'decimais' maior que zero"
            )

    @classmethod
    def de_posicao_1(cls, nome: str, de: int, ate: int, **kw: Any) -> Campo:
        """Cria a partir da notação 1-based e inclusiva das especificações."""
        return cls(nome=nome, inicio=de - 1, fim=ate, **kw)

    @property
    def largura(self) -> int:
        return self.fim - self.inicio


@dataclass(frozen=True)
class Layout:
    """Um tipo de registro dentro do arquivo."""

    nome: str
    largura: int
    campos: tuple[Campo, ...]
    discriminador: tuple[int, int] | None = None
    valor_discriminador: str | None = None
    descricao: str = ""

    def __post_init__(self) -> None:
        if not self.campos:
            raise LayoutInvalido(f"layout {self.nome!r} não tem campos")

        for campo in self.campos:
            if campo.fim > self.largura:
                raise LayoutInvalido(
                    f"layout {self.nome!r}: campo {campo.nome!r} termina em {campo.fim}, "
                    f"além da largura declarada ({self.largura})"
                )

        vistos: dict[str, Campo] = {}
        for campo in self.campos:
            if campo.nome in vistos:
                raise LayoutInvalido(f"layout {self.nome!r}: campo {campo.nome!r} duplicado")
            vistos[campo.nome] = campo

        # Sobreposição quase sempre é erro de digitação na conversão da
        # especificação. Melhor descobrir aqui do que com dado trocado em produção.
        ordenados = sorted(self.campos, key=lambda c: c.inicio)
        for anterior, seguinte in pairwise(ordenados):
            if seguinte.inicio < anterior.fim:
                raise LayoutInvalido(
                    f"layout {self.nome!r}: {anterior.nome!r} [{anterior.inicio}:{anterior.fim}] "
                    f"e {seguinte.nome!r} [{seguinte.inicio}:{seguinte.fim}] se sobrepõem"
                )

    def casa_com(self, linha: str) -> bool:
        """Diz se esta linha é deste tipo de registro."""
        if self.discriminador is None or self.valor_discriminador is None:
            return True
        ini, fim = self.discriminador
        return linha[ini:fim] == self.valor_discriminador

    @property
    def lacunas(self) -> tuple[tuple[int, int], ...]:
        """Trechos da linha que nenhum campo cobre — normalmente filler."""
        buracos: list[tuple[int, int]] = []
        cursor = 0
        for campo in sorted(self.campos, key=lambda c: c.inicio):
            if campo.inicio > cursor:
                buracos.append((cursor, campo.inicio))
            cursor = max(cursor, campo.fim)
        if cursor < self.largura:
            buracos.append((cursor, self.largura))
        return tuple(buracos)


def carregar_layout(caminho: str | Path) -> Layout:
    """Lê um layout de um arquivo JSON."""
    dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
    return layout_de_dict(dados)


def layout_de_dict(dados: dict[str, Any]) -> Layout:
    """Constrói um Layout a partir de um dicionário já carregado."""
    try:
        campos_brutos = dados["campos"]
    except KeyError as e:
        raise LayoutInvalido("layout sem a chave 'campos'") from e

    base_1 = dados.get("base_1", False)
    campos = []
    for bruto in campos_brutos:
        bruto = dict(bruto)
        nome = bruto.pop("nome")
        if base_1:
            campos.append(Campo.de_posicao_1(nome, bruto.pop("de"), bruto.pop("ate"), **bruto))
        else:
            campos.append(Campo(nome=nome, **bruto))

    disc = dados.get("discriminador")
    return Layout(
        nome=dados.get("nome", "sem-nome"),
        largura=dados["largura"],
        campos=tuple(campos),
        discriminador=tuple(disc) if disc else None,
        valor_discriminador=dados.get("valor_discriminador"),
        descricao=dados.get("descricao", ""),
    )
