"""Bróker simulado con posiciones y asientos de doble entrada (especificación, componente 7).

`Broker` es la interfaz que tendría cualquier conector: ver efectivo y posiciones, y ejecutar una orden.
Un conector a la cuenta paper de IBKR o al testnet de Binance sería otra clase con la misma interfaz.
"""

from dataclasses import dataclass, field
from datetime import date
from typing import Protocol

from .datos import ACTIVOS
from .perfil import EFECTIVO
from .rebalanceo import COMPRA, VENTA, Orden

APORTES = "APORTES_CLIENTE"
COMISIONES = "COMISIONES"
RESULTADO = "RESULTADO_REALIZADO"
EJECUTADA, RECHAZADA = "EJECUTADA", "RECHAZADA"


class Broker(Protocol):
    nombre: str

    def efectivo(self) -> float: ...
    def posiciones(self) -> dict[str, float]: ...
    def ejecutar(self, id_orden: str, orden: Orden, fecha: date) -> bool: ...


@dataclass(frozen=True)
class Linea:
    id_movimiento: str
    fecha: date | None
    cuenta: str
    debe: float
    haber: float
    concepto: str


@dataclass(frozen=True)
class RegistroOrden:
    id: str
    fecha: date
    activo: str
    lado: str
    cantidad: float
    precio: float
    monto: float
    comision: float
    estado: str
    motivo: str = ""


@dataclass
class Posicion:
    cantidad: float = 0.0
    costo: float = 0.0  # costo total de la posición abierta (sin comisiones)

    @property
    def costo_promedio(self) -> float:
        return self.costo / self.cantidad if self.cantidad > 0 else 0.0


@dataclass
class BrokerSimulado:
    nombre: str = "Bróker simulado"
    lineas: list[Linea] = field(default_factory=list)
    ordenes: list[RegistroOrden] = field(default_factory=list)
    tenencias: dict[str, Posicion] = field(default_factory=lambda: {a: Posicion() for a in ACTIVOS})
    ids: set[str] = field(default_factory=set)
    ultima_fecha: date | None = None

    @classmethod
    def con_deposito(cls, monto: float = 10_000.0) -> "BrokerSimulado":
        b = cls()
        b._asiento("deposito-inicial", None, [(EFECTIVO, monto, 0.0), (APORTES, 0.0, monto)], "Depósito inicial")
        return b

    # ---------- interfaz Broker ----------
    def efectivo(self) -> float:
        return self.saldo(EFECTIVO)

    def posiciones(self) -> dict[str, float]:
        return {a: round(p.cantidad, 6) for a, p in self.tenencias.items()}

    def ejecutar(self, id_orden: str, orden: Orden, fecha: date) -> bool:
        """Ejecuta una orden al precio indicado. Devuelve False si esa orden ya se había ejecutado."""
        if id_orden in self.ids:
            return False
        if self.ultima_fecha is not None and fecha < self.ultima_fecha:
            raise ValueError(f"No se puede operar el {fecha:%d/%m/%Y}: la última operación fue el {self.ultima_fecha:%d/%m/%Y}.")
        if orden.activo not in self.tenencias or orden.cantidad <= 0:
            raise ValueError("Orden inválida.")
        pos = self.tenencias[orden.activo]
        cuenta = f"ACTIVO:{orden.activo}"
        concepto = f"{'Compra' if orden.lado == COMPRA else 'Venta'} de {orden.cantidad:g} {orden.activo}"

        if orden.lado == COMPRA:
            if orden.monto + orden.comision > self.efectivo() + 0.005:
                raise ValueError("Efectivo insuficiente para la compra.")
            lineas = [(cuenta, orden.monto, 0.0), (EFECTIVO, 0.0, orden.monto)]
            pos.cantidad += orden.cantidad
            pos.costo += orden.monto
        elif orden.lado == VENTA:
            if orden.cantidad > pos.cantidad + 1e-9:
                raise ValueError("No hay suficiente cantidad para vender.")
            base = round(pos.costo_promedio * orden.cantidad, 2)
            resultado = round(orden.monto - base, 2)
            lineas = [(EFECTIVO, orden.monto, 0.0), (cuenta, 0.0, base)]
            if resultado > 0:
                lineas.append((RESULTADO, 0.0, resultado))
            elif resultado < 0:
                lineas.append((RESULTADO, -resultado, 0.0))
            pos.cantidad = round(pos.cantidad - orden.cantidad, 9)
            pos.costo = 0.0 if pos.cantidad <= 1e-9 else round(pos.costo - base, 2)
            if pos.cantidad <= 1e-9:
                pos.cantidad = 0.0
        else:
            raise ValueError(f"Lado inválido: {orden.lado}.")
        if orden.comision > 0:
            lineas += [(COMISIONES, orden.comision, 0.0), (EFECTIVO, 0.0, orden.comision)]

        self._asiento(id_orden, fecha, lineas, concepto)
        self.ordenes.append(RegistroOrden(id_orden, fecha, orden.activo, orden.lado, orden.cantidad, orden.precio,
                                          orden.monto, orden.comision, EJECUTADA))
        self.ultima_fecha = fecha
        return True

    # ---------- registro ----------
    def rechazar(self, id_orden: str, orden: Orden, fecha: date, motivo: str) -> None:
        self.ordenes.append(RegistroOrden(id_orden, fecha, orden.activo, orden.lado, orden.cantidad, orden.precio,
                                          orden.monto, orden.comision, RECHAZADA, motivo))

    def _asiento(self, id_mov: str, fecha: date | None, lineas: list[tuple[str, float, float]], concepto: str) -> None:
        for cuenta, debe, haber in lineas:
            self.lineas.append(Linea(id_mov, fecha, cuenta, round(debe, 2), round(haber, 2), concepto))
        self.ids.add(id_mov)

    def saldo(self, cuenta: str) -> float:
        return round(sum(l.debe - l.haber for l in self.lineas if l.cuenta == cuenta), 2)

    def cuadra(self) -> bool:
        return round(sum(l.debe for l in self.lineas), 2) == round(sum(l.haber for l in self.lineas), 2)

    def comisiones_pagadas(self) -> float:
        return self.saldo(COMISIONES)

    def resultado_realizado(self) -> float:
        return -self.saldo(RESULTADO)

    def cartera(self, precios: dict[str, float]) -> dict:
        """Posiciones valuadas a `precios`, al estilo del Portfolio de IBKR."""
        filas = []
        for a in ACTIVOS:
            p = self.tenencias[a]
            if p.cantidad <= 0:
                continue
            valor = round(p.cantidad * precios[a], 2)
            filas.append({"activo": a, "cantidad": round(p.cantidad, 6), "costo_promedio": round(p.costo_promedio, 2),
                          "precio": precios[a], "valor": valor, "costo": round(p.costo, 2),
                          "resultado": round(valor - p.costo, 2)})
        invertido = round(sum(f["valor"] for f in filas), 2)
        total = round(invertido + self.efectivo(), 2)
        for f in filas:
            f["peso"] = round(f["valor"] / total, 4) if total else 0.0
        return {"posiciones": filas, "efectivo": self.efectivo(), "invertido": invertido, "total": total,
                "aportes": -self.saldo(APORTES), "resultado_no_realizado": round(sum(f["resultado"] for f in filas), 2),
                "resultado_realizado": self.resultado_realizado(), "comisiones": self.comisiones_pagadas()}
