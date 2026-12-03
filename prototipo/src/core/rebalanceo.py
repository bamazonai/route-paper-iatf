"""Propuesta de rebalanceo entre EFECTIVO e INDICE (especificación, componente 4).

Simplificación del MVP: los saldos se expresan en dinero y no se revalúan con el precio.
"""

from dataclasses import dataclass

from .perfil import Perfil
from .senal import Senal

EFECTIVO, INDICE = "EFECTIVO", "INDICE"


@dataclass(frozen=True)
class Propuesta:
    origen: str
    destino: str
    monto: float
    senal: str
    peso_actual: float
    peso_propuesto: float


def peso_destino(senal: str, perfil: Perfil, peso_actual: float) -> float:
    """BUY solo sube el peso y SELL solo lo baja; nunca al revés."""
    if senal == "BUY":
        return max(peso_actual, perfil.peso_objetivo)
    if senal == "SELL":
        return min(peso_actual, perfil.peso_objetivo / 2)
    return peso_actual  # HOLD


def proponer(senal: Senal, perfil: Perfil, saldos: dict[str, float]) -> Propuesta | None:
    """Devuelve la propuesta, o None si no hay nada que mover."""
    total = saldos.get(EFECTIVO, 0.0) + saldos.get(INDICE, 0.0)
    if total <= 0:
        return None

    peso_actual = saldos.get(INDICE, 0.0) / total
    peso_nuevo = peso_destino(senal.tipo, perfil, peso_actual)
    diferencia = round(peso_nuevo * total - saldos.get(INDICE, 0.0), 2)

    if abs(diferencia) < 0.01:
        return None
    if diferencia > 0:
        origen, destino = EFECTIVO, INDICE
    else:
        origen, destino = INDICE, EFECTIVO
    return Propuesta(origen, destino, abs(diferencia), senal.tipo, round(peso_actual, 4), round(peso_nuevo, 4))
