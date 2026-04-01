# -*- coding: utf-8 -*-
"""
Gera o arquivo MVP_REQUISITOS_RESUMIDO.docx a partir do conteúdo definido.
Requer: pip install python-docx (ou poetry add --group dev python-docx).

Uso (na raiz do projeto ENVIADOR DE VIDEOS):
    python scripts/generate_mvp_docx.py
    poetry run python scripts/generate_mvp_docx.py
"""
from pathlib import Path

try:
    from docx import Document
    from docx.shared import Pt
except ImportError:
    raise SystemExit(
        "Erro: python-docx não instalado. Execute: pip install python-docx ou poetry add --group dev python-docx"
    )

# Raiz do projeto = pasta pai de scripts/
ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = ROOT / "MVP_REQUISITOS_RESUMIDO.docx"


def set_heading(doc, text: str, level: int = 1):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    if level == 1:
        run.font.size = Pt(16)
    else:
        run.font.size = Pt(12)
    p.space_after = Pt(6)
    return p


def add_para(doc, text: str, bold: bool = False):
    p = doc.add_paragraph(text)
    if bold:
        for run in p.runs:
            run.bold = True
    p.space_after = Pt(4)
    return p


def add_table(doc, headers: list, rows: list):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    hrow = t.rows[0].cells
    for i, h in enumerate(headers):
        hrow[i].text = h
        for p in hrow[i].paragraphs:
            for r in p.runs:
                r.bold = True
    for ri, row in enumerate(rows):
        for ci, cell in enumerate(row):
            if ci < len(t.rows[ri + 1].cells):
                t.rows[ri + 1].cells[ci].text = str(cell)
    doc.add_paragraph()
    return t


def main():
    doc = Document()
    doc.add_paragraph("Blessed Quiz — Enviador de Vídeos", style="Title")
    doc.add_paragraph("MVP e Requisitos Resumidos (Funcionais e Não Funcionais)", style="Subtitle")
    doc.add_paragraph("Versão: 26 (MultiSource) · Data: 2026-03-10 · Status: Produção")
    doc.add_paragraph()

    set_heading(doc, "1. Para que serve", level=1)
    add_para(
        doc,
        "Sistema de envio automatizado e sincronizado de vídeos Shorts (Blessed Quiz) para o YouTube, "
        "com consistência entre arquivos locais, banco SQLite e canal. Inclui saneamento, correção de envios parciais, "
        "validação de vídeos defeituosos e relatórios de BI. Suporta também envio para X/Twitter e TikTok via scripts separados."
    )

    set_heading(doc, "2. MVP (Produto Mínimo Viável)", level=1)
    add_table(
        doc,
        ["Componente", "Descrição"],
        [
            ("Upload YouTube", "Enviar vídeos (.mp4), thumbnail, legendas (.srt) e metadados para YouTube Shorts; adição a playlists e atualização do banco."),
            ("Multi-tipo e idioma", "Tipos: Quizzes, Shorts Salmos, Long Psalms. Idiomas: PT-BR, EN-US."),
            ("Quota e limite diário", "Respeitar quota da API; parar ao exceder; limite diário configurável (ex.: 20 vídeos)."),
            ("Sincronização", "Alinhar pasta local (Source/Sended), banco (video_id_youtube, datas) e YouTube."),
            ("Saneamento", "Corrigir inconsistências (playlists, órfãos); checkpoint para continuar de onde parou."),
            ("Validação e limpeza", "Validar publicados (título, legendas, status); opção de deletar defeituosos e marcar para regeneração."),
            ("Relatório (BI)", "Relatório (PDF/CSV) com métricas de engajamento e sincronização."),
        ],
    )
    add_para(doc, "Fora do MVP: geração de vídeos (outro sistema), edição de conteúdo, agendamento de publicações, dashboard web.", bold=True)

    set_heading(doc, "3. O que faz", level=1)
    for item in [
        "Upload automático para YouTube (vídeo, thumbnail, legendas, playlists, metadados).",
        "Saneamento automático: consistência banco ↔ arquivos ↔ YouTube; correção de playlists e checkpoint.",
        "Correção de uploads parciais (vídeo enviado sem pós-processo concluído).",
        "Validação de vídeos publicados e exclusão de defeituosos (opcional), com marcação no banco para regeneração.",
        "Gerenciamento de quota (detecção, parada, limites diários).",
        "Relatórios de BI (métricas, gráficos, exportação PDF/CSV).",
        "Limpeza de envios falhos e de sucesso (conforme regras).",
        "Suporte a múltiplas unidades/pastas e fallback (D:, E:, Google Drive).",
        "Envio para X/Twitter e TikTok via scripts dedicados.",
    ]:
        add_para(doc, "• " + item)

    set_heading(doc, "4. O que não faz", level=1)
    for item in [
        "Não gera vídeos nem cria conteúdo audiovisual.",
        "Não edita vídeos, thumbnails ou legendas.",
        "Não agenda data/hora de publicação no YouTube.",
        "Não é CMS nem dashboard web; operação por linha de comando e relatórios em arquivo.",
        "Não valida arquivos locais antes do upload (ex.: ffprobe); validação é sobre vídeos já publicados.",
        "Não gerencia múltiplos canais ou contas YouTube.",
        "Não substitui o gerador de vídeos nem o banco do Blessed Quiz.",
    ]:
        add_para(doc, "• " + item)

    set_heading(doc, "5. Requisitos funcionais (resumidos)", level=1)
    add_table(
        doc,
        ["ID", "Requisito", "Prioridade"],
        [
            ("RF01", "Upload automático para YouTube (vídeo, thumbnail, legendas, playlists, metadados e marcação no banco)", "Alta"),
            ("RF02", "Gerenciamento de quota (detecção, parada ao exceder, limite diário configurável)", "Alta"),
            ("RF03", "Saneamento automático (consistência banco/arquivos/YouTube, correções, checkpoint)", "Alta"),
            ("RF04", "Correção automática de uploads parciais (pós-processo faltante)", "Média"),
            ("RF05", "Validação de vídeos publicados e exclusão de defeituosos com marcação para regeneração", "Média"),
            ("RF06", "Relatórios de BI (métricas, gráficos, PDF/CSV)", "Média"),
            ("RF07", "Sincronização em três vias (local, banco, YouTube)", "Alta"),
            ("RF08", "Limpeza automática (envios falhos e sucesso conforme regras)", "Baixa"),
            ("RF09", "Suporte a YouTube, X e TikTok (YouTube no fluxo principal; X e TikTok em scripts separados)", "Média"),
            ("RF10", "Sistema de checkpoint (sanitização e continuação após interrupção)", "Média"),
        ],
    )

    set_heading(doc, "6. Requisitos não funcionais (resumidos)", level=1)
    add_table(
        doc,
        ["ID", "Requisito", "Critério"],
        [
            ("RNF01", "Performance", "Upload < ~5 min/vídeo; sincronização < ~2 s/vídeo; relatório < ~10 min para ~2k vídeos."),
            ("RNF02", "Confiabilidade", "Alta taxa de sucesso; recuperação de erros temporários; consistência após sincronização."),
            ("RNF03", "Escalabilidade", "Múltiplos tipos e idiomas; até ordem de milhares de vídeos no banco."),
            ("RNF04", "Segurança", "OAuth 2.0; credenciais em arquivo local; validação de entradas."),
            ("RNF05", "Usabilidade", "Interface em linha de comando; progresso em tempo real; logs e documentação."),
            ("RNF06", "Manutenibilidade", "Código documentado; testes automatizados; versionamento e documentação técnica."),
            ("RNF07", "Compatibilidade", "Python 3.10+; Windows/Linux/macOS; YouTube Data API v3 (e APIs X/TikTok nos respectivos scripts)."),
        ],
    )

    set_heading(doc, "7. Referência rápida", level=1)
    add_para(doc, "Script principal (YouTube): BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py")
    add_para(doc, "Validação de publicados: validate_all_published_videos.py (--dry-run, --no-delete, --db-path)")
    add_para(doc, "Relatório/BI: report_generator.py")
    add_para(doc, "Documentação completa: DOCUMENTACAO_COMPLETA.md")
    add_para(doc, "Página resumida: docs/mvp-requisitos.html")

    doc.save(OUTPUT_PATH)
    print(f"DOCX gerado: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
