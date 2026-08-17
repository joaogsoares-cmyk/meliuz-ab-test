"""Helpers de formatação no padrão BR (R$ 1.234,56)."""


def fmt_money(v: float) -> str:
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_pct(v: float) -> str:
    return f"{v:.1f}%"
