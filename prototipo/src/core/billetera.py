"""Billetera simulada con asientos de doble entrada (especificación, componente 6).

Cada movimiento genera dos líneas con el mismo monto: una al debe y otra al haber.
El saldo de una cuenta de activo es debe − haber. Un movimiento con un identificador
ya registrado no se vuelve a registrar.
"""

from dataclasses import dataclass, field

from .rebalanceo import EFECTIVO, INDICE

APORTES = "APORTES_CLIENTE"  # contrapartida del depósito inicial
ACTIVOS = (EFECTIVO, INDICE)


@dataclass(frozen=True)
class Linea:
    id_movimiento: str
    cuenta: str
    debe: float
    haber: float
    concepto: str


@dataclass
class Billetera:
    lineas: list[Linea] = field(default_factory=list)
    ids: set[str] = field(default_factory=set)

    @classmethod
    def con_deposito(cls, monto: float = 10_000.0) -> "Billetera":
        b = cls()
        b._registrar("deposito-inicial", debe=EFECTIVO, haber=APORTES, monto=monto, concepto="Depósito inicial")
        return b

    def _registrar(self, id_movimiento: str, debe: str, haber: str, monto: float, concepto: str) -> bool:
        if id_movimiento in self.ids:
            return False
        if monto <= 0:
            raise ValueError("El monto tiene que ser mayor a cero.")
        monto = round(monto, 2)
        self.lineas.append(Linea(id_movimiento, debe, monto, 0.0, concepto))
        self.lineas.append(Linea(id_movimiento, haber, 0.0, monto, concepto))
        self.ids.add(id_movimiento)
        return True

    def mover(self, id_movimiento: str, origen: str, destino: str, monto: float, concepto: str) -> bool:
        """Pasa `monto` de `origen` a `destino`. Devuelve False si el movimiento ya estaba registrado."""
        if id_movimiento in self.ids:
            return False
        if origen not in ACTIVOS or destino not in ACTIVOS or origen == destino:
            raise ValueError(f"Movimiento inválido: {origen} → {destino}.")
        if monto > self.saldo(origen) + 1e-9:
            raise ValueError(f"Saldo insuficiente en {origen}.")
        return self._registrar(id_movimiento, debe=destino, haber=origen, monto=monto, concepto=concepto)

    def saldo(self, cuenta: str) -> float:
        return round(sum(l.debe - l.haber for l in self.lineas if l.cuenta == cuenta), 2)

    def saldos(self) -> dict[str, float]:
        return {c: self.saldo(c) for c in ACTIVOS}

    def cuadra(self) -> bool:
        """La suma del debe es igual a la del haber."""
        return round(sum(l.debe for l in self.lineas), 2) == round(sum(l.haber for l in self.lineas), 2)
