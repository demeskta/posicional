import pytest

from posicional import Campo, Layout, LayoutInvalido, layout_de_dict


def test_campo_calcula_largura():
    assert Campo("nome", 0, 30).largura == 30


def test_campo_base_1_converte_para_slice():
    campo = Campo.de_posicao_1("cpf", de=18, ate=28)
    assert (campo.inicio, campo.fim) == (17, 28)
    assert campo.largura == 11


def test_campo_rejeita_fim_antes_do_inicio():
    with pytest.raises(LayoutInvalido):
        Campo("ruim", 10, 5)


def test_decimal_exige_casas():
    with pytest.raises(LayoutInvalido):
        Campo("valor", 0, 10, tipo="decimal")


def test_layout_rejeita_campo_fora_da_largura():
    with pytest.raises(LayoutInvalido, match="além da largura"):
        Layout("teste", largura=10, campos=(Campo("estoura", 0, 20),))


def test_layout_rejeita_sobreposicao():
    with pytest.raises(LayoutInvalido, match="se sobrepõem"):
        Layout("teste", largura=20, campos=(Campo("a", 0, 10), Campo("b", 5, 15)))


def test_layout_rejeita_nome_duplicado():
    with pytest.raises(LayoutInvalido, match="duplicado"):
        Layout("teste", largura=20, campos=(Campo("a", 0, 5), Campo("a", 5, 10)))


def test_layout_aponta_lacunas():
    layout = Layout("teste", largura=30, campos=(Campo("a", 0, 5), Campo("b", 10, 20)))
    assert layout.lacunas == ((5, 10), (20, 30))


def test_discriminador_roteia_a_linha():
    detalhe = Layout(
        "detalhe",
        largura=5,
        campos=(Campo("x", 1, 5),),
        discriminador=(0, 1),
        valor_discriminador="1",
    )
    assert detalhe.casa_com("1ABCD")
    assert not detalhe.casa_com("9ABCD")


def test_layout_de_dict_com_base_1():
    layout = layout_de_dict(
        {
            "nome": "exemplo",
            "largura": 20,
            "base_1": True,
            "campos": [{"nome": "codigo", "de": 1, "ate": 5, "tipo": "num"}],
        }
    )
    assert layout.campos[0].inicio == 0
    assert layout.campos[0].fim == 5
