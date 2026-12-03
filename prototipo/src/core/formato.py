"""Formato de números en español: 5.000,00 y 2,5%."""


def monto(x: float) -> str:
    return f"{x:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def pct(x: float, decimales: int = 1) -> str:
    return f"{x:.{decimales}%}".replace(".", ",")
