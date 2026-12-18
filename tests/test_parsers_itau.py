from pathlib import Path

from src.parsers import escolher_parser
from src.pdf_text import extrair_texto

FIXTURE = Path(__file__).parent / "fixtures" / "exemplo_itau_boleto.pdf"
FIXTURE_BENEFICIARIO_FINAL = (
    Path(__file__).parent / "fixtures" / "exemplo_itau_boleto_beneficiario_final.pdf"
)


def test_reconhece_layout_itau_boleto():
    texto = extrair_texto(FIXTURE)
    parser = escolher_parser(texto)
    assert parser is not None
    assert parser.nome == "itau_boleto"


def test_extrai_campos_itau_boleto():
    texto = extrair_texto(FIXTURE)
    parser = escolher_parser(texto)
    dados = parser.extract(texto)

    assert dados.nome_recebedor == "MIDIOGRAF PERSONALE"
    assert dados.data_pagamento == "03/07/2026"
    assert dados.valor == "5.580,00"
    assert dados.empresa_pagadora == "VIVART ENGENHARIA LTDA"
    assert dados.avisos == []


def test_extrai_data_pagamento_com_beneficiario_final():
    # Quando o comprovante tem "Beneficiário Final" (pagamento por conta de
    # terceiros), o nome/CNPJ dele entra na mesma linha da data de pagamento,
    # o que já quebrou a extração da data antes dessa correção.
    texto = extrair_texto(FIXTURE_BENEFICIARIO_FINAL)
    parser = escolher_parser(texto)
    dados = parser.extract(texto)

    assert dados.nome_recebedor == "ALMOB SISTEMAS LTDA"
    assert dados.data_pagamento == "21/07/2026"
    assert dados.valor == "450,00"
    assert dados.empresa_pagadora == "G400 JARDIM DAS AMERICAS EMPRE"
    assert dados.avisos == []
