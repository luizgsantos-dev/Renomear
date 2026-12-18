from pathlib import Path

from src import config


def test_exe_usa_propria_pasta_como_entrada(monkeypatch, tmp_path):
    monkeypatch.setattr(config.sys, "frozen", True, raising=False)
    monkeypatch.setattr(config, "PROJECT_ROOT", tmp_path)
    # Mesmo com variáveis definidas, o .exe ignora .env/ambiente.
    monkeypatch.setenv("PASTA_ENTRADA", r"C:\outra\pasta")

    cfg = config.carregar_configuracao()

    assert cfg.pasta_entrada == tmp_path
    assert cfg.pasta_saida == tmp_path / "Renomeados"
    assert cfg.caminho_relatorio == tmp_path / "Renomeados" / "relatorio_processamento.xlsx"
    assert cfg.caminho_log == tmp_path / "Renomeados" / "_logs" / "app.log"
    assert cfg.intervalo_polling_segundos == 20
    assert cfg.checks_estabilizacao == 2


def test_dev_respeita_env(monkeypatch, tmp_path):
    monkeypatch.delattr(config.sys, "frozen", raising=False)
    env = tmp_path / ".env"
    env.write_text("PASTA_ENTRADA=C:\\entrada\n", encoding="utf-8")
    for var in ("PASTA_ENTRADA", "PASTA_SAIDA", "CAMINHO_RELATORIO", "CAMINHO_LOG"):
        monkeypatch.delenv(var, raising=False)

    cfg = config.carregar_configuracao(env)

    assert cfg.pasta_entrada == Path(r"C:\entrada")
    assert cfg.pasta_saida == Path(r"C:\entrada") / "Renomeados"
