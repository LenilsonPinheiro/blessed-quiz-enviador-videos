# Manual de Uso e Guia de Execução Manual

Este documento explica como executar e controlar o script `BlessedQuizz_Short_youtube_sender_Choicer_V26.py` manualmente para diferentes cenários, sem depender do Agendador de Tarefas do Windows.

## Visão Geral

O comportamento do script **não é controlado por um menu interativo**, mas sim por **variáveis de configuração** localizadas no início do arquivo `.py`. Para executar uma tarefa manual, você deve editar essas variáveis, salvar o arquivo e então executar o script diretamente no PowerShell.

**Comando para Execução:**
```powershell
# Navegue até a pasta do projeto
cd 'g:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS'

# Execute o script com Python
python .\BlessedQuizz_Short_youtube_sender_Choicer_V26.py
```

---

## Cenários de Uso Manual

Aqui estão as configurações para os cenários mais comuns. Edite as seguintes variáveis no topo do arquivo `BlessedQuizz_Short_youtube_sender_Choicer_V26.py`.

### Cenário 1: Enviar um número específico de vídeos imediatamente

Para fazer o upload de um lote de vídeos de forma imediata, seguindo a sequência de idiomas e tipos (português, inglês, espanhol, etc.).

**Configuração:**

- `ENABLE_SCHEDULING = False` (Desabilita o agendamento futuro)
- `MODO_ENVIO_CONTINUO = False` (Desabilita o modo de "até estourar a cota")
- `NUM_IMMEDIATE_UPLOAD_CYCLES = 1` (Mude o `1` para o número de ciclos de envio que deseja. Cada ciclo tenta enviar 6 vídeos, um de cada tipo/idioma na sequência `INTERLEAVED_UPLOAD_SEQUENCE`).

**Exemplo:** Para enviar aproximadamente 12 vídeos (2 ciclos de 6):
```python
ENABLE_SCHEDULING = False
MODO_ENVIO_CONTINUO = False
NUM_IMMEDIATE_UPLOAD_CYCLES = 2
```

### Cenário 2: Enviar vídeos continuamente até a cota estourar

Este é o "Modo Burst". O script enviará vídeos sem parar até que a API do YouTube retorne um erro de cota excedida.

**Configuração:**

- `ENABLE_SCHEDULING = False`
- `MODO_ENVIO_CONTINUO = True`

**Como usar:**
1.  Altere as variáveis acima no script.
2.  Salve o arquivo.
3.  Execute o script no PowerShell.
4.  O programa irá mostrar um menu. **Escolha a opção `4) EXECUTAR MODO DE ENVIO CONTÍNUO`**.

```python
# MODO DE ENVIO CONTÍNUO
# Se True, o script tentará enviar vídeos da INTERLEAVED_UPLOAD_SEQUENCE continuamente
# até que não haja mais vídeos disponíveis em nenhuma das categorias ou um erro de quota ocorra.
MODO_ENVIO_CONTINUO = True
```

### Cenário 3: Focar o envio em um tipo específico de vídeo

Você pode instruir o script a focar apenas em vídeos longos ou apenas em "Shorts de Salmos".

#### A) Enviar APENAS vídeos longos (Salmos completos, formato paisagem)

**Configuração:**

- `SOMENTE_ENVIAR_VIDEOS_LONGOS = True`

**Como usar:**
1. Altere a variável.
2. Salve o arquivo.
3. Execute o script.
4. O programa irá mostrar um menu. **Escolha a opção `1) ENVIAR APENAS VÍDEOS LONGOS DE SALMOS`**.

#### B) Enviar APENAS "Shorts de Salmos"

**Configuração:**

- `SOMENTE_ENVIAR_VIDEOS_LONGOS = False`
- `ENVIAR_SOMENTE_SHORTS_SALMOS = "ALL"` (Para enviar de todos os idiomas de forma intercalada)
  *OU*
- `ENVIAR_SOMENTE_SHORTS_SALMOS = "PT-BR"` (Para enviar todos os shorts de salmos em português).

**Como usar:**
1. Altere as variáveis.
2. Salve o arquivo.
3. Execute o script.
4. O programa irá mostrar um menu. **Escolha a opção `2) ENVIAR SOMENTE SHORTS DE SALMOS`**.

---
## Importante: Sobre Agendamento Manual para Datas Específicas

O script foi projetado para agendamentos contínuos e automáticos. **Não há um modo simples para agendar um único vídeo para uma data e hora específicas manualmente**.

A forma de contornar isso seria:
1.  Definir `ENABLE_SCHEDULING = True`.
2.  Definir `NUM_DAYS_TO_SCHEDULE = 1`.
3.  Ajustar `SCHEDULE_BASE_DATETIME_ISO` para a data e hora desejadas.

No entanto, este processo é complexo e propenso a erros. A abordagem recomendada para controle manual é usar as opções de **envio imediato** descritas nos Cenários 1, 2 e 3.
