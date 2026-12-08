"""Rebalanceo: señal + perfil + cartera actual → órdenes (especificación, componente 4).

BUY sube los activos de riesgo hasta su peso objetivo y lleva los defensivos al suyo.
SELL baja los activos de riesgo a la mitad de su objetivo y deja el resto en efectivo; nunca compra.
HOLD no propone nada.
"""

from dataclasses import dataclass, field
from datetime import date

from .comisiones import Tarifa
from .datos import ACTIVOS
from .perfil import DEFENSIVOS, EFECTIVO, RIESGO, Perfil

COMPRA, VENTA = "COMPRA", "VENTA"
BANDA = 0.02  # no se opera por diferencias menores al 2% del valor total


@dataclass(frozen=True)
class Orden:
    activo: str
    lado: str          # COMPRA o VENTA
    cantidad: float
    precio: float
    monto: float
    comision: float


@dataclass(frozen=True)
class Propuesta:
    fecha: date
    senal: str
    ordenes: tuple[Orden, ...]
    pesos_actuales: dict[str, float] = field(hash=False)
    pesos_propuestos: dict[str, float] = field(hash=False)

    @property
    def monto_total(self) -> float:
        return round(sum(o.monto for o in self.ordenes), 2)

    @property
    def comisiones(self) -> float:
        return round(sum(o.comision for o in self.ordenes), 2)


def valorizar(posiciones: dict[str, float], efectivo: float, precios: dict[str, float]) -> dict[str, float]:
    """Valor de cada activo y del efectivo al precio del día."""
    valores = {a: posiciones.get(a, 0.0) * precios[a] for a in ACTIVOS}
    valores[EFECTIVO] = efectivo
    return valores


def pesos(valores: dict[str, float]) -> dict[str, float]:
    total = sum(valores.values())
    return {k: (v / total if total > 0 else 0.0) for k, v in valores.items()}


def pesos_destino(senal: str, perfil: Perfil, actuales: dict[str, float]) -> dict[str, float] | None:
    if senal not in ("BUY", "SELL"):
        return None
    destino: dict[str, float] = {}
    for a in RIESGO:
        objetivo = perfil.pesos[a]
        destino[a] = max(actuales.get(a, 0.0), objetivo) if senal == "BUY" else min(actuales.get(a, 0.0), objetivo / 2)
    for a in DEFENSIVOS:
        destino[a] = perfil.pesos[a] if senal == "BUY" else actuales.get(a, 0.0)
    resto = 1.0 - sum(destino.values())
    if resto < 0:  # los activos de riesgo quedaron por encima del objetivo: se achican los defensivos
        defensivos = sum(destino[a] for a in DEFENSIVOS)
        factor = max(defensivos + resto, 0.0) / defensivos if defensivos > 0 else 0.0
        for a in DEFENSIVOS:
            destino[a] *= factor
        resto = 1.0 - sum(destino.values())
    destino[EFECTIVO] = max(resto, 0.0)
    return destino


def proponer(fecha: date, senal: str, perfil: Perfil, posiciones: dict[str, float], efectivo: float,
             precios: dict[str, float], tarifa: Tarifa, banda: float = BANDA) -> Propuesta | None:
    """Arma las órdenes del día. Devuelve None si no hay nada que mover."""
    valores = valorizar(posiciones, efectivo, precios)
    total = sum(valores.values())
    if total <= 0:
        return None
    actuales = pesos(valores)
    destino = pesos_destino(senal, perfil, actuales)
    if destino is None:
        return None

    ventas, compras = [], []
    for a in ACTIVOS:
        diferencia = destino[a] * total - valores[a]
        tenencia = posiciones.get(a, 0.0)
        if diferencia < 0 and tenencia > 0:
            cierra = destino[a] == 0
            if not cierra and -diferencia < banda * total:
                continue
            cantidad = tenencia if cierra else min(tenencia, round(-diferencia / precios[a], 6))
            ventas.append((a, cantidad))
        elif diferencia > 0 and diferencia >= banda * total:
            compras.append((a, diferencia))

    ordenes = [_orden(a, VENTA, c, precios[a], tarifa) for a, c in ventas]
    disponible = efectivo + sum(o.monto - o.comision for o in ordenes)
    pedido = [(a, round(m / precios[a], 6)) for a, m in compras]
    # Si no alcanza, las compras se achican en la misma proporción. Se repite porque las comisiones
    # mínimas no se achican con el monto.
    for _ in range(10):
        candidatas = [_orden(a, COMPRA, c, precios[a], tarifa) for a, c in pedido if c > 0]
        montos = sum(o.monto for o in candidatas)
        costo = montos + sum(o.comision for o in candidatas)
        if costo <= disponible or montos <= 0:
            break
        factor = max(disponible - sum(o.comision for o in candidatas), 0.0) / montos * 0.999
        pedido = [(a, round(c * factor, 6)) for a, c in pedido]
    else:
        candidatas = []
    ordenes += [o for o in candidatas if o.monto >= 0.01]

    if not ordenes:
        return None
    nuevos = valorizar(posiciones, efectivo, precios)
    for o in ordenes:
        signo = 1 if o.lado == COMPRA else -1
        nuevos[o.activo] += signo * o.monto
        nuevos[EFECTIVO] += -signo * o.monto - o.comision
    redondear = lambda d: {k: round(v, 4) for k, v in d.items()}
    return Propuesta(fecha, senal, tuple(ordenes), redondear(actuales), redondear(pesos(nuevos)))


def _orden(activo: str, lado: str, cantidad: float, precio: float, tarifa: Tarifa) -> Orden:
    monto = round(cantidad * precio, 2)
    return Orden(activo, lado, cantidad, precio, monto, tarifa.comision(cantidad, precio))
