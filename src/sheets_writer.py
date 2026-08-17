"""
sheets_writer.py
-----------------
Registra o resultado de um teste A/B na planilha de acompanhamento.

Dois modos:
  - Google Sheets (via service account) — modo ideal, diferencial pedido no teste.
  - CSV local — fallback que sempre funciona, sem depender de credenciais.

Formato da linha (mínimo pedido no teste):
    nome do teste | descrição | resultado | decisão tomada
Colunas extras (contexto útil pra quem for olhar a planilha depois) também
são incluídas.
"""

from __future__ import annotations

import csv
import os
from datetime import datetime

from ab_test_analyzer import AnalysisResult

SHEET_HEADERS = [
    "Data do registro",
    "Nome do teste",
    "Descrição",
    "Período",
    "Variantes",
    "Resultado",
    "Decisão tomada",
    "Confiança",
]


def _build_row(result: AnalysisResult) -> list[str]:
    nome_teste = f"Cashback {result.parceiro} — {result.periodo_inicio} a {result.periodo_fim}"
    descricao = (
        f"Teste A/B de % de cashback para o parceiro {result.parceiro}, "
        f"comparando {len(result.grupos)} variantes ({', '.join(g.nome for g in result.grupos)})."
    )
    resumo_resultado = "; ".join(
        f"{g.nome}: margem líquida R$ {g.margem_liquida_total:,.0f}" for g in result.grupos
    )
    if result.vencedor:
        decisao = f"Escalar {result.vencedor} para 100% do tráfego"
    else:
        decisao = "Não escalar — resultado inconclusivo, estender teste"

    return [
        datetime.now().strftime("%Y-%m-%d %H:%M"),
        nome_teste,
        descricao,
        f"{result.periodo_inicio} a {result.periodo_fim}",
        ", ".join(g.nome for g in result.grupos),
        resumo_resultado,
        decisao,
        result.confianca,
    ]


# ---------------------------------------------------------------------------
# CSV (fallback / modo mínimo)
# ---------------------------------------------------------------------------

def append_to_csv(result: AnalysisResult, csv_path: str) -> None:
    row = _build_row(result)
    file_exists = os.path.isfile(csv_path)
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(SHEET_HEADERS)
        writer.writerow(row)


# ---------------------------------------------------------------------------
# Google Sheets (modo ideal)
# ---------------------------------------------------------------------------

def append_to_google_sheets(result: AnalysisResult, sheet_id: str, credentials_path: str,
                             worksheet_name: str = "Testes A/B") -> str:
    """Escreve a linha na planilha do Google Sheets. Retorna a URL da planilha.

    Requer uma service account com acesso de edição à planilha (compartilhar
    o e-mail da service account com permissão de Editor). Ver README.
    """
    import gspread
    from google.oauth2.service_account import Credentials

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_file(credentials_path, scopes=scopes)
    client = gspread.authorize(creds)

    sh = client.open_by_key(sheet_id)
    try:
        ws = sh.worksheet(worksheet_name)
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title=worksheet_name, rows=1000, cols=len(SHEET_HEADERS))
        ws.append_row(SHEET_HEADERS)
    else:
        if ws.row_count == 0 or not ws.row_values(1):
            ws.append_row(SHEET_HEADERS)

    ws.append_row(_build_row(result), value_input_option="USER_ENTERED")
    return f"https://docs.google.com/spreadsheets/d/{sheet_id}"


def register_result(result: AnalysisResult, sheet_id: str | None, credentials_path: str | None,
                     csv_fallback_path: str) -> str:
    """Tenta registrar no Google Sheets; se não houver credenciais/sheet_id
    configurados, ou se a chamada falhar, cai para o CSV local. Retorna uma
    mensagem descrevendo onde o resultado foi registrado."""
    if sheet_id and credentials_path and os.path.isfile(credentials_path):
        try:
            url = append_to_google_sheets(result, sheet_id, credentials_path)
            return f"Registrado no Google Sheets: {url}"
        except Exception as e:  # noqa: BLE001 - queremos degradar com qualquer erro de API
            print(f"[aviso] Falha ao escrever no Google Sheets ({e}). Usando CSV local.")

    append_to_csv(result, csv_fallback_path)
    return f"Registrado no CSV local: {csv_fallback_path}"
