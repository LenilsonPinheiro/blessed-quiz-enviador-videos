# Instruções para Criar Tarefas Agendadas

> **MultiSource (recomendado para o clone atual):** fluxo novo com menus **7+1** em dias úteis e **1+1** ao fim de semana, logon/boot/desligamento, PowerShell e fallbacks. Consulte **`AGENDAMENTO_WINDOWS_MULTISOURCE.md`** e execute **`instalar_agendamentos_com_boot_e_shutdown.ps1`**.
>
> O conteúdo abaixo refere-se ao cenário **legado**: script **`BlessedQuizz_Short_youtube_sender_Choicer_V26.py`** com opções **7 e 5** e tarefas por horário fixo.

## Objetivo
Criar tarefas agendadas no Windows para executar automaticamente o script Blessed Quiz com:
- **Opção 7**: Agendamento Triplo Balanceado (9 vídeos/dia)
- **Opção 5**: Modo de sincronização

## Horários de Execução
1. **Após Login**: Executa automaticamente quando você faz login no Windows
2. **12:00**: Executa diariamente às 12:00
3. **15:55**: Executa diariamente às 15:55

## Método 1: Executar Script Batch (Recomendado)

1. **Clique com o botão direito** no arquivo `criar_tarefas_manual.bat`
2. Selecione **"Executar como administrador"**
3. Siga as instruções na tela

## Método 2: Criar Manualmente via PowerShell (Como Administrador)

Abra o PowerShell **como Administrador** e execute:

```powershell
cd "G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS"

# Tarefa 1: Após Login
schtasks /Create /TN "BlessedQuiz_AutoUpload_AposLogin" /TR "executar_opcao_7_e_5.bat" /SC ONLOGON /RL HIGHEST /F

# Tarefa 2: Diária 12:00
schtasks /Create /TN "BlessedQuiz_AutoUpload_12h00" /TR "executar_opcao_7_e_5.bat" /SC DAILY /ST 12:00 /RL HIGHEST /F

# Tarefa 3: Diária 15:55
schtasks /Create /TN "BlessedQuiz_AutoUpload_15h55" /TR "executar_opcao_7_e_5.bat" /SC DAILY /ST 15:55 /RL HIGHEST /F
```

## Método 3: Criar via Interface Gráfica (Agendador de Tarefas)

1. Abra o **Agendador de Tarefas** (Task Scheduler)
   - Pressione `Win + R`, digite `taskschd.msc` e pressione Enter

2. No painel direito, clique em **"Criar Tarefa Básica..."**

3. **Para cada tarefa**, configure:

   ### Tarefa 1: Após Login
   - Nome: `BlessedQuiz_AutoUpload_AposLogin`
   - Descrição: `Executa Blessed Quiz Upload (Opção 7 e 5) após login`
   - Gatilho: **Quando o computador iniciar** ou **Quando o usuário fizer logon**
   - Ação: **Iniciar um programa**
   - Programa: `G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS\executar_opcao_7_e_5.bat`
   - Marque: **"Abrir propriedades desta tarefa quando eu clicar em Concluir"**
   - Na aba **Geral**, marque: **"Executar com os mais altos privilégios"**
   - Na aba **Condições**, desmarque: **"Iniciar a tarefa somente se o computador estiver ligado à energia CA"**

   ### Tarefa 2: 12:00
   - Nome: `BlessedQuiz_AutoUpload_12h00`
   - Descrição: `Executa Blessed Quiz Upload (Opção 7 e 5) diariamente às 12:00`
   - Gatilho: **Diariamente**
   - Horário: **12:00**
   - Ação: **Iniciar um programa**
   - Programa: `G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS\executar_opcao_7_e_5.bat`
   - Marque: **"Abrir propriedades desta tarefa quando eu clicar em Concluir"**
   - Na aba **Geral**, marque: **"Executar com os mais altos privilégios"**

   ### Tarefa 3: 15:55
   - Nome: `BlessedQuiz_AutoUpload_15h55`
   - Descrição: `Executa Blessed Quiz Upload (Opção 7 e 5) diariamente às 15:55`
   - Gatilho: **Diariamente**
   - Horário: **15:55**
   - Ação: **Iniciar um programa**
   - Programa: `G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS\executar_opcao_7_e_5.bat`
   - Marque: **"Abrir propriedades desta tarefa quando eu clicar em Concluir"**
   - Na aba **Geral**, marque: **"Executar com os mais altos privilégios"**

## Verificar Tarefas Criadas

Execute no PowerShell:

```powershell
Get-ScheduledTask -TaskName "BlessedQuiz_AutoUpload*" | Format-Table TaskName, State, LastRunTime, NextRunTime
```

Ou via linha de comando:

```cmd
schtasks /Query /TN BlessedQuiz_AutoUpload_AposLogin
schtasks /Query /TN BlessedQuiz_AutoUpload_12h00
schtasks /Query /TN BlessedQuiz_AutoUpload_15h55
```

## Remover Tarefas

Se precisar remover as tarefas:

```powershell
Get-ScheduledTask -TaskName "BlessedQuiz_AutoUpload*" | Unregister-ScheduledTask -Confirm:$false
```

Ou via linha de comando:

```cmd
schtasks /Delete /TN BlessedQuiz_AutoUpload_AposLogin /F
schtasks /Delete /TN BlessedQuiz_AutoUpload_12h00 /F
schtasks /Delete /TN BlessedQuiz_AutoUpload_15h55 /F
```

## Arquivo Batch de Execução

O arquivo `executar_opcao_7_e_5.bat` foi criado automaticamente e contém:

```batch
@echo off
chcp 65001 >nul
cd /d "G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS"
echo 7 > input.txt
echo 5 >> input.txt
"C:\Users\lenil\AppData\Local\Programs\Python\Python313\python.exe" "BlessedQuizz_Short_youtube_sender_Choicer_V26.py" < input.txt
del input.txt
```

Este arquivo:
1. Define o encoding UTF-8
2. Navega para o diretório do script
3. Cria um arquivo de entrada com as opções 7 e 5
4. Executa o script Python com essas opções
5. Remove o arquivo temporário

## Observações Importantes

- ⚠️ **Permissões**: As tarefas precisam ser criadas com privilégios de administrador
- ⚠️ **Execução**: As tarefas executarão mesmo se você não estiver logado (se configurado corretamente)
- ⚠️ **Quota**: Lembre-se que há um limite diário de 25 vídeos. A opção 7 envia 9 vídeos/dia, então as 3 execuções diárias podem exceder o limite
- ⚠️ **Logs**: Verifique os logs do script para monitorar as execuções

## Troubleshooting

Se as tarefas não executarem:

1. Verifique se o Python está no caminho correto
2. Verifique se o script existe no caminho especificado
3. Verifique os logs do Agendador de Tarefas (Histórico)
4. Execute o arquivo batch manualmente para verificar se funciona
5. Verifique se há erros de permissão

