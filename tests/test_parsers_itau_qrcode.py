from pathlib import Path

from src.parsers import escolher_parser
from src.pdf_text import extrair_texto

FIXTURE = Path(__file__).parent / "fixtures" / "exemplo_itau_qrcode.pdf"


def test_reconhece_layout_itau_qrcode():
    texto = extrair_texto(FIXTURE)
    parser = escolher_parser(texto)
    assert parser is not None
    assert parser.nome == "itau_qrcode"


def test_extrai_campos_itau_qrcode():
    texto = extrair_texto(FIXTURE)
    parser = escolher_parser(texto)
    dados = parser.extract(texto)

    assert dados.nome_recebedor == "ON DO REGISTRO CIVIL DO BRASIL"
    assert dados.data_pagamento == "21/07/2026"
    assert dados.valor == "30,45"
    assert dados.empresa_pagadora == "G400 JARDIM DAS AMERICAS EMPRE"
    assert dados.avisos == []
