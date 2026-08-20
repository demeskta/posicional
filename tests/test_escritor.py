from datetime import date
from decimal import Decimal

from posicional import Campo, Layout, escrever_linha, ler_linha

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


def test_ida_e_volta_preserva_o_registro():
    original = {
        "tipo": "1",
        "codigo": 42,
        "nome": "MARIA SILVA",
        "valor": Decimal("123.45"),
        "vencimento": date(2026, 8, 20),
    }
    linha = escrever_linha(LAYOUT, original)
    assert len(linha) == 40
    assert ler_linha(LAYOUT, linha) == original


def test_numero_vai_com_zero_a_esquerda_texto_com_espaco_a_direita():
    linha = escrever_linha(LAYOUT, {"codigo": 7, "nome": "JOAO"})
    assert linha[1:7] == "000007"
    assert linha[7:22] == "JOAO".ljust(15)


def test_discriminador_entra_sozinho():
    assert escrever_linha(LAYOUT, {"codigo": 1})[0] == "1"


def test_texto_longo_e_truncado_na_largura():
    linha = escrever_linha(LAYOUT, {"nome": "NOME MUITO COMPRIDO QUE NAO CABE"})
    assert len(linha) == 40
    assert linha[7:22] == "NOME MUITO COMP"
