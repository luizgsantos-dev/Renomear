from __future__ import annotations

import re
from pathlib import Path

DESCONHECIDO = "DESCONHECIDO"

_RE_CARACTERES_INVALIDOS = re.compile(r'[\\/:*?"<>|]')
_RE_ESPACOS = re.compile(r"\s+")

# CNPJ (14 dígitos) e CPF (11 dígitos) do fornecedor, formatados ou não,
# às vezes aparecem grudados no nome extraído do PDF (antes, no meio ou
# depois do nome). Removidos antes de sanitizar porque a sanitização tira
# a barra do CNPJ e quebraria o padrão.
_RE_CNPJ = re.compile(r"\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}")
_RE_CPF = re.compile(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}")
# Comprovantes Pix trazem o nome de MEI prefixado pela raiz do CNPJ, só os 8
# primeiros dígitos e sempre pontuada (ex.: "64.801.271 JAIME JACKSON"). Os
# pontos são exigidos para não remover números que fazem parte do nome.
_RE_CNPJ_RAIZ = re.compile(r"\d{2}\.\d{3}\.\d{3}(?!\d)")


def sanitizar_nome(texto: str) -> str:
    texto = _RE_CARACTERES_INVALIDOS.sub("", texto)
    texto = _RE_ESPACOS.sub(" ", texto).strip(" .")
    return texto or DESCONHECIDO


def remover_documento(texto: str) -> str:
    texto = _RE_CNPJ.sub(" ", texto)
    texto = _RE_CPF.sub(" ", texto)
    texto = _RE_CNPJ_RAIZ.sub(" ", texto)
    return texto


def formatar_data(data: str | None) -> str:
    if not data:
        return DESCONHECIDO
    return data.replace("/", ".")


def formatar_nome_recebedor(nome: str | None) -> str:
    if not nome:
        return DESCONHECIDO
    nome_sem_documento = remover_documento(nome)
    nome_sanitizado = sanitizar_nome(nome_sem_documento.upper())
    if nome_sanitizado == DESCONHECIDO:
        return DESCONHECIDO
    primeiras_palavras = nome_sanitizado.split(" ")[:2]
    return " ".join(primeiras_palavras)


# Empresas do grupo que pagam os comprovantes. A ordem importa: os códigos
# "Gxxx" e "AB Imobiliária" são checados antes de "Vivart" porque alguns PDFs
# (layout "Comprovante de Transferência") têm uma marca d'água "VIVART" que se
# mistura ao texto extraído bem em cima do código da empresa (ex.: o texto
# extraído vira "GVIVART500" em vez de "G500").
_RE_MARCA_DAGUA_VIVART = re.compile(r"VIVART(?=\d)|(?<=\d)VIVART", re.IGNORECASE)

_PADROES_EMPRESA: list[tuple[str, re.Pattern[str]]] = [
    ("G300", re.compile(r"\bG\s*300\b", re.IGNORECASE)),
    ("G400", re.compile(r"\bG\s*400\b", re.IGNORECASE)),
    ("G500", re.compile(r"\bG\s*500\b", re.IGNORECASE)),
    ("G600", re.compile(r"\bG\s*600\b", re.IGNORECASE)),
    ("G1000", re.compile(r"\bG\s*1000\b", re.IGNORECASE)),
    ("AB Imobiliária", re.compile(r"AB\s*IMOBILI", re.IGNORECASE)),
    ("Vivart", re.compile(r"VIVART", re.IGNORECASE)),
]


def identificar_empresa(nome_pagador: str | None) -> str:
    if not nome_pagador:
        return DESCONHECIDO
    texto = _RE_MARCA_DAGUA_VIVART.sub("", nome_pagador)
    for rotulo, padrao in _PADROES_EMPRESA:
        if padrao.search(texto):
            return rotulo
    return sanitizar_nome(texto.upper())


def formatar_valor(valor: str | None) -> str:
    if not valor:
        return DESCONHECIDO
    return valor


def montar_nome(
    data: str | None, nome_recebedor: str | None, valor: str | None
) -> str:
    data_fmt = formatar_data(data)
    nome_fmt = formatar_nome_recebedor(nome_recebedor)
    valor_fmt = formatar_valor(valor)
    return f"{data_fmt} - {nome_fmt} - {valor_fmt}.pdf"


def deduplicar(caminho: Path) -> Path:
    if not caminho.exists():
        return caminho
    base, sufixo = caminho.stem, caminho.suffix
    contador = 2
    while True:
        candidato = caminho.with_name(f"{base} ({contador}){sufixo}")
        if not candidato.exists():
            return candidato
        contador += 1
