"""Motor de reglas determinista (especificación, componente 5).

No depende de la señal ni de ningún modelo: solo mira la propuesta, el mandato y los saldos.
Revisa en orden y se detiene en la primera regla que falla.
"""

from dataclasses import dataclass, field

from .formato import monto as _m
from .rebalanceo import EFECTIVO, INDICE, Propuesta

APROBAR = "APROBAR"
PEDIR_CONFIRMACION = "PEDIR_CONFIRMACION"
RECHAZAR = "RECHAZAR"


@dataclass(frozen=True)
class Mandato:
    activos_permitidos: tuple[str, ...] = (EFECTIVO, INDICE)
    monto_maximo: float = 5_000.0
    umbral_confirmacion: float = 1_000.0
    corte_activo: bool = False


@dataclass(frozen=True)
class Resultado:
    decision: str
    motivo: str
    regla: int = field(default=0)  # número de la regla que decidió (1 a 6)


def evaluar(propuesta: Propuesta, mandato: Mandato, saldos: dict[str, float]) -> Resultado:
    if mandato.corte_activo:
        return Resultado(RECHAZAR, "El botón de corte está activo: no se ejecuta ningún movimiento.", 1)

    fuera = [a for a in (propuesta.origen, propuesta.destino) if a not in mandato.activos_permitidos]
    if fuera:
        return Resultado(RECHAZAR, f"El activo {', '.join(fuera)} no está permitido en el mandato.", 2)

    if propuesta.monto <= 0:
        return Resultado(RECHAZAR, "El monto tiene que ser mayor a cero.", 3)
    disponible = saldos.get(propuesta.origen, 0.0)
    if propuesta.monto > disponible:
        return Resultado(
            RECHAZAR,
            f"Saldo insuficiente en {propuesta.origen}: se piden {_m(propuesta.monto)} y hay {_m(disponible)}.",
            3,
        )

    if propuesta.monto > mandato.monto_maximo:
        return Resultado(
            RECHAZAR,
            f"El monto {_m(propuesta.monto)} supera el máximo por movimiento del mandato ({_m(mandato.monto_maximo)}).",
            4,
        )

    if propuesta.monto > mandato.umbral_confirmacion:
        return Resultado(
            PEDIR_CONFIRMACION,
            f"El monto {_m(propuesta.monto)} supera {_m(mandato.umbral_confirmacion)}: hace falta tu confirmación.",
            5,
        )

    return Resultado(APROBAR, "La propuesta cumple todas las reglas del mandato.", 6)
