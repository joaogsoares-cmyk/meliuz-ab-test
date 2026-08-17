"""
report_generator.py
--------------------
Gera o relatório final (Markdown) a partir de um AnalysisResult,
em formato apresentável para um gestor.
"""

from __future__ import annotations
from datetime import datetime

import math

from ab_test_analyzer import AnalysisResult
from formatting import fmt_money as _fmt_money, fmt_pct as _fmt_pct


def _fmt_delta(v: float) -> str:
    if math.isinf(v):
        return "N/A (base zero)"
    if math.isnan(v):
        return "N/A"
    return f"{v:+.1f}%"


def generate_markdown_report(result: AnalysisResult) -> str:
    lines: list[str] = []
    add = lines.append

    add(f"# Relatório de Teste A/B — Cashback {result.parceiro}")
    add("")
    add(f"**Período analisado:** {result.periodo_inicio} a {result.periodo_fim}  ")
    add(f"**Variantes testadas:** {', '.join(g.nome for g in result.grupos)}  ")
    add(f"**Baseline (controle):** {result.baseline}  ")
    add(f"**Gerado em:** {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    add("")

    # -- Recomendação em destaque -------------------------------------------------
    add("## 🎯 Recomendação")
    add("")
    if result.vencedor:
        add(f"> **Escalar `{result.vencedor}` para 100% do tráfego.** "
            f"(confiança: **{result.confianca}**)")
    else:
        add("> **Não escalar nenhuma variante ainda.** Resultado estatisticamente "
            "inconclusivo — recomenda-se estender o teste.")
    add("")
    for j in result.justificativa:
        add(f"- {j}")
    add("")

    if result.alertas:
        add("### ⚠️ Pontos de atenção")
        add("")
        for a in result.alertas:
            add(f"- {a}")
        add("")

    # -- Tabela resumo por grupo ---------------------------------------------------
    add("## Resumo por variante")
    add("")
    header = ("| Grupo | Dias | Compradores | Vendas (GMV) | Comissão | Cashback | "
               "Margem líquida | Ticket médio | Take rate | Cashback rate | "
               "Eficiência cashback |")
    sep = "|---|---|---|---|---|---|---|---|---|---|---|"
    add(header)
    add(sep)
    for g in result.grupos:
        marker = " 🏆" if g.nome == result.vencedor else ""
        add(
            f"| {g.nome}{marker} | {g.dias} | {g.compradores_total:,} | "
            f"{_fmt_money(g.vendas_total)} | {_fmt_money(g.comissao_total)} | "
            f"{_fmt_money(g.cashback_total)} | {_fmt_money(g.margem_liquida_total)} | "
            f"{_fmt_money(g.ticket_medio)} | {_fmt_pct(g.take_rate*100)} | "
            f"{_fmt_pct(g.cashback_rate*100)} | {g.eficiencia_cashback:.2f}x |"
        )
    add("")
    add("*Margem líquida = comissão recebida do parceiro − cashback pago ao usuário. "
        "Eficiência do cashback = quantos reais de venda cada real de cashback gerou.*")
    add("")

    # -- Testes estatísticos --------------------------------------------------------
    add("## Testes de significância estatística")
    add("")
    add("Comparações pareadas por data (mesmo dia, grupos diferentes), usando teste "
        "de Wilcoxon (ou Mann-Whitney quando não há pareamento completo), com correção "
        f"de Bonferroni para múltiplas comparações. α = 0.05.")
    add("")
    add("| Métrica | Comparação | Média A | Média B | Δ% | p-valor (ajustado) | Significativo? |")
    add("|---|---|---|---|---|---|---|")
    for c in result.comparacoes:
        sig = "✅ Sim" if c.significativo else "❌ Não"
        add(
            f"| {c.metrica} | {c.grupo_a} vs {c.grupo_b} | {c.media_a:,.1f} | "
            f"{c.media_b:,.1f} | {_fmt_delta(c.delta_pct)} | {c.p_value:.4f} | {sig} |"
        )
    add("")

    # -- Qualidade dos dados ----------------------------------------------------
    df = result.df
    n_removidas = df.attrs.get("n_linhas_removidas_erro", 0)
    n_dupes = df.attrs.get("n_duplicatas_removidas", 0)
    if n_removidas or n_dupes:
        add("## Qualidade dos dados")
        add("")
        if n_removidas:
            add(f"- {n_removidas} linha(s) removida(s) por dados inválidos/ausentes.")
        if n_dupes:
            add(f"- {n_dupes} linha(s) duplicada(s) (mesma data + grupo) removida(s).")
        add("")

    add("---")
    add(f"*Relatório gerado automaticamente pela solução de análise de testes A/B "
        f"de Operações Integradas.*")

    return "\n".join(lines)
