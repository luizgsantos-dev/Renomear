from __future__ import annotations

import re

from .base import BaseParser, ExtractedData

_RE_RECEBEDOR = re.compile(r"nome do recebedor:\s*(.+)", re.IGNORECASE)
_RE_PAGADOR = re.compile(r"nome do pagador:\s*(.+)", re.IGNORECASE)
_RE_VALOR = re.compile(r"valor da transa[cç][aã]o:\s*([\d.,]+)", re.IGNORECASE)
_RE_DATA = re.compile(r"Pagamento efetuado em\s+(\d{2}/\d{2}/\d{4})", re.IGNORECASE)
_RE_MARCA_DAGUA = re.compile(r"VIVART(?=\d)|(?<=\d)VIVART", re.IGNORECASE)


class ItauQrCodeParser(BaseParser):
    nome = "itau_qrcode"

    def detect(self, texto: str) -> bool:
        return "Comprovante de pagamento QR Code" in texto and "Sispag" in texto

    def extract(self, texto: str) -> ExtractedData:
        avisos: list[str] = []

        m_nome = _RE_RECEBEDOR.search(texto)
        nome = m_nome.group(1).strip() if m_nome else None
        if not nome:
            avisos.append("nome do recebedor não encontrado")

        m_data = _RE_DATA.search(texto)
        data = m_data.group(1) if m_data else None
        if not data:
            avisos.append("data do pagamento não encontrada")

        m_valor = _RE_VALOR.search(texto)
        valor = m_valor.group(1) if m_valor else None
        if not valor:
            avisos.append("valor da transação não encontrado")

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
