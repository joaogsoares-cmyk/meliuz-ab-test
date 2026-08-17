"""
ab_test_analyzer.py
--------------------
Núcleo reutilizável para análise de testes A/B de cashback do Méliuz.

Não depende do parceiro, do número de variantes ou do período do teste:
tudo é inferido dinamicamente a partir do CSV recebido.

Uso como biblioteca:
    from ab_test_analyzer import load_and_clean, analyze

    df = load_and_clean("dataset_01_parceiroA.csv")
    result = analyze(df)

Uso via CLI: veja run_analysis.py
"""

from __future__ import annotations

import re
import itertools
from dataclasses import dataclass, field
from typing import Optional

import pandas as pd
import numpy as np
from scipy import stats

from formatting import fmt_money

CURRENCY_COLS = ["comissão", "cashback", "vendas totais"]
REQUIRED_COLS = [
    "Data",
    "Grupos de usuários",
    "Parceiro",
    "compradores",
    "comissão",
    "cashback",
    "vendas totais",
]

ALPHA = 0.05  # nível de significância padrão


# ---------------------------------------------------------------------------
# 1. Carga e limpeza dos dados
# ---------------------------------------------------------------------------

def _parse_currency(value) -> float:
    """Converte 'R$ 10.273' (padrão BR, sem centavos ou com centavos) em float.

    Robusto a: espaços extras, ausência do 'R$', separador de milhar '.',
    separador decimal ',', valores já numéricos, e valores vazios/NaN.
    """
    if pd.isna(value):
        return np.nan
    if isinstance(value, (int, float)):
        return float(value)

    s = str(value).strip()
    s = s.replace("R$", "").replace("r$", "").strip()
    if s == "":
        return np.nan

    # Padrão BR: milhar '.', decimal ','. Se não houver vírgula, o ponto é milhar.
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    else:
        # ponto pode ser separador de milhar (ex: 10.273) -> remove
        # (mas preserva caso raro de já vir em formato decimal americano com 1 ponto e <=2 casas)
        parts = s.split(".")
        if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3):
            s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return np.nan


def load_and_clean(path: str) -> pd.DataFrame:
    """Carrega o CSV do teste A/B e devolve um DataFrame limpo e tipado.

    Levanta ValueError com mensagem clara se o schema não bater ou se
    os dados vierem degenerados demais para análise (ex: só 1 variante).
    """
    df = pd.read_csv(path, dtype=str, encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]

    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise ValueError(
            f"CSV fora do schema esperado. Colunas faltando: {missing}. "
            f"Colunas encontradas: {list(df.columns)}"
        )

    df = df.copy()

    # Datas (schema oficial é YYYY-MM-DD, mas caímos para parsing genérico
    # se algum valor fugir do formato em vez de descartar a linha inteira)
    datas = pd.to_datetime(df["Data"], format="%Y-%m-%d", errors="coerce")
    ainda_invalidas = datas.isna() & df["Data"].notna()
    if ainda_invalidas.any():
        datas.loc[ainda_invalidas] = pd.to_datetime(
            df.loc[ainda_invalidas, "Data"], errors="coerce"
        )
    df["Data"] = datas
    n_bad_dates = df["Data"].isna().sum()

    # Numéricos
    df["compradores"] = pd.to_numeric(df["compradores"], errors="coerce")
    for col in CURRENCY_COLS:
        df[col] = df[col].apply(_parse_currency)

    n_before = len(df)
    df = df.dropna(subset=["Data", "compradores"] + CURRENCY_COLS)
    n_dropped = n_before - len(df)

    df["Grupos de usuários"] = df["Grupos de usuários"].str.strip()
    df["Parceiro"] = df["Parceiro"].str.strip()

    # Remove duplicatas exatas (mesmo dia + grupo reportado 2x)
    dup_mask = df.duplicated(subset=["Data", "Grupos de usuários"], keep="first")
    n_dupes = dup_mask.sum()
    df = df[~dup_mask]

    groups = df["Grupos de usuários"].unique()
    if len(groups) < 2:
        raise ValueError(
            f"É preciso de pelo menos 2 variantes para comparar. "
            f"Encontrado: {list(groups)}"
        )

    df.attrs["n_linhas_removidas_erro"] = int(n_dropped)
    df.attrs["n_datas_invalidas"] = int(n_bad_dates)
    df.attrs["n_duplicatas_removidas"] = int(n_dupes)
    df.attrs["source_path"] = path

    return df.sort_values(["Grupos de usuários", "Data"]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 2. Estruturas de resultado
# ---------------------------------------------------------------------------

@dataclass
class GroupSummary:
    nome: str
    dias: int
    compradores_total: int
    comissao_total: float
    cashback_total: float
    vendas_total: float
    margem_liquida_total: float
    ticket_medio: float
    take_rate: float          # comissão / vendas
    cashback_rate: float      # cashback / vendas
    eficiencia_cashback: float  # vendas / cashback (R$ vendido por R$ de cashback)
    margem_por_comprador: float
    compradores_dia_medio: float


@dataclass
class PairComparison:
    grupo_a: str
    grupo_b: str
    metrica: str
    media_a: float
    media_b: float
    delta_pct: float
    p_value: float
    significativo: bool
    teste: str


@dataclass
class AnalysisResult:
    parceiro: str
    periodo_inicio: str
    periodo_fim: str
    grupos: list[GroupSummary]
    comparacoes: list[PairComparison]  # todas as métricas x todos os pares
    baseline: str
    vencedor: Optional[str]
    confianca: str  # "alta" | "moderada" | "baixa" | "inconclusiva"
    justificativa: list[str]
    alertas: list[str]
    df: pd.DataFrame = field(repr=False, default=None)


# ---------------------------------------------------------------------------
# 3. Métricas por grupo
# ---------------------------------------------------------------------------

def _group_summary(df: pd.DataFrame, grupo: str) -> GroupSummary:
    g = df[df["Grupos de usuários"] == grupo]
    compradores_total = int(g["compradores"].sum())
    comissao_total = float(g["comissão"].sum())
    cashback_total = float(g["cashback"].sum())
    vendas_total = float(g["vendas totais"].sum())
    margem = comissao_total - cashback_total

    return GroupSummary(
        nome=grupo,
        dias=len(g),
        compradores_total=compradores_total,
        comissao_total=comissao_total,
        cashback_total=cashback_total,
        vendas_total=vendas_total,
        margem_liquida_total=margem,
        ticket_medio=vendas_total / compradores_total if compradores_total else np.nan,
        take_rate=comissao_total / vendas_total if vendas_total else np.nan,
        cashback_rate=cashback_total / vendas_total if vendas_total else np.nan,
        eficiencia_cashback=vendas_total / cashback_total if cashback_total else np.inf,
        margem_por_comprador=margem / compradores_total if compradores_total else np.nan,
        compradores_dia_medio=compradores_total / len(g) if len(g) else np.nan,
    )


# ---------------------------------------------------------------------------
# 4. Testes estatísticos (pareados por data quando possível)
# ---------------------------------------------------------------------------

def _daily_series(df: pd.DataFrame, grupo: str, metric_col: str) -> pd.Series:
    g = df[df["Grupos de usuários"] == grupo].set_index("Data")
    return g[metric_col]


def _compare_pair(df: pd.DataFrame, ga: str, gb: str, metric_col: str,
                   metric_label: str, n_comparisons: int) -> PairComparison:
    sa = _daily_series(df, ga, metric_col)
    sb = _daily_series(df, gb, metric_col)

    common_dates = sa.index.intersection(sb.index)
    paired = len(common_dates) >= max(len(sa), len(sb)) * 0.9  # praticamente todo pareado

    if paired and len(common_dates) >= 5:
        a = sa.loc[common_dates].values
        b = sb.loc[common_dates].values
        diffs = a - b
        if np.allclose(diffs, 0):
            p = 1.0
        else:
            # Wilcoxon pareado: não assume normalidade, robusto a outliers/dados ruins
            try:
                _, p = stats.wilcoxon(a, b)
            except ValueError:
                _, p = stats.ttest_rel(a, b)
        teste = "Wilcoxon pareado (por data)"
    else:
        a = sa.values
        b = sb.values
        _, p = stats.mannwhitneyu(a, b, alternative="two-sided")
        teste = "Mann-Whitney U (não pareado)"

    media_a, media_b = float(np.mean(a)), float(np.mean(b))
    if media_b:
        delta_pct = (media_a - media_b) / media_b * 100
    elif media_a:
        delta_pct = np.inf  # b é zero e a não é: variação "infinita"
    else:
        delta_pct = 0.0

    # Correção de Bonferroni para múltiplas comparações
    p_ajustado = min(p * n_comparisons, 1.0)

    return PairComparison(
        grupo_a=ga, grupo_b=gb, metrica=metric_label,
        media_a=media_a, media_b=media_b, delta_pct=delta_pct,
        p_value=p_ajustado, significativo=p_ajustado < ALPHA, teste=teste,
    )


# ---------------------------------------------------------------------------
# 5. Orquestração + decisão
# ---------------------------------------------------------------------------

METRICS_TO_TEST = [
    ("margem_dia", "Margem líquida diária (comissão - cashback)"),
    ("vendas totais", "Vendas totais (GMV) diárias"),
    ("compradores", "Compradores diários"),
]


def analyze(df: pd.DataFrame, baseline: Optional[str] = None) -> AnalysisResult:
    df = df.copy()
    df["margem_dia"] = df["comissão"] - df["cashback"]

    grupos_nomes = sorted(df["Grupos de usuários"].unique())
    grupos = [_group_summary(df, g) for g in grupos_nomes]

    if baseline is None:
        # Baseline = grupo com nome "menor" na ordenação natural (Grupo 1, se existir)
        baseline = sorted(
            grupos_nomes,
            key=lambda x: (
                int(m.group()) if (m := re.search(r"\d+", x)) else 0,
                x,
            ),
        )[0]

    pares = list(itertools.combinations(grupos_nomes, 2))
    n_comparacoes = len(pares) * len(METRICS_TO_TEST)

    comparacoes: list[PairComparison] = []
    for col, label in METRICS_TO_TEST:
        for ga, gb in pares:
            comparacoes.append(_compare_pair(df, ga, gb, col, label, n_comparacoes))

    vencedor, confianca, justificativa, alertas = _decide(grupos, comparacoes, baseline)

    return AnalysisResult(
        parceiro=str(df["Parceiro"].iloc[0]),
        periodo_inicio=str(df["Data"].min().date()),
        periodo_fim=str(df["Data"].max().date()),
        grupos=grupos,
        comparacoes=comparacoes,
        baseline=baseline,
        vencedor=vencedor,
        confianca=confianca,
        justificativa=justificativa,
        alertas=alertas,
        df=df,
    )


def _decide(grupos: list[GroupSummary], comparacoes: list[PairComparison], baseline: str):
    """Decide qual variante escalar, priorizando margem líquida (impacto direto
    no resultado do Méliuz), mas cruzando com GMV e volume de compradores para
    detectar trade-offs (ex: mais vendas só porque o cashback está subsidiando
    pesado a margem)."""

    justificativa: list[str] = []
    alertas: list[str] = []

    by_margem = sorted(grupos, key=lambda g: g.margem_liquida_total, reverse=True)
    lider_margem = by_margem[0]

    margem_comps = [c for c in comparacoes if c.metrica.startswith("Margem")]
    vendas_comps = [c for c in comparacoes if c.metrica.startswith("Vendas")]

    def envolve(c: PairComparison, grupo: str) -> bool:
        return grupo in (c.grupo_a, c.grupo_b)

    def lider_esta_a_favor(c: PairComparison, lider: str) -> bool:
        if c.grupo_a == lider:
            return c.media_a > c.media_b
        return c.media_b > c.media_a

    comps_lider = [c for c in margem_comps if envolve(c, lider_margem.nome)]
    significativo_vs_todos = all(
        c.significativo and lider_esta_a_favor(c, lider_margem.nome) for c in comps_lider
    )
    algum_significativo_a_favor = any(
        c.significativo and lider_esta_a_favor(c, lider_margem.nome) for c in comps_lider
    )

    # Checa trade-off: algum grupo tem GMV/volume maior que o líder de margem?
    lider_vendas = max(grupos, key=lambda g: g.vendas_total)
    trade_off = lider_vendas.nome != lider_margem.nome

    if trade_off:
        delta_vendas = (
            (lider_vendas.vendas_total - lider_margem.vendas_total)
            / lider_margem.vendas_total * 100
        )
        delta_margem = (
            (lider_margem.margem_liquida_total - lider_vendas.margem_liquida_total)
            / abs(lider_vendas.margem_liquida_total) * 100
            if lider_vendas.margem_liquida_total else np.inf
        )
        alertas.append(
            f"'{lider_vendas.nome}' gera {delta_vendas:.1f}% mais GMV que '{lider_margem.nome}', "
            f"mas '{lider_margem.nome}' entrega {delta_margem:.1f}% mais margem líquida — "
            f"o cashback extra de '{lider_vendas.nome}' está consumindo a comissão adicional."
        )

    for g in grupos:
        if g.cashback_total >= g.comissao_total:
            alertas.append(
                f"'{g.nome}' tem cashback ({fmt_money(g.cashback_total)}) igual ou maior que a "
                f"comissão ({fmt_money(g.comissao_total)}) — margem líquida nula ou negativa "
                f"nesse grupo, mesmo com vendas positivas."
            )

    dias_por_grupo = {g.nome: g.dias for g in grupos}
    if min(dias_por_grupo.values()) < 30:
        alertas.append(
            f"Teste com poucos dias de dados (mínimo {min(dias_por_grupo.values())} dias) — "
            f"poder estatístico limitado, recomenda-se cautela mesmo diante de significância."
        )

    if significativo_vs_todos:
        vencedor = lider_margem.nome
        confianca = "alta"
        justificativa.append(
            f"'{lider_margem.nome}' tem a maior margem líquida total "
            f"({fmt_money(lider_margem.margem_liquida_total)}) e a diferença é estatisticamente "
            f"significativa (p < {ALPHA}, ajustado por Bonferroni) contra todas as outras variantes."
        )
    elif algum_significativo_a_favor:
        vencedor = lider_margem.nome
        confianca = "moderada"
        justificativa.append(
            f"'{lider_margem.nome}' lidera em margem líquida e é significativamente melhor que "
            f"pelo menos uma variante, mas a diferença contra a(s) outra(s) não atinge "
            f"significância estatística — recomendação com confiança moderada."
        )
    else:
        vencedor = None
        confianca = "inconclusiva"
        justificativa.append(
            f"'{lider_margem.nome}' tem a maior margem líquida nominal, mas nenhuma diferença "
            f"contra as demais variantes é estatisticamente significativa (p >= {ALPHA} após "
            f"correção de Bonferroni). Não há evidência estatística suficiente para escalar "
            f"com confiança — recomenda-se estender o teste ou aumentar o tráfego alocado."
        )

    return vencedor, confianca, justificativa, alertas
