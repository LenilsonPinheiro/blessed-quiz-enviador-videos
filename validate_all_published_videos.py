# -*- coding: utf-8 -*-
"""
Script para validar TODOS os vídeos publicados no canal do YouTube.

Este script:
1. Busca todos os vídeos do canal via YouTube Data API
2. Valida cada vídeo conforme critérios:
   - Vídeo existe e está acessível
   - Tem título (não vazio)
   - Tem legendas em idioma válido (pt, pt-BR, en, en-US, es, es-ES) quando exigido
   - Não está deletado, com upload falho ou rejeitado
   - (Opcional) Qualidade HD vs SD registrada
3. Deleta vídeos defeituosos do YouTube (opcional)
4. Marca vídeos no banco para regeneração (se encontrados no DB)
5. Gera relatório completo (validation_report.txt)

Uso:
    python validate_all_published_videos.py [--dry-run] [--no-delete] [--db-path CAMINHO]
    
    --dry-run: Apenas valida, não deleta nada
    --no-delete: Valida e reporta, mas não deleta vídeos defeituosos
    --db-path: Caminho para Blessed_Quiz.db (se diferente do padrão no V26_MultiSource)

Requisitos: Autenticação YouTube (token) e banco Blessed_Quiz.db acessível.
"""

import sys
import logging
import argparse
from pathlib import Path
from typing import Optional

# Adicionar o diretório atual ao path para importar módulos
sys.path.insert(0, str(Path(__file__).parent))

# Importar funções do script principal (V26 MultiSource - versão atual)
from BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource import (
    get_authenticated_service,
    initialize_summary_data,
    connect_db,
    DB_PATH,
    validate_all_published_videos,
    ConsoleColors,
)

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s [%(funcName)s:%(lineno)d] - %(message)s',
    handlers=[
        logging.FileHandler("validate_all_published_videos.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def print_summary_report(validation_stats: dict):
    """Imprime relatório resumido da validação."""
    print("\n" + "=" * 80)
    print(f"{ConsoleColors.BOLD}{ConsoleColors.HEADER}RELATÓRIO COMPLETO DE VALIDAÇÃO{ConsoleColors.ENDC}")
    print("=" * 80)
    
    total_found = validation_stats.get('total_videos_found', 0)
    total_validated = validation_stats.get('videos_validated', 0)
    total_valid = validation_stats.get('videos_valid', 0)
    total_defective = validation_stats.get('videos_defective', 0)
    total_deleted = validation_stats.get('videos_deleted', 0)
    total_marked = validation_stats.get('videos_marked_for_regen', 0)
    total_not_in_db = validation_stats.get('videos_not_in_db', 0)
    
    print(f"\n{ConsoleColors.OKCYAN}Estatísticas Gerais:{ConsoleColors.ENDC}")
    print(f"  Total de vídeos encontrados no canal: {ConsoleColors.BOLD}{total_found}{ConsoleColors.ENDC}")
    print(f"  Vídeos validados: {ConsoleColors.BOLD}{total_validated}{ConsoleColors.ENDC}")
    
    if total_found > 0:
        validation_percentage = (total_validated / total_found) * 100
        print(f"  Progresso da validação: {validation_percentage:.1f}%")
    
    print(f"  Vídeos válidos: {ConsoleColors.OKGREEN}{ConsoleColors.BOLD}{total_valid}{ConsoleColors.ENDC}")
    print(f"  Vídeos defeituosos: {ConsoleColors.FAIL}{ConsoleColors.BOLD}{total_defective}{ConsoleColors.ENDC}")
    
    if total_defective > 0 and total_validated > 0:
        defective_percentage = (total_defective / total_validated) * 100
        print(f"  Taxa de defeituosos: {defective_percentage:.2f}%")
    
    print(f"  Vídeos deletados: {ConsoleColors.WARNING}{ConsoleColors.BOLD}{total_deleted}{ConsoleColors.ENDC}")
    print(f"  Vídeos marcados para regeneração: {ConsoleColors.OKCYAN}{ConsoleColors.BOLD}{total_marked}{ConsoleColors.ENDC}")
    print(f"  Vídeos não encontrados no banco: {ConsoleColors.WARNING}{ConsoleColors.BOLD}{total_not_in_db}{ConsoleColors.ENDC}")
    
    # Aviso se não validou todos
    if total_validated < total_found:
        remaining = total_found - total_validated
        print(f"\n{ConsoleColors.WARNING}ATENÇÃO: {remaining} vídeos não foram validados (possível quota excedida ou erro){ConsoleColors.ENDC}")
    
    # Detalhes de vídeos defeituosos
    defective_videos = validation_stats.get('defective_videos_details', [])
    if defective_videos:
        print(f"\n{ConsoleColors.FAIL}Vídeos Defeituosos Encontrados:{ConsoleColors.ENDC}")
        for idx, video in enumerate(defective_videos, 1):
            print(f"\n  {idx}. {ConsoleColors.BOLD}Video ID: {video.get('video_id')}{ConsoleColors.ENDC}")
            print(f"     Título: {video.get('title', 'Unknown')[:60]}...")
            print(f"     Problemas: {', '.join(video.get('issues', []))}")
    
    # Erros
    errors = validation_stats.get('errors', [])
    if errors:
        print(f"\n{ConsoleColors.FAIL}Erros Encontrados:{ConsoleColors.ENDC}")
        for error in errors:
            print(f"  - {error}")
    
    print("\n" + "=" * 80)

def main():
    parser = argparse.ArgumentParser(
        description="Valida TODOS os vídeos publicados no canal do YouTube"
    )
    parser.add_argument("--dry-run", action="store_true", 
                       help="Apenas valida, não deleta nada (modo de teste)")
    parser.add_argument("--no-delete", action="store_true",
                       help="Valida e reporta, mas não deleta vídeos defeituosos")
    parser.add_argument("--db-path", type=str, default=None,
                       help="Caminho alternativo para o banco Blessed_Quiz.db (opcional)")
    
    args = parser.parse_args()
    
    delete_defective = not (args.dry_run or args.no_delete)
    db_path = Path(args.db_path) if args.db_path else DB_PATH
    
    logging.info("=" * 80)
    logging.info("VALIDATION OF ALL PUBLISHED VIDEOS")
    logging.info("=" * 80)
    
    if args.dry_run:
        logging.info("MODO DRY-RUN: Apenas validação, nenhuma deleção será realizada")
        print(f"{ConsoleColors.WARNING}MODO DRY-RUN: Apenas validação, nenhuma deleção será realizada{ConsoleColors.ENDC}")
    elif args.no_delete:
        logging.info("MODO NO-DELETE: Validação e relatório, mas sem deletar vídeos")
        print(f"{ConsoleColors.WARNING}MODO NO-DELETE: Validação e relatório, mas sem deletar vídeos{ConsoleColors.ENDC}")
    else:
        logging.warning("MODO COMPLETO: Vídeos defeituosos serão DELETADOS permanentemente!")
        print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}ATENÇÃO: MODO COMPLETO - Vídeos defeituosos serão DELETADOS permanentemente!{ConsoleColors.ENDC}")
        response = input("Deseja continuar? (sim/não): ")
        if response.lower() not in ['sim', 's', 'yes', 'y']:
            print("Operação cancelada pelo usuário.")
            sys.exit(0)
    
    # Inicializar
    summary_data = initialize_summary_data()
    
    # Autenticar com YouTube
    youtube_service = get_authenticated_service(summary_data)
    if not youtube_service:
        logging.critical("Failed to authenticate with YouTube. Exiting.")
        print(f"{ConsoleColors.FAIL}Falha na autenticação com YouTube. Saindo.{ConsoleColors.ENDC}")
        sys.exit(1)
    
    # Conectar ao banco
    db_conn = connect_db(db_path)
    if not db_conn:
        logging.critical("Failed to connect to database. Exiting.")
        print(f"{ConsoleColors.FAIL}Falha na conexão com o banco de dados. Saindo.{ConsoleColors.ENDC}")
        sys.exit(1)
    
    try:
        print(f"\n{ConsoleColors.OKCYAN}{'='*80}{ConsoleColors.ENDC}")
        print(f"{ConsoleColors.BOLD}{ConsoleColors.OKCYAN}INICIANDO VALIDAÇÃO COMPLETA{ConsoleColors.ENDC}")
        print(f"{ConsoleColors.OKCYAN}{'='*80}{ConsoleColors.ENDC}\n")
        
        # Executar validação completa
        validation_stats = validate_all_published_videos(
            youtube_service,
            db_conn,
            summary_data,
            delete_defective=delete_defective
        )
        
        print(f"\n{ConsoleColors.OKGREEN}{'='*80}{ConsoleColors.ENDC}")
        print(f"{ConsoleColors.BOLD}{ConsoleColors.OKGREEN}VALIDAÇÃO CONCLUÍDA{ConsoleColors.ENDC}")
        print(f"{ConsoleColors.OKGREEN}{'='*80}{ConsoleColors.ENDC}\n")
        
        # Imprimir relatório
        print_summary_report(validation_stats)
        
        # Salvar relatório em arquivo
        report_file = Path("validation_report.txt")
        with report_file.open('w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("RELATÓRIO COMPLETO DE VALIDAÇÃO\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Total de vídeos encontrados: {validation_stats.get('total_videos_found', 0)}\n")
            f.write(f"Vídeos validados: {validation_stats.get('videos_validated', 0)}\n")
            f.write(f"Vídeos válidos: {validation_stats.get('videos_valid', 0)}\n")
            f.write(f"Vídeos defeituosos: {validation_stats.get('videos_defective', 0)}\n")
            f.write(f"Vídeos deletados: {validation_stats.get('videos_deleted', 0)}\n")
            f.write(f"Vídeos marcados para regeneração: {validation_stats.get('videos_marked_for_regen', 0)}\n")
            f.write(f"Vídeos não encontrados no banco: {validation_stats.get('videos_not_in_db', 0)}\n\n")
            
            if validation_stats.get('defective_videos_details'):
                f.write("Vídeos Defeituosos:\n")
                f.write("-" * 80 + "\n")
                for video in validation_stats['defective_videos_details']:
                    f.write(f"Video ID: {video.get('video_id')}\n")
                    f.write(f"Título: {video.get('title', 'Unknown')}\n")
                    f.write(f"Problemas: {', '.join(video.get('issues', []))}\n")
                    f.write("-" * 80 + "\n")
        
        logging.info(f"Relatório salvo em: {report_file}")
        print(f"\n{ConsoleColors.OKGREEN}Relatório salvo em: {report_file}{ConsoleColors.ENDC}")
        
        # Exit code baseado nos resultados
        if validation_stats.get('videos_defective', 0) > 0:
            sys.exit(1)  # Há vídeos defeituosos
        else:
            sys.exit(0)  # Tudo OK
            
    except KeyboardInterrupt:
        logging.warning("Script interrupted by user (Ctrl+C).")
        print(f"\n{ConsoleColors.WARNING}Script interrompido pelo usuário.{ConsoleColors.ENDC}")
        sys.exit(1)
    except Exception as e:
        logging.critical(f"Unexpected error: {e}", exc_info=True)
        print(f"\n{ConsoleColors.FAIL}Erro inesperado: {e}{ConsoleColors.ENDC}")
        sys.exit(1)
    finally:
        if db_conn:
            db_conn.close()

if __name__ == "__main__":
    main()

