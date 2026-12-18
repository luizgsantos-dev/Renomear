from pathlib import Path

from src.parsers import escolher_parser
from src.pdf_text import extrair_texto

FIXTURE = Path(__file__).parent / "fixtures" / "exemplo_itau_transferencia.pdf"
FIXTURE_V2 = Path(__file__).parent / "fixtures" / "exemplo_itau_transferencia_v2.pdf"


def test_reconhece_layout_itau_transferencia():
    texto = extrair_texto(FIXTURE)
    parser = escolher_parser(texto)
    assert parser is not None
    assert parser.nome == "itau_transferencia"


def test_extrai_campos_itau_transferencia():
    texto = extrair_texto(FIXTURE)
    parser = escolher_parser(texto)
    dados = parser.extract(texto)

    assert dados.nome_recebedor == "AJM CONSTRUCAO"
    assert dados.data_pagamento == "21/07/2026"
    assert dados.valor == "18.701,66"
    assert dados.empresa_pagadora == "G400 JARDIM DAS AMERICAS EMPRE"
    assert dados.avisos == []


def test_reconhece_layout_itau_transferencia_v2():
    texto = extrair_texto(FIXTURE_V2)
    parser = escolher_parser(texto)
    assert parser is not None
    assert parser.nome == "itau_transferencia"


def test_extrai_campos_itau_transferencia_v2():
    texto = extrair_texto(FIXTURE_V2)
    parser = escolher_parser(texto)
    dados = parser.extract(texto)

    assert dados.nome_recebedor == "VAVA LOCACAO E VENDAS DE EQUIP"
    assert dados.data_pagamento == "29/07/2026"
    assert dados.valor == "9.450,00"
    assert dados.empresa_pagadora == "G400 JARDIM DAS AMERICAS EMPRE"
    assert dados.avisos == []
