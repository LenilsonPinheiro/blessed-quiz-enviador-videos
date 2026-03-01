#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
⚠️ AVISO OBRIGATÓRIO: Antes de modificar este arquivo, leia AVISOS_OBRIGATORIOS_IA.md

Script para Executar TODOS os Testes do Projeto

Este script executa todos os testes, incluindo:
- Testes unitários
- Testes de integração
- Testes de documentação
- Testes dos testes (meta-testes)
- Validação de documentação
"""

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def run_tests():
    """Executa todos os testes do projeto"""
    print("="*80)
    print("🧪 EXECUTANDO TODOS OS TESTES DO PROJETO BLESSED QUIZ")
    print("="*80)
    print()
    
    # Executar pytest com todos os testes
    cmd = [
        sys.executable, "-m", "pytest",
        "tests/",
        "-v",
        "--tb=short",
        "--color=yes"
    ]
    
    print(f"Comando: {' '.join(cmd)}")
    print()
    
    result = subprocess.run(cmd, cwd=PROJECT_ROOT)
    
    print()
    print("="*80)
    if result.returncode == 0:
        print("✅ TODOS OS TESTES PASSARAM!")
    else:
        print("❌ ALGUNS TESTES FALHARAM!")
    print("="*80)
    
    return result.returncode


def run_tests_with_coverage():
    """Executa testes com cobertura"""
    print("="*80)
    print("📊 EXECUTANDO TESTES COM COBERTURA")
    print("="*80)
    print()
    
    cmd = [
        sys.executable, "-m", "pytest",
        "tests/",
        "--cov=report_generator",
        "--cov=BlessedQuizz_Short_youtube_sender_Choicer_V24",
        "--cov-report=term-missing",
        "--cov-report=html",
        "-v"
    ]
    
    result = subprocess.run(cmd, cwd=PROJECT_ROOT)
    
    print()
    print("="*80)
    print("📊 Relatório de cobertura gerado em: htmlcov/index.html")
    print("="*80)
    
    return result.returncode


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Executa todos os testes do projeto")
    parser.add_argument("--coverage", action="store_true", help="Executa com relatório de cobertura")
    args = parser.parse_args()
    
    if args.coverage:
        exit_code = run_tests_with_coverage()
    else:
        exit_code = run_tests()
    
    sys.exit(exit_code)

