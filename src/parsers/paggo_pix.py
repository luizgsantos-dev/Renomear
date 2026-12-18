from __future__ import annotations

import re

from .base import BaseParser, ExtractedData

# O comprovante traz data e hora na linha logo abaixo do título "Pix Enviado"
# (ex.: "09/10/2026 - 11:40"), com os separadores vindo como caractere nulo na
# extração de texto — por isso só a data é capturada.
_RE_DATA = re.compile(r"Pix\s+Enviado\s*\n\s*(\d{2}/\d{2}/\d{4})", re.IGNORECASE)
_RE_VALOR = re.compile(r"^Valor\s*\n\s*R\$\s*([\d.,]+)", re.IGNORECASE | re.MULTILINE)
# Dentro dos blocos "Dados do Recebedor" / "Dados do Pagador" o nome vem na
# linha seguinte aos rótulos "Para" e "De", que ficam sozinhos na linha.
_RE_PARA = re.compile(r"^Para\s*\n(.+)$", re.IGNORECASE | re.MULTILINE)
_RE_DE = re.compile(r"^De\s*\n(.+)$", re.IGNORECASE | re.MULTILINE)


class PaggoPixParser(BaseParser):
    nome = "paggo_pix"

    def detect(self, texto: str) -> bool:
        texto_lower = texto.lower()
        return "paggo" in texto_lower and "pix enviado" in texto_lower

    def extract(self, texto: str) -> ExtractedData:
        avisos: list[str] = []

        nome = _buscar_no_bloco(texto, "Dados do Recebedor", _RE_PARA)
        if not nome:
            avisos.append("recebedor (Para) não encontrado")

        m_data = _RE_DATA.search(texto)
        data = m_data.group(1) if m_data else None
        if not data:
            avisos.append("data do pagamento não encontrada")

        m_valor = _RE_VALOR.search(texto)
        valor = m_valor.group(1) if m_valor else None
        if not valor:
            avisos.append("valor não encontrado")

        empresa = _buscar_no_bloco(texto, "Dados do Pagador", _RE_DE)

        return ExtractedData(
            nome_recebedor=nome,
            data_pagamento=data,
            valor=valor,
            layout=self.nome,
            empresa_pagadora=empresa,
            avisos=avisos,
        )


def _buscar_no_bloco(texto: str, titulo: str, padrao: re.Pattern[str]) -> str | None:
    idx = texto.find(titulo)
    if idx == -1:
        return None
    m = padrao.search(texto, idx)
    return m.group(1).strip() if m else None
