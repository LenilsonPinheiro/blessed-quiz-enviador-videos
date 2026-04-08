# Agendamento Windows — MultiSource (logon, boot, desligamento)

**Última atualização:** 2026-04-01  

Este fluxo aplica-se ao script **`BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py`**, com escolha automática de menus conforme o dia da semana.

---

## Comportamento dos menus (stdin)

| Dias | Menu agendamento | Menu sincronização |
|------|------------------|-------------------|
| Segunda a sexta | **7** (Triplo balanceado) | **1** (Modo normal) |
| Sábado e domingo | **1** (Upload imediato) | **1** (Modo normal) |

A lógica está em **`BlessedQuiz_wrapper_menu_por_dia.ps1`** (data do sistema no momento da execução).

---

## Ficheiros relevantes

| Ficheiro | Função |
|----------|--------|
| `BlessedQuiz_wrapper_menu_por_dia.ps1` | Resolve Python + caminho do `.py`, envia as duas linhas ao `input()` do programa. |
| `criar_tarefas_logon_shutdown_semana.ps1` | Cria a tarefa `BlessedQuiz_MultiSource_LogOnShutdown` (validação XML, registo, fallbacks). |
| `instalar_agendamentos_com_boot_e_shutdown.ps1` | Instala com **logon + boot (~2 min) + evento User32 1074** (desligamento/reinício); tenta **UAC** se não for admin. |
| `remover_tarefas_logon_shutdown_semana.ps1` | Remove a tarefa (`Unregister` e `schtasks /Delete`) e o atalho de fallback na pasta **Iniciar**. |
| `atalho_silencioso_menu_7_1.ps1` / `atalho_silencioso_menu_1_1.ps1` | Atalhos manuais sempre **7+1** ou **1+1** (janela oculta). |
| `validar_agendamentos_semana.ps1` | Validação local (`-TestOnly` / `-VerifyOnly`) sem alterar o Agendador. |
| `Executar_BlessedQuiz_Menu_7_e_1.cmd` / `Executar_BlessedQuiz_Menu_1_e_1.cmd` | **Duplo clique** na Área de trabalho (ou em qualquer pasta): chamam o `.ps1` com caminho fixo e `ExecutionPolicy Bypass`. |
| `copiar_atalhos_para_area_trabalho.ps1` | Copia os dois `.cmd` para a Área de trabalho (inclui `Desktop` e `OneDrive\Desktop` quando existir). |
| `BlessedQuiz_MultiSource_LogOnShutdown_export.xml` | Gerado em caso de falha de registo; pode **Importar tarefa** no Agendador. |

---

## Instalação recomendada

1. Abrir **PowerShell** na pasta do projeto.
2. Executar (aceitar **UAC** se aparecer):

```powershell
Set-Location -LiteralPath "g:\Outros computadores\DELL ALIENWARE\python\PROJETO Blessed_Quiz\ENVIADOR DE VIDEOS"
.\instalar_agendamentos_com_boot_e_shutdown.ps1
```

### Parâmetros úteis

- **`-VerifyOnly`** — só valida o XML, não regista.
- **`-NonInteractive`** ou variável **`BLESSEDQUIZ_NONINTERACTIVE=1`** — não abre UAC (útil em automação); se o registo falhar, pode criar **atalho na pasta Iniciar**.
- **`criar_tarefas_logon_shutdown_semana.ps1 -LogonOnly`** — sem gatilho de evento de desligamento.
- **`-ExportXml caminho`** com **`-VerifyOnly`** — grava XML para importação manual.

---

## Resiliência (ordem de tentativas)

1. `Register-ScheduledTask`  
2. `schtasks /Create /XML ...`  
3. Atalho **`BlessedQuiz_MultiSource_menu_dia.lnk`** na pasta **Iniciar** do utilizador (só cobre **início de sessão**, não boot nem desligamento).

Se (1) ou (2) tiverem sucesso, o atalho de reserva é **removido** automaticamente.

---

## Teste manual da tarefa

```powershell
Start-ScheduledTask -TaskName 'BlessedQuiz_MultiSource_LogOnShutdown'
```

---

## Limitações

- **Boot**: unidades de rede ou `G:` podem ainda não estar disponíveis; preferir projeto em disco local para máxima fiabilidade.
- **Desligamento (evento 1074)**: o Windows pode terminar processos antes de o envio longo concluir.
- **Políticas empresariais** podem bloquear criação de tarefas; use o XML exportado ou o atalho de fallback.

---

## Documentação relacionada

- Fluxo legado (V26, opções 7+5, horários fixos): **`INSTRUCOES_TAREFAS_AGENDADAS.md`**
- MultiSource geral: **`DOCUMENTACAO_MULTISOURCE.md`**
- Menus interativos: **`GUIA_MENUS_SIMPLES.md`**
