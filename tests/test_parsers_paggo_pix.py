from pathlib import Path

from src.naming import montar_nome
from src.parsers import escolher_parser
from src.pdf_text import extrair_texto

FIXTURE = Path(__file__).parent / "fixtures" / "exemplo_paggo_pix.pdf"


def test_reconhece_layout_paggo_pix():
    texto = extrair_texto(FIXTURE)
    parser = escolher_parser(texto)
    assert parser is not None
    assert parser.nome == "paggo_pix"


def test_extrai_campos_paggo_pix():
    texto = extrair_texto(FIXTURE)
    parser = escolher_parser(texto)
    dados = parser.extract(texto)

    assert dados.nome_recebedor == "64.801.271 JAIME JACKSON LEITE DOS ANJOS"
    assert dados.data_pagamento == "09/10/2026"
    assert dados.valor == "140,42"
    assert (
        dados.empresa_pagadora
        == "G400 Jardim das Americas Empreendimento Imobiliario Spe LTDA"
    )
    assert dados.avisos == []


def test_monta_nome_final_paggo_pix():
    texto = extrair_texto(FIXTURE)
    dados = escolher_parser(texto).extract(texto)

    nome = montar_nome(dados.data_pagamento, dados.nome_recebedor, dados.valor)

    assert nome == "09.10.2026 - JAIME JACKSON - 140,42.pdf"
