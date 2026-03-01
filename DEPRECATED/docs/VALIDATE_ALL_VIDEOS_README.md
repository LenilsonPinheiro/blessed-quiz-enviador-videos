# Validação Completa de Todos os Vídeos Publicados

## 📋 Descrição

Script standalone para validar **TODOS** os vídeos publicados no canal do YouTube, não apenas os que estão no banco de dados. Este script é útil para fazer uma limpeza completa inicial do canal.

## 🎯 Funcionalidades

1. **Busca todos os vídeos do canal** usando a playlist de uploads
2. **Valida cada vídeo** verificando:
   - Existência e acessibilidade
   - Título adequado
   - Legendas em idiomas válidos
   - Status do upload
3. **Deleta vídeos defeituosos** (opcional)
4. **Marca para regeneração** no banco (se vídeo encontrado)
5. **Gera relatório completo** em arquivo e console

## 🚀 Como Usar

### Modo Completo (Deleta Vídeos Defeituosos)

```bash
python validate_all_published_videos.py
```

⚠️ **ATENÇÃO**: Este modo **DELETA permanentemente** vídeos defeituosos do YouTube!

### Modo Dry-Run (Apenas Validação)

```bash
python validate_all_published_videos.py --dry-run
```

Este modo apenas valida e reporta, **não deleta nada**. Use para ver quais vídeos seriam deletados.

### Modo No-Delete (Valida e Reporta)

```bash
python validate_all_published_videos.py --no-delete
```

Este modo valida e gera relatório completo, mas **não deleta vídeos**.

## 📊 Exemplo de Saída

```
============================================================
VALIDATION OF ALL PUBLISHED VIDEOS
============================================================
[GET ALL CHANNEL VIDEOS] Fetching all videos from channel...
[GET ALL CHANNEL VIDEOS] Found uploads playlist ID: UU...
[GET ALL CHANNEL VIDEOS] Total videos found: 150

[VALIDATE ALL PUBLISHED] [1/150] Validating: abc123 - Salmo 112:4...
[VALIDATE ALL PUBLISHED] [2/150] Validating: def456 - Blessed Quiz...
...
[VALIDATE ALL PUBLISHED] Progresso: 10/150 vídeos validados...
...

============================================================
RELATÓRIO COMPLETO DE VALIDAÇÃO
============================================================

Estatísticas Gerais:
  Total de vídeos encontrados no canal: 150
  Vídeos validados: 150
  Vídeos válidos: 145
  Vídeos defeituosos: 5
  Vídeos deletados: 5
  Vídeos marcados para regeneração: 4
  Vídeos não encontrados no banco: 1

Vídeos Defeituosos Encontrados:

  1. Video ID: abc123
     Título: Salmo 112:4 PT-BR
     Problemas: Vídeo não tem legendas

  2. Video ID: def456
     Título: Blessed Quiz EN-US
     Problemas: Vídeo não tem título

...
```

## 📁 Arquivos Gerados

### `validate_all_published_videos.log`
Log completo de todas as operações realizadas.

### `validation_report.txt`
Relatório em texto com todos os detalhes da validação, incluindo lista completa de vídeos defeituosos.

## ⚙️ O que o Script Faz

### 1. Busca Todos os Vídeos
- Obtém a playlist de uploads do canal
- Lista todos os vídeos publicados
- Processa em lotes de 50 vídeos por página

### 2. Valida Cada Vídeo
Para cada vídeo, verifica:
- ✅ Se existe e está acessível
- ✅ Se tem título
- ✅ Se tem legendas em idiomas válidos (pt/en/es)
- ✅ Se o upload foi bem-sucedido
- ✅ Se não foi deletado ou rejeitado

### 3. Processa Vídeos Defeituosos
Se um vídeo é defeituoso:
1. Tenta encontrar no banco de dados pelo `video_id_youtube`
2. Se encontrado:
   - Deleta do YouTube
   - Marca no banco para regeneração (limpa campos de envio)
3. Se não encontrado:
   - Deleta do YouTube (mas não pode marcar para regeneração)
   - Registra como "não encontrado no banco"

### 4. Gera Relatório
- Estatísticas completas
- Lista detalhada de vídeos defeituosos
- Problemas encontrados em cada vídeo
- Erros ocorridos durante o processo

## 🔒 Segurança

### Modo Dry-Run
- ✅ **100% seguro** - não deleta nada
- ✅ Use para testar antes de executar o modo completo

### Modo No-Delete
- ✅ **Seguro** - apenas valida e reporta
- ✅ Use para ver quais vídeos precisam de atenção

### Modo Completo
- ⚠️ **DELETA vídeos permanentemente**
- ⚠️ Requer confirmação do usuário
- ⚠️ Use com cuidado!

## 📊 Critérios de Validação

Um vídeo é considerado **DEFEITUOSO** se:

❌ Não existe no YouTube  
❌ Foi deletado do YouTube  
❌ Upload falhou  
❌ Foi rejeitado pelo YouTube  
❌ Não tem título  
❌ Não tem legendas  
❌ Legendas não estão em idioma válido (pt/en/es)

## ⏱️ Tempo de Execução

- **~0.5-1 segundo por vídeo** (validação)
- **~2 segundos por vídeo defeituoso** (deleção)
- **Exemplo**: 150 vídeos ≈ 2-3 minutos (sem defeituosos) ou 5-10 minutos (com alguns defeituosos)

## 🔄 Quota do YouTube

O script usa quota da API do YouTube:
- **1 unidade** por vídeo verificado (video_details)
- **1 unidade** por lista de legendas (captions_list)
- **50 unidades** por vídeo deletado (video_delete)
- **1 unidade** por página de vídeos (playlist_list)

**Exemplo**: Validar 150 vídeos ≈ 300 unidades de quota (sem deletar)

## 💡 Dicas

1. **Execute primeiro em modo dry-run** para ver o que será feito:
   ```bash
   python validate_all_published_videos.py --dry-run
   ```

2. **Revise o relatório** antes de executar o modo completo

3. **Execute em horário de baixo tráfego** se tiver muitos vídeos

4. **Monitore a quota** no Google Cloud Console

5. **Vídeos deletados serão regenerados** automaticamente se estiverem no banco

## 🐛 Troubleshooting

### Erro: "Quota exceeded"
- Aguarde o reset da quota (meia-noite PST)
- Ou execute em lotes menores (modifique o script)

### Erro: "Video not found in database"
- Alguns vídeos podem ter sido enviados manualmente
- Eles serão deletados mas não marcados para regeneração
- Considere adicioná-los manualmente ao banco se necessário

### Erro: "Failed to delete video"
- Verifique permissões da API
- Verifique se o vídeo ainda existe
- Veja o log para detalhes

## 📚 Referências

- Baseado nas funções de validação da V25
- Usa as mesmas funções de validação do script principal
- Compatível com todos os tipos de vídeo configurados

---

**Script**: `validate_all_published_videos.py`  
**Versão**: 1.0  
**Data**: 2025-12-28  
**Status**: ✅ Pronto para uso

