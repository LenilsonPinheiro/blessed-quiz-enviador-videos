# Blessed Quiz — Enviador de Vídeos  
## MVP e Requisitos Resumidos (Funcionais e Não Funcionais)

**Versão:** 26 (MultiSource)  
**Data:** 2026-03-10  
**Status:** Produção

---

## 1. Para que serve

Sistema de **envio automatizado e sincronizado** de vídeos Shorts (Blessed Quiz) para o **YouTube**, com consistência entre **arquivos locais**, **banco SQLite** e **canal**. Inclui saneamento, correção de envios parciais, validação de vídeos defeituosos e relatórios de BI. Suporta também envio para **X/Twitter** e **TikTok** via scripts separados.

---

## 2. MVP (Produto Mínimo Viável)

O MVP do projeto atual é:

| Componente | Descrição |
|-----------|-----------|
| **Upload YouTube** | Enviar vídeos (.mp4), thumbnail, legendas (.srt) e metadados para o YouTube Shorts, com adição a playlists e atualização do banco. |
| **Multi-tipo e idioma** | Tipos: Quizzes, Shorts Salmos, Long Psalms. Idiomas: PT-BR, EN-US. |
| **Quota e limite diário** | Respeitar quota da API; parar ao exceder; limite diário configurável (ex.: 20 vídeos). |
| **Sincronização** | Manter alinhados: pasta local (Source/Sended), banco (video_id_youtube, datas) e YouTube. |
| **Saneamento** | Verificar e corrigir inconsistências (vídeos faltando em playlists, órfãos); checkpoint para continuar de onde parou. |
| **Validação e limpeza** | Validar vídeos publicados (título, legendas, status); opção de deletar defeituosos e marcar para regeneração. |
| **Relatório (BI)** | Gerar relatório (PDF/CSV) com métricas de engajamento e sincronização. |

**Fora do MVP (não obrigatório para “mínimo viável”):** geração de vídeos (feita por outro sistema), edição de conteúdo, agendamento de publicações pela API, dashboard web.

---

## 3. O que faz

- Upload automático de vídeos para YouTube (vídeo, thumbnail, legendas, playlists, metadados).
- Saneamento automático: consistência banco ↔ arquivos ↔ YouTube; correção de playlists e checkpoint.
- Correção de uploads parciais (vídeo enviado mas sem pós-processo concluído).
- Validação de vídeos publicados (existência, título, legendas em pt/en/es, status) e exclusão de defeituosos (opcional), com marcação no banco para regeneração.
- Gerenciamento de quota (detecção de excedida, parada, limites diários).
- Relatórios de BI (métricas, gráficos, exportação PDF/CSV).
- Limpeza de envios falhos (reverter DB e pastas) e de sucesso (preservar .mp3 conforme regra).
- Suporte a múltiplas unidades/pastas e fallback (ex.: D:, E:, Google Drive) para busca de mídia.
- Envio para X/Twitter e TikTok via scripts dedicados (fora do fluxo principal do YouTube).

---

## 4. O que não faz

- **Não gera** vídeos nem cria conteúdo audiovisual (usa arquivos já gerados por outro sistema).
- **Não edita** vídeos, thumbnails ou legendas (apenas envia o que está nas pastas).
- **Não agenda** data/hora de publicação no YouTube (publica ao enviar, dentro das regras da API).
- **Não é** um CMS nem dashboard web; a operação é por linha de comando e relatórios em arquivo.
- **Não valida** arquivos locais antes do upload (ex.: ffprobe/duração); validação é sobre vídeos já publicados no YouTube.
- **Não gerencia** múltiplos canais ou contas YouTube; focado em um canal/configuração.
- **Não substitui** o gerador de vídeos nem o banco do Blessed Quiz; apenas consome pastas e DB existentes.

---

## 5. Requisitos funcionais (resumidos)

| ID | Requisito | Prioridade |
|----|-----------|------------|
| RF01 | Upload automático para YouTube (vídeo, thumbnail, legendas, playlists, metadados e marcação no banco). | Alta |
| RF02 | Gerenciamento de quota (detecção, parada ao exceder, limite diário configurável). | Alta |
| RF03 | Saneamento automático (consistência banco/arquivos/YouTube, correções, checkpoint). | Alta |
| RF04 | Correção automática de uploads parciais (pós-processo faltante). | Média |
| RF05 | Validação de vídeos publicados e exclusão de defeituosos com marcação para regeneração. | Média |
| RF06 | Relatórios de BI (métricas, gráficos, PDF/CSV). | Média |
| RF07 | Sincronização em três vias (local, banco, YouTube). | Alta |
| RF08 | Limpeza automática (envios falhos e sucesso conforme regras). | Baixa |
| RF09 | Suporte a YouTube, X e TikTok (YouTube no fluxo principal; X e TikTok em scripts separados). | Média |
| RF10 | Sistema de checkpoint (sanitização e continuação após interrupção). | Média |

---

## 6. Requisitos não funcionais (resumidos)

| ID | Requisito | Critério |
|----|-----------|----------|
| RNF01 | Performance | Upload &lt; ~5 min/vídeo; sincronização &lt; ~2 s/vídeo; relatório &lt; ~10 min para ~2k vídeos. |
| RNF02 | Confiabilidade | Alta taxa de sucesso de upload; recuperação de erros temporários; consistência após sincronização. |
| RNF03 | Escalabilidade | Múltiplos tipos (Quizzes, Shorts, Long); idiomas (PT-BR, EN-US); até ordem de milhares de vídeos no banco. |
| RNF04 | Segurança | OAuth 2.0; credenciais em arquivo local; validação de entradas. |
| RNF05 | Usabilidade | Interface em linha de comando; progresso em tempo real; logs e documentação. |
| RNF06 | Manutenibilidade | Código documentado; testes automatizados; versionamento e documentação técnica. |
| RNF07 | Compatibilidade | Python 3.10+; Windows/Linux/macOS; YouTube Data API v3 (e APIs X/TikTok nos respectivos scripts). |

---

## 7. Referência rápida

- **Script principal (YouTube):** `BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py`
- **Validação de publicados:** `validate_all_published_videos.py` (--dry-run, --no-delete, --db-path)
- **Relatório/BI:** `report_generator.py` (integrado ao fluxo principal)
- **Documentação completa:** `DOCUMENTACAO_COMPLETA.md`
- **Página resumida:** `docs/mvp-requisitos.html`
