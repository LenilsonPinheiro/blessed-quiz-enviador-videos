# Instruções para Criação Automática de Tarefas Agendadas

## ✅ Arquivos Criados

1. **`criar_tarefas_automatico.ps1`** - Script PowerShell básico
2. **`criar_tarefas_com_admin.bat`** - Script com elevação automática de privilégios
3. **`executar_opcao_7_e_5.bat`** - Arquivo batch que será executado pelas tarefas

## 🚀 Como Criar as Tarefas Agendadas

### Método 1: Script com Elevação Automática (Recomendado)

1. **Duplo clique** em `criar_tarefas_com_admin.bat`
2. Quando solicitado, clique em **"Sim"** para permitir elevação de privilégios
3. O script criará automaticamente as 3 tarefas agendadas

### Método 2: Executar como Administrador

1. **Clique com o botão direito** em `criar_tarefas_com_admin.bat`
2. Selecione **"Executar como administrador"**
3. Clique em **"Sim"** na janela de controle de conta de usuário
4. O script criará as tarefas automaticamente

### Método 3: PowerShell como Administrador

1. Abra o **PowerShell como Administrador**
2. Execute:
```powershell
cd "G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS"
.\criar_tarefas_automatico.ps1
```

## 📋 Tarefas que Serão Criadas

### 1. BlessedQuiz_AutoUpload_AposLogin
- **Gatilho:** Após login do usuário
- **Ação:** Executa `executar_opcao_7_e_5.bat`
- **Opções:** 7 (Agendamento Triplo Balanceado) + 5 (Sincronização)

### 2. BlessedQuiz_AutoUpload_12h00
- **Gatilho:** Diariamente às 12:00
- **Ação:** Executa `executar_opcao_7_e_5.bat`
- **Opções:** 7 (Agendamento Triplo Balanceado) + 5 (Sincronização)

### 3. BlessedQuiz_AutoUpload_15h55
- **Gatilho:** Diariamente às 15:55
- **Ação:** Executa `executar_opcao_7_e_5.bat`
- **Opções:** 7 (Agendamento Triplo Balanceado) + 5 (Sincronização)

## ✅ Verificar se as Tarefas Foram Criadas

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

## ⚠️ Observações Importantes

1. **Privilégios de Administrador:** As tarefas precisam ser criadas com privilégios elevados
2. **Arquivo Batch:** O arquivo `executar_opcao_7_e_5.bat` já foi criado automaticamente
3. **Limite Diário:** Com 3 execuções diárias (9 vídeos cada) = 27 vídeos/dia pode exceder o limite de 25
4. **Primeira Execução:** A primeira execução após login pode demorar alguns minutos

## 🔧 Troubleshooting

### Se as tarefas não forem criadas:

1. **Verifique se tem privilégios de administrador**
   - Execute o script como administrador
   
2. **Verifique se o Task Scheduler está funcionando**
   - Abra o Agendador de Tarefas (taskschd.msc)
   - Verifique se o serviço está rodando

3. **Verifique se o arquivo batch existe**
   - Caminho: `G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS\executar_opcao_7_e_5.bat`

4. **Verifique políticas de segurança**
   - Algumas políticas podem impedir a criação de tarefas agendadas

## 📝 O que Cada Tarefa Faz

Quando executada, cada tarefa:
1. Executa o script Python `BlessedQuizz_Short_youtube_sender_Choicer_V26.py`
2. Envia automaticamente as opções **7** e **5**
3. **Opção 7:** Agendamento Triplo Balanceado (9 vídeos/dia distribuídos igualmente por idioma)
4. **Opção 5:** Modo de sincronização escolhido
5. Envia vídeos para o YouTube automaticamente

## ✅ Status Atual

- ✅ Arquivo batch criado e verificado
- ✅ Scripts de criação de tarefas criados
- ⚠️ Tarefas agendadas: **Aguardando criação** (requer privilégios de administrador)

---

**Próximo Passo:** Execute `criar_tarefas_com_admin.bat` para criar as tarefas automaticamente!

