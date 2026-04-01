# 📚 Documentação - Blessed Quiz MultiSource (V26.6-MultiSource)

**Versão:** 1.0  
**Data de Criação:** 2026-02-27  
**Status:** ✅ Completo

---

## 🎯 Visão Geral

Este é um **clone** do programa principal `BlessedQuizz_Short_youtube_sender_Choicer_V26.py` com funcionalidades adicionais de busca em múltiplas unidades e suporte para Google Drive.

### Diferenças do Programa Principal

| Característica | Programa Principal | MultiSource |
|---------------|-------------------|-------------|
| Busca de vídeos | Apenas diretório configurado (D:) | D: → E: → Google Drive |
| Fallback automático | ❌ Não | ✅ Sim |
| Suporte Google Drive | ❌ Não | ✅ Sim |
| Logs de busca | Básicos | Detalhados |

---

## 🚀 Funcionalidades Principais

### 1. Busca em Múltiplas Unidades

O sistema tenta encontrar os vídeos na seguinte ordem:

1. **Diretório Original (D:)** - Configurado em `VIDEO_TYPES`
2. **Unidade Alternativa (E:)** - Substitui D: por E: no caminho
3. **Google Drive** - Via link compartilhado (se configurado)

### 2. Fallback Automático

Quando o diretório principal não está disponível, o sistema:
- Tenta automaticamente unidades alternativas
- Tenta Google Drive se configurado
- Usa a primeira opção disponível
- Registra qual opção foi usada nos logs

### 3. Logs Detalhados

Cada tentativa de busca gera logs informativos:
- Qual unidade está sendo tentada
- Se encontrou ou não
- Qual opção foi usada com sucesso

---

## ⚙️ Configuração

### Unidades Alternativas

```python
# Em BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py

ALTERNATIVE_DRIVES = ['E:']  # Adicione mais unidades se necessário: ['E:', 'F:', 'G:']
```

### Google Drive

```python
# Configure os links compartilhados do Google Drive

GOOGLE_DRIVE_SHARED_LINKS = {
    "Quizzes": {
        "PT-BR": "https://drive.google.com/drive/folders/SEU_LINK_AQUI",
        "EN-US": "https://drive.google.com/drive/folders/SEU_LINK_AQUI",
        "ES-ES": "https://drive.google.com/drive/folders/SEU_LINK_AQUI",
    },
    "Shorts_Salmos": {
        "PT-BR": "https://drive.google.com/drive/folders/SEU_LINK_AQUI",
        # ... outros idiomas
    },
    # ... outros tipos de vídeo
}
```

**Como obter o link compartilhado:**
1. Abra o Google Drive
2. Clique com botão direito na pasta
3. Selecione "Compartilhar" → "Obter link"
4. Configure permissão como "Qualquer pessoa com o link pode visualizar"
5. Copie o link e cole em `GOOGLE_DRIVE_SHARED_LINKS`

### Habilitar/Desabilitar Funcionalidades

```python
# Habilitar busca em múltiplas unidades
ENABLE_MULTI_DRIVE_SEARCH = True  # False para desabilitar

# Habilitar busca no Google Drive
ENABLE_GOOGLE_DRIVE_SEARCH = True  # False para desabilitar
```

---

## 📋 Como Usar

### Execução Normal

```bash
python BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py
```

O sistema tentará automaticamente todas as opções configuradas.

### Exemplo de Saída

```
═══════════════════════════════════════════════════════════════
🔍 BUSCA DE DIRETÓRIO COM FALLBACK AUTOMÁTICO
═══════════════════════════════════════════════════════════════
Tipo: Quizzes | Idioma: PT-BR
Caminho original: D:\Medias Blessed Quiz\Shorts\PT-BR

[1/3] Tentando diretório original...
  ⚠ Diretório original não encontrado

[2/3] Tentando unidades alternativas...
  → Tentando E: E:\Medias Blessed Quiz\Shorts\PT-BR
  ✅ Encontrado em E:!: E:\Medias Blessed Quiz\Shorts\PT-BR
  ✅ SUCESSO! Usando unidade alternativa
```

---

## 🔧 Funções Principais

### `find_path_in_alternative_drives(original_path: Path) -> Optional[Path]`

Busca o diretório em unidades alternativas.

**Parâmetros:**
- `original_path`: Caminho original (ex: `D:\Medias Blessed Quiz\Shorts\PT-BR`)

**Retorna:**
- `Path` se encontrado, `None` caso contrário

**Exemplo:**
```python
original = Path(r'D:\Medias Blessed Quiz\Shorts\PT-BR')
alternative = find_path_in_alternative_drives(original)
if alternative:
    print(f"Encontrado em: {alternative}")
```

### `extract_folder_id_from_google_drive_link(shared_link: str) -> Optional[str]`

Extrai o ID da pasta do link compartilhado do Google Drive.

**Parâmetros:**
- `shared_link`: Link compartilhado do Google Drive

**Retorna:**
- ID da pasta ou `None` se não conseguir extrair

**Exemplo:**
```python
link = "https://drive.google.com/drive/folders/1ABC123XYZ"
folder_id = extract_folder_id_from_google_drive_link(link)
# Retorna: "1ABC123XYZ"
```

### `access_google_drive_folder(shared_link: str, folder_name: str = "") -> Optional[Path]`

Acessa uma pasta do Google Drive via link compartilhado.

**Parâmetros:**
- `shared_link`: Link compartilhado do Google Drive
- `folder_name`: Nome da pasta para busca local (opcional)

**Retorna:**
- `Path` local se encontrado, `None` caso contrário

**Nota:** Requer Google Drive File Stream ou Backup and Sync configurado.

### `find_source_path_with_fallback(original_path: Path, video_type: str, lang_code: str) -> Tuple[Optional[Path], str]`

Busca o diretório com fallback automático.

**Parâmetros:**
- `original_path`: Caminho original configurado
- `video_type`: Tipo de vídeo (ex: "Quizzes", "Shorts_Salmos")
- `lang_code`: Código do idioma (ex: "PT-BR", "EN-US")

**Retorna:**
- Tupla `(Path encontrado ou None, localização)` onde localização pode ser:
  - `"original"` - Diretório original
  - `"alternative_drive"` - Unidade alternativa
  - `"google_drive"` - Google Drive
  - `"not_found"` - Não encontrado

**Exemplo:**
```python
original = Path(r'D:\Medias Blessed Quiz\Shorts\PT-BR')
path, location = find_source_path_with_fallback(original, "Quizzes", "PT-BR")
if path:
    print(f"Usando: {path} (de {location})")
```

---

## 🧪 Testes

Execute os testes com:

```bash
python test_multisource_search.py
```

Os testes verificam:
- ✅ Importação do módulo
- ✅ Extração de ID do Google Drive
- ✅ Busca em unidades alternativas
- ✅ Configurações
- ✅ Função de fallback

---

## 📝 Logs e Prints

### Níveis de Log

- **INFO**: Tentativas de busca, sucessos
- **WARNING**: Diretórios não encontrados
- **ERROR**: Falhas críticas
- **DEBUG**: Detalhes de processamento

### Prints no Console

O sistema exibe mensagens coloridas no console:
- 🔵 Azul: Tentativas em andamento
- 🟢 Verde: Sucesso
- 🟡 Amarelo: Avisos
- 🔴 Vermelho: Falhas

---

## ⚠️ Requisitos

### Bibliotecas Adicionais

```bash
pip install requests
```

**Nota:** A biblioteca `requests` é opcional. Se não estiver instalada, o suporte ao Google Drive será desabilitado, mas a busca em múltiplas unidades continuará funcionando.

### Google Drive

Para usar o Google Drive, você precisa:
1. Google Drive File Stream OU Backup and Sync instalado
2. Pasta sincronizada localmente
3. Link compartilhado configurado em `GOOGLE_DRIVE_SHARED_LINKS`

---

## 🔍 Troubleshooting

### Problema: Diretório não encontrado em nenhuma unidade

**Solução:**
1. Verifique se as unidades D: e E: estão conectadas
2. Verifique se os caminhos estão corretos
3. Configure links do Google Drive se disponível

### Problema: Google Drive não encontrado

**Solução:**
1. Instale Google Drive File Stream ou Backup and Sync
2. Sincronize a pasta desejada
3. Verifique o caminho local do Google Drive
4. Configure o link compartilhado corretamente

### Problema: Erro ao importar módulo

**Solução:**
1. Verifique se todas as dependências estão instaladas
2. Execute: `pip install requests` (opcional, para Google Drive)

---

## 📊 Comparação com Programa Principal

| Funcionalidade | Principal | MultiSource |
|---------------|-----------|-------------|
| Upload de vídeos | ✅ | ✅ |
| Agendamento | ✅ | ✅ |
| Sincronização | ✅ | ✅ |
| Busca multi-unidade | ❌ | ✅ |
| Google Drive | ❌ | ✅ |
| Fallback automático | ❌ | ✅ |

---

## 🔄 Migração do Programa Principal

Para migrar do programa principal para o MultiSource:

1. **Copie as configurações:**
   - `VIDEO_TYPES` permanece igual
   - Adicione `ALTERNATIVE_DRIVES` e `GOOGLE_DRIVE_SHARED_LINKS`

2. **Execute o MultiSource:**
   ```bash
   python BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py
   ```

3. **Monitore os logs:**
   - Verifique qual localização está sendo usada
   - Ajuste configurações se necessário

---

## ⏰ Automação no Windows (Agendador de Tarefas)

Para executar o MultiSource em **logon**, opcionalmente no **arranque** e no **pedido de desligamento** (evento do sistema), com menus **7+1** (segunda–sexta) e **1+1** (sábado–domingo), use os scripts PowerShell documentados em **`AGENDAMENTO_WINDOWS_MULTISOURCE.md`**.

Instalação típica: `.\instalar_agendamentos_com_boot_e_shutdown.ps1` (aceitar UAC se solicitado).

---

## 📚 Referências

- Programa Principal: `BlessedQuizz_Short_youtube_sender_Choicer_V26.py`
- Testes: `test_multisource_search.py`
- Documentação Principal: `DOCUMENTACAO_IA_COMPLETA.md`

---

**Última Atualização:** 2026-04-01  
**Versão:** 1.1  
**Status:** ✅ Completo

