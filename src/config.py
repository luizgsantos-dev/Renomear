from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


def _project_root() -> Path:
    # Empacotado com PyInstaller: __file__ aponta para a pasta temporária de
    # extração (sys._MEIPASS), não para onde o .exe realmente está. Os
    # arquivos de configuração (.env, relatório, logs) devem ficar ao lado
    # do .exe, não dentro dessa pasta temporária.
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


PROJECT_ROOT = _project_root()


@dataclass(frozen=True)
class Settings:
    pasta_entrada: Path
    pasta_saida: Path
    caminho_relatorio: Path
    caminho_log: Path
    intervalo_polling_segundos: int
    checks_estabilizacao: int


def carregar_configuracao(env_path: Path | None = None) -> Settings:
    """Monta as configurações.

    Empacotado (.exe): a pasta onde o .exe está É a pasta de entrada dos
    comprovantes, e tudo o mais fica dentro dela (``Renomeados``, relatório e
    logs). O ``.env`` é ignorado, para que o comportamento dependa só de onde
    o .exe foi colocado.

    Rodando com Python (desenvolvimento): o ``.env`` pode sobrescrever
    qualquer caminho; sem ele, usa a pasta do projeto como entrada.
    """
    if getattr(sys, "frozen", False):
        ambiente: dict[str, str] = {}
    else:
        load_dotenv(dotenv_path=env_path or (PROJECT_ROOT / ".env"))
        ambiente = dict(os.environ)

    pasta_entrada_str = ambiente.get("PASTA_ENTRADA", "")
    if not pasta_entrada_str or "PREENCHER" in pasta_entrada_str.upper():
        pasta_entrada = PROJECT_ROOT
    else:
        pasta_entrada = Path(pasta_entrada_str)

    pasta_saida = Path(ambiente.get("PASTA_SAIDA") or (pasta_entrada / "Renomeados"))
    caminho_relatorio = Path(
        ambiente.get("CAMINHO_RELATORIO")
        or (pasta_saida / "relatorio_processamento.xlsx")
    )
    caminho_log = Path(
        ambiente.get("CAMINHO_LOG") or (pasta_saida / "_logs" / "app.log")
    )

    return Settings(
        pasta_entrada=pasta_entrada,
        pasta_saida=pasta_saida,
        caminho_relatorio=caminho_relatorio,
        caminho_log=caminho_log,
        intervalo_polling_segundos=int(
            ambiente.get("INTERVALO_POLLING_SEGUNDOS") or "20"
        ),
        checks_estabilizacao=int(ambiente.get("CHECKS_ESTABILIZACAO") or "2"),
    )
