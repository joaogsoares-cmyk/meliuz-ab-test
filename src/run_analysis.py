#!/usr/bin/env python3
"""
run_analysis.py
----------------
Ponto de entrada único da solução. Roda a análise completa de um teste A/B
de cashback a partir de um CSV, gera o relatório e registra na planilha
de acompanhamento.

Exemplos:
    python run_analysis.py --file ../data/dataset_01_parceiroA.csv

    python run_analysis.py --file ../data/dataset_02_parceiroB.csv \\
        --sheet-id 1AbCdEfGhIjKlMnOpQrStUvWxYz \\
        --credentials ../credentials.json

Sem --sheet-id/--credentials, o registro cai automaticamente para um CSV
local em reports/planilha_acompanhamento.csv.
"""

from __future__ import annotations

import argparse
import os
import sys

from ab_test_analyzer import load_and_clean, analyze
from report_generator import generate_markdown_report
from sheets_writer import register_result


def main():
    parser = argparse.ArgumentParser(description="Analisa um teste A/B de cashback do Méliuz.")
    parser.add_argument("--file", required=True, help="Caminho do CSV do teste A/B.")
    parser.add_argument("--baseline", default=None,
                         help="Nome do grupo baseline/controle (padrão: Grupo 1, ou o menor "
                              "número encontrado nos nomes dos grupos).")
    parser.add_argument("--sheet-id", default=os.environ.get("MELIUZ_SHEET_ID"),
                         help="ID da planilha do Google Sheets (também pode vir de "
                              "$MELIUZ_SHEET_ID).")
    parser.add_argument("--credentials", default=os.environ.get("MELIUZ_GOOGLE_CREDENTIALS",
                                                                  "../credentials.json"),
                         help="Caminho do JSON da service account do Google.")
    parser.add_argument("--reports-dir", default="../reports",
                         help="Pasta onde salvar o relatório .md gerado.")
    parser.add_argument("--csv-fallback", default="../reports/planilha_acompanhamento.csv",
                         help="Caminho do CSV usado como fallback da planilha.")
    args = parser.parse_args()

    print(f"Lendo e limpando {args.file} ...")
    df = load_and_clean(args.file)

    print("Rodando análise estatística ...")
    result = analyze(df, baseline=args.baseline)

    print("Gerando relatório ...")
    report_md = generate_markdown_report(result)

    os.makedirs(args.reports_dir, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(args.file))[0]
    report_path = os.path.join(args.reports_dir, f"relatorio_{base_name}.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_md)
    print(f"Relatório salvo em: {report_path}")

    print("Registrando resultado na planilha de acompanhamento ...")
    status = register_result(result, args.sheet_id, args.credentials, args.csv_fallback)
    print(status)

    print()
    print("=" * 70)
    if result.vencedor:
        print(f"DECISÃO: escalar '{result.vencedor}' para 100% do tráfego "
              f"(confiança: {result.confianca})")
    else:
        print("DECISÃO: resultado inconclusivo — não escalar ainda.")
    print("=" * 70)

    return 0


if __name__ == "__main__":
    sys.exit(main())
