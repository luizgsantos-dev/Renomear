"""Instalador/desinstalador embutido no próprio .exe.

Ao dar dois cliques no RenomeadorComprovantes.exe (sem argumentos), em vez de
começar a monitorar, aparece uma janela perguntando se é para instalar ou
desinstalar:

- Instalar: remove qualquer instalação anterior (desta ou de versões antigas),
  registra o .exe para iniciar sozinho no login do Windows com o argumento
  ``--monitorar`` e já inicia o monitoramento. A pasta onde o .exe está passa a
  ser a pasta de entrada dos comprovantes, e os renomeados vão para
  ``<pasta>\\Renomeados``.
- Desinstalar: para todos os processos do renomeador e remove todas as formas
  de inicialização automática usadas por versões antigas (atalho/.bat na
  pasta Inicializar, tarefa agendada do Windows e chave Run do registro).

Nada aqui precisa de administrador nem de PowerShell.
"""
from __future__ import annotations

import csv
import ctypes
import io
import os
import subprocess
import sys
import tempfile
import winreg
from pathlib import Path

NOME_APP = "Renomeador de Comprovantes"
NOME_REGISTRO = "RenomeadorComprovantes"
ARG_MONITORAR = "--monitorar"
CHAVE_RUN = r"Software\Microsoft\Windows\CurrentVersion\Run"
TAREFA_ANTIGA = "RenomeacaoComprovantes"
# Prefixos de nomes usados por qualquer versão (exe, atalhos, .bat, tarefa).
PREFIXOS = ("renomeador", "renomeacao", "renomeação")

_SEM_JANELA = getattr(subprocess, "CREATE_NO_WINDOW", 0)

# MessageBox
_MB_OK = 0x0
_MB_YESNOCANCEL = 0x3
_MB_ICONINFO = 0x40
_MB_ICONWARNING = 0x30
_MB_ICONQUESTION = 0x20
_MB_DEFBUTTON1 = 0x0
_IDYES = 6
_IDNO = 7


def _mensagem(texto: str, flags: int) -> int:
    return ctypes.windll.user32.MessageBoxW(None, texto, NOME_APP, flags)


def _caminho_exe() -> Path:
    return Path(sys.executable).resolve()


def _comando_inicializacao(exe: Path) -> str:
    return f'"{exe}" {ARG_MONITORAR}'


def _tem_prefixo(nome: str) -> bool:
    return nome.lower().startswith(PREFIXOS)


def _pastas_inicializar() -> list[Path]:
    pastas = []
    appdata = os.environ.get("APPDATA")
    if appdata:
        pastas.append(Path(appdata) / r"Microsoft\Windows\Start Menu\Programs\Startup")
    programdata = os.environ.get("PROGRAMDATA")
    if programdata:
        pastas.append(Path(programdata) / r"Microsoft\Windows\Start Menu\Programs\StartUp")
    return pastas


def _rodar(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd, capture_output=True, text=True, creationflags=_SEM_JANELA,
        encoding="mbcs", errors="replace",
    )


# ---------------------------------------------------------------- situação


def _valores_run() -> dict[str, str]:
    """Valores da chave Run do usuário que pertencem ao renomeador."""
    encontrados: dict[str, str] = {}
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, CHAVE_RUN) as chave:
            i = 0
            while True:
                try:
                    nome, valor, _ = winreg.EnumValue(chave, i)
                except OSError:
                    break
                i += 1
                if _tem_prefixo(nome) or "renomeador" in str(valor).lower():
                    encontrados[nome] = str(valor)
    except OSError:
        pass
    return encontrados


def _itens_inicializar_antigos() -> list[Path]:
    itens = []
    for pasta in _pastas_inicializar():
        try:
            itens.extend(p for p in pasta.iterdir() if _tem_prefixo(p.name))
        except OSError:
            continue
    return itens


def _tarefa_antiga_existe() -> bool:
    return _rodar(["schtasks", "/Query", "/TN", TAREFA_ANTIGA]).returncode == 0


def descrever_situacao(exe: Path) -> str:
    runs = _valores_run()
    atual = _comando_inicializacao(exe).lower()
    linhas = []
    if any(v.lower() == atual for v in runs.values()):
        linhas.append("INSTALADO nesta pasta.")
    outros = [v for v in runs.values() if v.lower() != atual]
    for v in outros:
        linhas.append(f"Instalado em outro local: {v}")
    if _itens_inicializar_antigos() or _tarefa_antiga_existe():
        linhas.append("Versão antiga detectada (será removida ao instalar/desinstalar).")
    return "\n".join(linhas) or "Não instalado."


# ---------------------------------------------------------------- remoção


def _processos_renomeador() -> list[int]:
    proprios = {os.getpid(), os.getppid()}
    saida = _rodar(["tasklist", "/FO", "CSV", "/NH"]).stdout
    pids = []
    for linha in csv.reader(io.StringIO(saida)):
        if len(linha) < 2 or not _tem_prefixo(linha[0]):
            continue
        try:
            pid = int(linha[1])
        except ValueError:
            continue
        if pid not in proprios:
            pids.append(pid)
    return pids


def desinstalar_tudo() -> list[str]:
    """Remove esta e todas as versões antigas. Retorna o que foi feito."""
    feito: list[str] = []

    # 1. Tarefa agendada (versão "rodando com Python"): para e remove.
    if _tarefa_antiga_existe():
        _rodar(["schtasks", "/End", "/TN", TAREFA_ANTIGA])
        if _rodar(["schtasks", "/Delete", "/TN", TAREFA_ANTIGA, "/F"]).returncode == 0:
            feito.append(f"Tarefa agendada '{TAREFA_ANTIGA}' removida.")

    # 2. Processos em execução (qualquer cópia do .exe, em qualquer pasta).
    pids = _processos_renomeador()
    for pid in pids:
        _rodar(["taskkill", "/F", "/T", "/PID", str(pid)])
    if pids:
        feito.append(f"{len(pids)} processo(s) do renomeador encerrado(s).")

    # 3. Chave Run do registro (versão atual).
    runs = _valores_run()
    if runs:
        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER, CHAVE_RUN, 0, winreg.KEY_SET_VALUE
            ) as chave:
                for nome in runs:
                    try:
                        winreg.DeleteValue(chave, nome)
                        feito.append(f"Inicialização automática removida: {runs[nome]}")
                    except OSError:
                        pass
        except OSError:
            pass

    # 4. Atalhos/.bat na pasta Inicializar (versão instalar.bat).
    for item in _itens_inicializar_antigos():
        try:
            item.unlink()
            feito.append(f"Removido da pasta Inicializar: {item.name}")
        except OSError:
            feito.append(f"NÃO consegui remover (precisa de administrador?): {item}")

    return feito


# ---------------------------------------------------------------- instalação


def iniciar_monitoramento(exe: Path) -> None:
    env = os.environ.copy()
    # Faz o .exe filho (PyInstaller onefile) extrair seus próprios arquivos em
    # vez de reaproveitar a pasta temporária deste processo, que some quando
    # este instalador fecha.
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    for var in ("_MEIPASS2", "_PYI_APPLICATION_HOME_DIR", "_PYI_ARCHIVE_FILE",
                "_PYI_PARENT_PROCESS_LEVEL"):
        env.pop(var, None)
    flags = (
        getattr(subprocess, "DETACHED_PROCESS", 0)
        | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        | _SEM_JANELA
    )
    subprocess.Popen(
        [str(exe), ARG_MONITORAR], cwd=str(exe.parent), env=env,
        creationflags=flags, close_fds=True,
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def instalar(exe: Path) -> list[str]:
    feito = desinstalar_tudo()
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, CHAVE_RUN) as chave:
        winreg.SetValueEx(
            chave, NOME_REGISTRO, 0, winreg.REG_SZ, _comando_inicializacao(exe)
        )
    (exe.parent / "Renomeados").mkdir(exist_ok=True)
    iniciar_monitoramento(exe)
    return feito


def _dentro_de_temp(exe: Path) -> bool:
    temp = Path(tempfile.gettempdir()).resolve()
    try:
        exe.relative_to(temp)
        return True
    except ValueError:
        return False


def executar() -> None:
    exe = _caminho_exe()
    pasta = exe.parent

    if _dentro_de_temp(exe):
        _mensagem(
            "Parece que o programa foi aberto de dentro de um arquivo .zip/.rar "
            "ou de uma pasta temporária.\n\n"
            "Copie o RenomeadorComprovantes.exe para a pasta onde os comprovantes "
            "chegam e abra ele de lá.",
            _MB_OK | _MB_ICONWARNING,
        )
        return

    situacao = descrever_situacao(exe)
    resposta = _mensagem(
        f"Pasta: {pasta}\n\n"
        f"Situação: {situacao}\n\n"
        "SIM  = Instalar: monitorar ESTA pasta e iniciar sozinho com o Windows.\n"
        "          Os comprovantes renomeados vão para a pasta \"Renomeados\" aqui dentro.\n\n"
        "NÃO = Desinstalar: parar o programa e remover esta e todas as versões antigas.\n\n"
        "CANCELAR = Sair sem mudar nada.",
        _MB_YESNOCANCEL | _MB_ICONQUESTION | _MB_DEFBUTTON1,
    )

    if resposta == _IDYES:
        feito = instalar(exe)
        detalhes = ("\n\nAntes de instalar:\n- " + "\n- ".join(feito)) if feito else ""
        _mensagem(
            "Instalado com sucesso e já está rodando!\n\n"
            f"Pasta monitorada: {pasta}\n"
            f"Renomeados em: {pasta / 'Renomeados'}\n\n"
            "Ele vai iniciar sozinho sempre que este usuário entrar no Windows."
            + detalhes,
            _MB_OK | _MB_ICONINFO,
        )
    elif resposta == _IDNO:
        feito = desinstalar_tudo()
        texto = (
            "Desinstalado.\n\n- " + "\n- ".join(feito)
            if feito
            else "Nada para desinstalar: nenhuma versão estava instalada ou rodando."
        )
        texto += (
            "\n\nAs pastas com comprovantes, a pasta \"Renomeados\" e o relatório "
            "NÃO foram apagados."
        )
        _mensagem(texto, _MB_OK | _MB_ICONINFO)
