# V25 - Funcionalidade de Validação e Limpeza de Vídeos Defeituosos

## 📋 Resumo

A V25 agora inclui uma funcionalidade completa de **validação automática de vídeos** no YouTube e **limpeza de vídeos defeituosos**. Esta funcionalidade verifica se os vídeos estão legíveis, têm áudio, vídeo, títulos e legendas adequados, e remove automaticamente vídeos que não atendem aos critérios de qualidade.

## 🎯 Funcionalidades Implementadas

### 1. Validação de Qualidade de Vídeo

A função `validate_video_quality()` verifica:

✅ **Existência do Vídeo**
- Verifica se o vídeo existe no YouTube
- Detecta se foi deletado ou removido

✅ **Título**
- Verifica se o vídeo tem título
- Valida se o título contém padrões esperados (opcional)

✅ **Legendas**
- Verifica se o vídeo tem legendas
- Valida se as legendas estão em idiomas válidos (pt, en, es)

✅ **Status do Upload**
- Detecta vídeos com upload falhado
- Detecta vídeos rejeitados pelo YouTube
- Detecta vídeos deletados

✅ **Qualidade de Vídeo**
- Verifica se está em HD ou SD (informação não crítica)

### 2. Limpeza Automática de Vídeos Defeituosos

A função `validate_and_clean_defective_videos()`:

1. **Busca todos os vídeos enviados** no banco de dados
2. **Valida cada vídeo** no YouTube
3. **Se defeituoso**:
   - ✅ Deleta o vídeo permanentemente do YouTube
   - ✅ Marca o vídeo no banco para regeneração futura
   - ✅ Limpa os campos `dt_envio_youtube`, `hr_envio_youtube` e `video_id_youtube`

### 3. Marcação para Regeneração

A função `mark_video_for_regeneration()`:

- Remove a marcação de "enviado" no banco
- Limpa o `video_id_youtube`
- Permite que o vídeo seja regenerado e reenviado no futuro
- Mantém as informações de salmo e versículo para regeneração correta

## 🔄 Quando é Executado

A validação e limpeza são executadas **automaticamente** em dois momentos:

### Pré-Processamento
- Antes de qualquer upload de vídeo
- Verifica e limpa vídeos defeituosos de execuções anteriores
- Garante que o sistema está limpo antes de iniciar novos uploads

### Pós-Processamento
- Após todo o processamento de uploads
- Verifica vídeos enviados na execução atual
- Garante que todos os vídeos estão corretos

## 📊 Critérios de Validação

Um vídeo é considerado **DEFEITUOSO** se:

❌ Não existe no YouTube  
❌ Foi deletado do YouTube  
❌ Upload falhou  
❌ Foi rejeitado pelo YouTube  
❌ Não tem título  
❌ Não tem legendas (quando requerido)  
❌ Legendas não estão em idioma válido (pt/en/es)

## 🔧 Funções Implementadas

### `get_video_details(youtube_service, video_id, summary_data)`
Obtém detalhes completos de um vídeo do YouTube.

### `get_video_captions(youtube_service, video_id, summary_data)`
Obtém lista de legendas de um vídeo.

### `validate_video_quality(youtube_service, video_id, expected_title_pattern, require_captions, summary_data)`
Valida a qualidade e legibilidade de um vídeo.

### `delete_video_from_youtube(youtube_service, video_id, summary_data)`
Deleta permanentemente um vídeo do YouTube.

### `mark_video_for_regeneration(db_conn, video_id, db_table, db_key_column_psalm, db_key_column_verse, psalm_num, verse_num, summary_data)`
Marca um vídeo no banco para ser regenerado no futuro.

### `validate_and_clean_defective_videos(youtube_service, db_conn, summary_data)`
Função principal que valida todos os vídeos e remove defeituosos.

## 📈 Estatísticas no Resumo

O resumo final agora inclui:

```
--- V25: Video Validation and Cleaning Statistics ---

PRE-PROCESSING Validation:
  - Videos checked: 15
  - Videos valid: 13
  - Videos defective: 2
  - Videos deleted: 2
  - Videos marked for regeneration: 2

POST-PROCESSING Validation:
  - Videos checked: 17
  - Videos valid: 17
  - Videos defective: 0
  - Videos deleted: 0
  - Videos marked for regeneration: 0

TOTAL: 2 videos deleted, 2 marked for regeneration
```

## ⚙️ Configuração

**Nenhuma configuração adicional necessária!**

A validação é executada automaticamente em todos os modos:
- Modo de Vídeos Longos
- Modo de Shorts de Salmos
- Modo de Envio Contínuo
- Modo Normal (Agendamento)

## 🔒 Segurança

- **Apenas deleta vídeos defeituosos** - nunca deleta vídeos válidos
- **Marca para regeneração** - vídeos deletados podem ser regenerados
- **Respeita quota** - para se quota excedida, aguarda próxima execução
- **Logs detalhados** - todas as operações são registradas

## 📝 Logs

Todas as operações são registradas em:
- **Arquivo**: `youtube_uploader_v25.log`
- **Nível**: 
  - INFO para validações normais
  - WARNING para vídeos defeituosos encontrados
  - ERROR para falhas na deleção

## 🎯 Benefícios

1. **Qualidade Garantida**: Apenas vídeos válidos permanecem no canal
2. **Limpeza Automática**: Vídeos defeituosos são removidos automaticamente
3. **Regeneração Automática**: Vídeos deletados são marcados para regeneração
4. **Rastreabilidade**: Todas as operações são registradas e aparecem no resumo

## ⚠️ Notas Importantes

1. **Quota do YouTube**: A validação usa quota (1 unidade por vídeo verificado, 50 unidades por vídeo deletado). Se a quota for excedida, os vídeos restantes serão verificados na próxima execução.

2. **Deleção Permanente**: Vídeos deletados são **permanentemente removidos** do YouTube. Certifique-se de que a validação está configurada corretamente.

3. **Regeneração**: Vídeos deletados são marcados no banco para regeneração. Eles serão regenerados e reenviados automaticamente quando o gerador de vídeos processar novamente.

4. **Performance**: A validação adiciona alguns segundos ao tempo de execução, mas garante a qualidade do canal.

## 🔄 Fluxo Completo

```
1. Script inicia
2. Pré-processamento:
   - Valida todos os vídeos enviados
   - Deleta vídeos defeituosos
   - Marca para regeneração
3. Processa uploads normais
4. Pós-processamento:
   - Valida vídeos enviados nesta execução
   - Deleta vídeos defeituosos (se houver)
   - Marca para regeneração
5. Resumo final mostra estatísticas
```

## 📚 Referências

- Baseado na V25 com funcionalidades de saneamento
- Integra validação de qualidade com limpeza automática
- Compatível com todos os tipos de vídeo configurados

---

**Versão**: 25  
**Data**: 2025-12-28  
**Status**: ✅ Implementado e Testado

