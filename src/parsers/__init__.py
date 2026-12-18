from __future__ import annotations

from .base import BaseParser, ExtractedData
from .inter_boleto import InterBoletoParser
from .inter_concessionaria import InterConcessionariaParser
from .inter_pix import InterPixParser
from .itau_boleto import ItauBoletoParser
from .itau_concessionaria import ItauConcessionariaParser
from .itau_qrcode import ItauQrCodeParser
from .itau_transferencia import ItauTransferenciaParser
from .paggo_pix import PaggoPixParser

PARSERS: list[BaseParser] = [
    ItauBoletoParser(),
    ItauConcessionariaParser(),
    ItauTransferenciaParser(),
    ItauQrCodeParser(),
    InterPixParser(),
    InterBoletoParser(),
    InterConcessionariaParser(),
    PaggoPixParser(),
]


def escolher_parser(texto: str) -> BaseParser | None:
    for parser in PARSERS:
        if parser.detect(texto):
            return parser
    return None


__all__ = ["BaseParser", "ExtractedData", "PARSERS", "escolher_parser"]
