from datetime import date
from decimal import Decimal

import pytest

from posicional import (
    Campo,
    ErroDeCampo,
    LarguraIncorreta,
    Layout,
    ler,
    ler_linha,
)

LAYOUT = Layout(
    nome="detalhe",
    largura=40,
    campos=(
        Campo("tipo", 0, 1, tipo="texto"),
        Campo("codigo", 1, 7, tipo="num"),
        Campo("nome", 7, 22, tipo="texto"),
        Campo("valor", 22, 32, tipo="decimal", decimais=2),
        Campo("vencimento", 32, 40, tipo="data"),
    ),
    discriminador=(0, 1),
    valor_discriminador="1",
)


def test_le_linha_completa():
    linha = "1" + "000042" + "MARIA SILVA    " + "0000012345" + "20260820"
    assert len(linha) == 40
    registro = ler_linha(LAYOUT, linha)
    assert registro == {
        "tipo": "1",
        "codigo": 42,
        "nome": "MARIA SILVA",
        "valor": Decimal("123.45"),
        "vencimento": date(2026, 8, 20),
    }


def test_decimal_nao_perde_centavo():
    linha = "1" + "000001" + "X".ljust(15) + "0000000010" + "20260101"
    registro = ler_linha(LAYOUT, linha)
    assert registro["valor"] == Decimal("0.10")
    assert isinstance(registro["valor"], Decimal)


def test_data_zerada_vira_none():
    linha = "1" + "000001" + "X".ljust(15) + "0000000100" + "00000000"
    assert ler_linha(LAYOUT, linha)["vencimento"] is None


def test_largura_errada_aponta_a_linha():
    with pytest.raises(LarguraIncorreta) as exc:
        ler_linha(LAYOUT, "1curta", 7)
    assert exc.value.linha == 7
    assert exc.value.esperada == 40


def test_campo_numerico_com_lixo_aponta_o_campo():
    linha = "1" + "00AB42" + "X".ljust(15) + "0000000100" + "20260101"
    with pytest.raises(ErroDeCampo) as exc:
        ler_linha(LAYOUT, linha, 3)
    assert exc.value.campo == "codigo"
    assert exc.value.linha == 3


def test_campo_obrigatorio_vazio():
    layout = Layout("x", largura=5, campos=(Campo("obr", 0, 5, obrigatorio=True),))
    with pytest.raises(ErroDeCampo, match="obrigatório"):
        ler_linha(layout, "     ")


def test_ler_roteia_por_discriminador():
    header = Layout(
        "header",
        largura=40,
        campos=(Campo("nome_arquivo", 1, 20),),
        discriminador=(0, 1),
        valor_discriminador="0",
    )
    linhas = [
        "0" + "ARQUIVO TESTE      " + " " * 20,
        "1" + "000007" + "JOAO".ljust(15) + "0000005000" + "20260315",
        "",
        "9" + " " * 39,
    ]
    lidos = list(ler(linhas, [header, LAYOUT]))
    assert len(lidos) == 2
    assert lidos[0][0].nome == "header"
    assert lidos[1][1]["codigo"] == 7
