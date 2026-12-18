# Renomeação automática de comprovantes bancários

Monitora uma pasta em segundo plano, extrai data de pagamento, recebedor e
valor de cada comprovante em PDF, e move o arquivo já renomeado para
`Renomeados\<EMPRESA>\`, no padrão:

```
DD.MM.AAAA - RECEBEDOR EM MAIÚSCULAS - VALOR,00.pdf
```

Bancos/layouts suportados hoje:
- **Itaú** — comprovante de pagamento de boleto via Sispag (`src/parsers/itau_boleto.py`)
- **Itaú** — comprovante de pagamento de concessionárias via Sispag, ex. contas de telefone/energia (`src/parsers/itau_concessionaria.py`)
- **Itaú** — comprovante de transferência via Sispag (`src/parsers/itau_transferencia.py`)
- **Itaú** — comprovante de pagamento por QR Code via Sispag (`src/parsers/itau_qrcode.py`)
- **Banco Inter** — Pix enviado (`src/parsers/inter_pix.py`)
- **Banco Inter** — pagamento de boleto ("Pagamento efetuado") (`src/parsers/inter_boleto.py`)
- **Banco Inter** — pagamento de concessionárias ("Código Convênio") (`src/parsers/inter_concessionaria.py`)
- **Paggo** — Pix enviado (`src/parsers/paggo_pix.py`)

Quando um comprovante não é reconhecido, ou o recebedor não pôde ser
identificado, ele ainda é movido e renomeado, com `DESCONHECIDO` no(s)
campo(s) que faltou, e cai em `Renomeados\_REVISAR\` — nada fica travado na
pasta de entrada.

Existem duas formas de instalar: **executável único** (recomendado para um
computador que não tem Python nem PowerShell liberado — ex.: o PC do
financeiro) ou **rodando com Python** (para esta máquina de desenvolvimento).

---

## Opção 1 — Executável único (recomendado)

Um só arquivo, `RenomeadorComprovantes.exe`, faz tudo: instala, monitora e
desinstala. Não precisa de Python, PowerShell nem administrador, e não tem
`.env` para configurar.

1. Copie o `RenomeadorComprovantes.exe` para **a pasta onde os comprovantes
   chegam** nesse computador.
2. Dê dois cliques nele. Aparece uma janela:
   - **Sim** = instalar: essa pasta passa a ser monitorada, o programa já
     começa a rodar e passa a iniciar sozinho a cada login (chave `Run` do
     registro do usuário). Qualquer instalação anterior, inclusive das
     versões antigas, é removida antes.
   - **Não** = desinstalar: encerra o programa e remove esta e **todas as
     versões antigas** (atalho/`.bat` da pasta Inicializar, tarefa agendada
     `RenomeacaoComprovantes`, chave `Run`, processos em execução). Pastas,
     comprovantes e relatórios não são apagados.
   - **Cancelar** = sair.
3. Os comprovantes renomeados vão para `Renomeados\<EMPRESA>\` **dentro da
   própria pasta**. O relatório fica em
   `Renomeados\relatorio_processamento.xlsx` e o log em `Renomeados\_logs\`.

Para mudar a pasta monitorada, basta mover o `.exe` para a nova pasta e
instalar de novo por lá (a instalação anterior é removida automaticamente).

O `.exe` pronto para distribuir fica em `pacote_instalacao\RenomeadorComprovantes.exe` (instruções resumidas em `LEIAME.txt`).

### Gerar/atualizar o `.exe` (só nesta máquina de desenvolvimento)

Sempre que o código em `src/` mudar, gere um `.exe` novo. Para atualizar um
PC, desinstale, troque o `.exe` na pasta e instale de novo:

```powershell
.\build_exe.ps1
```

Isso roda o PyInstaller e já atualiza
`pacote_instalacao\RenomeadorComprovantes.exe`.

---

## Opção 2 — Rodando com Python (esta máquina)

Útil para desenvolvimento/depuração, já que aqui o Python e as dependências
já estão instalados.

### Configuração inicial

1. (Opcional) No `.env`, preencha `PASTA_ENTRADA` com a pasta a monitorar.
   Sem isso, a pasta do projeto é usada. O `.env` só vale rodando com
   Python: o `.exe` ignora e usa sempre a pasta onde está.
2. (Opcional) Ajuste `PASTA_SAIDA`, `CAMINHO_RELATORIO` e `CAMINHO_LOG` se
   quiser outro destino.

### Rodar manualmente (teste / debug)

```powershell
python run_watcher.py
```

Deixa uma janela de console aberta com os logs em tempo real (`Ctrl+C` para
parar).

### Instalar para iniciar sozinho ao logar no Windows (via Task Scheduler)

```powershell
.\install_task.ps1
```

Isso registra a tarefa agendada `RenomeacaoComprovantes`, que roda
`run_watcher.pyw` (sem janela) via `pythonw.exe` toda vez que você fizer
logon no Windows. Para testar sem esperar o próximo logon:

```powershell
schtasks /run /tn "RenomeacaoComprovantes"
```

e depois conferir `logs\app.log`. Para remover a tarefa:

```powershell
.\uninstall_task.ps1
```

**Nota**: esta opção exige PowerShell liberado para rodar scripts e um
Python já instalado — se o PC de destino não tem isso, use a Opção 1.

---

## Relatório

A cada comprovante processado, uma linha é adicionada em
`relatorio_processamento.xlsx` com o arquivo original, o nome novo, os
campos extraídos, o layout detectado e o status (`OK` ou
`REVISAR: <motivo>`). Se a planilha estiver aberta no Excel no momento em
que o watcher tenta salvar, ele tenta de novo automaticamente no próximo
ciclo — nenhum registro é perdido.

## Adicionar um novo banco

1. Crie `src/parsers/novo_banco.py` implementando `BaseParser`
   (`detect(texto)` para reconhecer o layout pelo texto característico do
   PDF, e `extract(texto)` retornando `ExtractedData`).
2. Registre a nova classe na lista `PARSERS` em `src/parsers/__init__.py`.
3. Adicione um PDF de exemplo em `tests/fixtures/` e um teste em
   `tests/` seguindo o padrão de `test_parsers_itau.py`.
4. Gere um `.exe` novo com `.\build_exe.ps1` se for distribuir a pasta
   portátil atualizada.

Nenhum outro arquivo precisa mudar.

## Testes

```powershell
pip install -r requirements-dev.txt
pytest
```

## Solução de problemas

- **(Opção 1) Comprovante não processa**: confira se o processo
  `RenomeadorComprovantes.exe` está rodando (Gerenciador de Tarefas). Se
  não estiver, dê dois cliques no `.exe` e escolha **Sim** de novo — ele
  reinstala e inicia o programa na hora. Veja também
  `Renomeados\_logs\app.log`.
- **(Opção 2 - Task Scheduler) A tarefa "roda" mas nada acontece**:
  confirme que `pythonw.exe` está acessível em
  `%LOCALAPPDATA%\Microsoft\WindowsApps\pythonw.exe` (Python instalado via
  Microsoft Store usa *App Execution Aliases*, que às vezes não funcionam
  em modo "executar estando o usuário logado ou não"). Rode
  `schtasks /run /tn "RenomeacaoComprovantes"` e confira `logs\app.log`. Se
  continuar sem gerar log nenhum, considere instalar o Python padrão
  (python.org) e ajustar o caminho de `pythonw.exe` em `install_task.ps1`
  — ou simplesmente use a Opção 1 (executável único), que não depende disso.
- **Comprovante caiu em `_REVISAR`**: abra `relatorio_processamento.xlsx`
  para ver qual campo não foi extraído. Geralmente indica um layout de
  banco novo, ainda sem parser, ou um comprovante onde o nome do
  recebedor não pôde ser lido.
