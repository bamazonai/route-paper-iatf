"""Motor de reglas determinista (especificación, componente 6).

No depende de la señal ni de ningún modelo: solo mira las órdenes, el mandato y la cartera.
Revisa en orden y se detiene en la primera regla que decide.
"""

from dataclasses import dataclass, field

from .datos import ACTIVOS
from .formato import monto as _m
from .perfil import EFECTIVO
from .rebalanceo import COMPRA, VENTA, Propuesta

APROBAR = "APROBAR"
PEDIR_CONFIRMACION = "PEDIR_CONFIRMACION"
RECHAZAR = "RECHAZAR"

NOMBRES = {"ACCIONES": "acciones", "BONOS": "bonos", "ORO": "oro", "BTC": "bitcoin", EFECTIVO: "efectivo"}


@dataclass(frozen=True)
class Mandato:
    activos_permitidos: tuple[str, ...] = (EFECTIVO, *ACTIVOS)
    monto_maximo: float = 5_000.0
    umbral_confirmacion: float = 1_000.0
    corte_activo: bool = False


@dataclass(frozen=True)
class Resultado:
    decision: str
    motivo: str
    regla: int = field(default=0)  # número de la regla que decidió (1 a 6)


def evaluar(propuesta: Propuesta, mandato: Mandato, posiciones: dict[str, float], efectivo: float) -> Resultado:
    if mandato.corte_activo:
        return Resultado(RECHAZAR, "El botón de corte está activo: no se ejecuta ninguna orden.", 1)

    fuera = sorted({o.activo for o in propuesta.ordenes if o.activo not in mandato.activos_permitidos})
    if fuera:
        return Resultado(RECHAZAR, f"El mandato no permite operar {', '.join(NOMBRES.get(a, a) for a in fuera)}.", 2)

    if not propuesta.ordenes or any(o.cantidad <= 0 or o.monto <= 0 for o in propuesta.ordenes):
        return Resultado(RECHAZAR, "La propuesta no tiene órdenes válidas.", 3)
    for o in propuesta.ordenes:
        if o.lado == VENTA and o.cantidad > posiciones.get(o.activo, 0.0) + 1e-9:
            return Resultado(RECHAZAR, f"No hay suficiente {NOMBRES.get(o.activo, o.activo)} para vender "
                                       f"{o.cantidad:g} unidades.", 3)
    caja = efectivo + sum((o.monto if o.lado == VENTA else -o.monto) - o.comision for o in propuesta.ordenes)
    if caja < -0.01:
        return Resultado(RECHAZAR, f"Efectivo insuficiente: faltan {_m(-caja)} para cubrir las compras y las comisiones.", 3)

    grande = max(propuesta.ordenes, key=lambda o: o.monto)
    if grande.monto > mandato.monto_maximo:
        lado = "compra" if grande.lado == COMPRA else "venta"
        return Resultado(RECHAZAR, f"La {lado} de {NOMBRES.get(grande.activo, grande.activo)} por {_m(grande.monto)} supera "
                                   f"el máximo por orden del mandato ({_m(mandato.monto_maximo)}).", 4)

    if propuesta.monto_total > mandato.umbral_confirmacion:
        return Resultado(PEDIR_CONFIRMACION, f"Se operan {_m(propuesta.monto_total)} en total, más que "
                                             f"{_m(mandato.umbral_confirmacion)}: hace falta tu confirmación.", 5)

    return Resultado(APROBAR, "Todas las órdenes cumplen el mandato.", 6)
