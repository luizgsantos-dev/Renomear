from __future__ import annotations

import re

from .base import BaseParser, ExtractedData

_RE_RECEBEDOR = re.compile(r"nome do recebedor:?\s*(.+)", re.IGNORECASE)
# Um layout do Itaú rotula o pagador como "nome do pagador:" (com dois-pontos),
# outro como só "nome" (sem dois-pontos, seguido direto do valor). O lookahead
# negativo evita que "nome" bata com a linha "nome do recebedor".
_RE_PAGADOR = re.compile(
    r"nome(?!\s+do\s+recebedor)(?:\s+do\s+pagador)?:?\s*(.+)", re.IGNORECASE
)
_RE_VALOR = re.compile(r"valor:?\s*R\$\s*([\d.,]+)", re.IGNORECASE)
_RE_DATA = re.compile(r"data da transfer[eê]ncia:?\s*(\d{2}/\d{2}/\d{4})", re.IGNORECASE)
_RE_MARCA_DAGUA = re.compile(r"VIVART(?=\d)|(?<=\d)VIVART", re.IGNORECASE)


class ItauTransferenciaParser(BaseParser):
    nome = "itau_transferencia"

    def detect(self, texto: str) -> bool:
        texto_lower = texto.lower()
        return "comprovante de transfer" in texto_lower and "sispag" in texto_lower

    def extract(self, texto: str) -> ExtractedData:
        avisos: list[str] = []

        m_nome = _RE_RECEBEDOR.search(texto)
        nome = m_nome.group(1).strip() if m_nome else None
        if not nome:
            avisos.append("nome do recebedor não encontrado")

        m_data = _RE_DATA.search(texto)
        data = m_data.group(1) if m_data else None
        if not data:
            avisos.append("data da transferência não encontrada")

        m_valor = _RE_VALOR.search(texto)
        valor = m_valor.group(1) if m_valor else None
        if not valor:
            avisos.append("valor não encontrado")

        m_pagador = _RE_PAGADOR.search(texto)
        empresa = (
            _RE_MARCA_DAGUA.sub("", m_pagador.group(1).strip()) if m_pagador else None
        )

        return ExtractedData(
            nome_recebedor=nome,
            data_pagamento=data,
            valor=valor,
            layout=self.nome,
            empresa_pagadora=empresa,
            avisos=avisos,
        )
