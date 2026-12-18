from src.naming import (
    deduplicar,
    formatar_nome_recebedor,
    identificar_empresa,
    montar_nome,
    sanitizar_nome,
)


def test_montar_nome_com_todos_campos():
    nome = montar_nome("03/07/2026", "Midiograf Personale", "5.580,00")
    assert nome == "03.07.2026 - MIDIOGRAF PERSONALE - 5.580,00.pdf"


def test_montar_nome_maiusculas_independente_da_entrada():
    nome = montar_nome("14/07/2026", "La Vita Gestao Ocupacional", "35,00")
    assert nome == "14.07.2026 - LA VITA - 35,00.pdf"


def test_montar_nome_com_campos_ausentes():
    nome = montar_nome(None, None, None)
    assert nome == "DESCONHECIDO - DESCONHECIDO - DESCONHECIDO.pdf"


def test_sanitizar_remove_caracteres_invalidos():
    assert sanitizar_nome('A/B:C*D?E"F<G>H|I') == "ABCDEFGHI"


def test_sanitizar_colapsa_espacos():
    assert sanitizar_nome("  Nome   Com   Espaços  ") == "Nome Com Espaços"


def test_deduplicar_gera_sufixo_incremental(tmp_path):
    base = tmp_path / "arquivo.pdf"
    base.write_bytes(b"")
    (tmp_path / "arquivo (2).pdf").write_bytes(b"")

    resultado = deduplicar(base)

    assert resultado == tmp_path / "arquivo (3).pdf"


def test_deduplicar_mantem_caminho_se_nao_existe(tmp_path):
    caminho = tmp_path / "novo.pdf"
    assert deduplicar(caminho) == caminho


def test_formatar_nome_recebedor_trunca_em_duas_palavras():
    assert formatar_nome_recebedor("Parcela Express Servicos Digitais") == "PARCELA EXPRESS"


def test_formatar_nome_recebedor_mantem_nome_curto():
    assert formatar_nome_recebedor("Vivo MT") == "VIVO MT"


def test_formatar_nome_recebedor_remove_cnpj_no_inicio():
    assert formatar_nome_recebedor("12.345.678/0001-99 Vivo MT") == "VIVO MT"


def test_formatar_nome_recebedor_remove_cnpj_no_fim():
    assert formatar_nome_recebedor("Vivo MT 12.345.678/0001-99") == "VIVO MT"


def test_formatar_nome_recebedor_remove_cpf_sem_formatacao():
    assert formatar_nome_recebedor("12345678900 Vivo MT") == "VIVO MT"


def test_formatar_nome_recebedor_remove_raiz_de_cnpj_no_inicio():
    assert formatar_nome_recebedor("64.801.271 Jaime Jackson Leite") == "JAIME JACKSON"


def test_formatar_nome_recebedor_mantem_digitos_curtos_do_nome():
    assert formatar_nome_recebedor("3M do Brasil") == "3M DO"


def test_identificar_empresa_reconhece_codigo_g():
    assert identificar_empresa("G400 JARDIM DAS AMERICAS EMPRE") == "G400"


def test_identificar_empresa_ignora_marca_dagua_vivart():
    assert identificar_empresa("GVIVART500 BOSQUE DA SAUDE EMP") == "G500"


def test_identificar_empresa_ignora_marca_dagua_vivart_apos_digitos():
    assert identificar_empresa("G300VIVART JARDIM DAS AMERICAS") == "G300"


def test_identificar_empresa_reconhece_ab_imobiliaria():
    assert identificar_empresa("AB IMOBILIARIA LTDA") == "AB Imobiliária"


def test_identificar_empresa_reconhece_vivart():
    assert identificar_empresa("VIVART ENGENHARIA LTDA") == "Vivart"


def test_identificar_empresa_desconhecida_usa_nome_proprio():
    assert identificar_empresa("G800 PECUARIA LTDA") == "G800 PECUARIA LTDA"


def test_identificar_empresa_sem_pagador_e_desconhecido():
    assert identificar_empresa(None) == "DESCONHECIDO"
