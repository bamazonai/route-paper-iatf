"""Tarifarios de comisión (especificación, componente 5).

Referencias verificadas en diciembre de 2026:
- Porcentual: spot de Binance para un usuario regular, 0,10% por operación.
- Fija por unidad: IBKR Pro con tarifa fija para acciones de EE. UU., 0,005 por acción,
  mínimo 1,00 y máximo 1% del monto por orden.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Tarifa:
    clave: str
    nombre: str
    detalle: str
    referencia: str

    def comision(self, cantidad: float, precio: float) -> float:
        monto = abs(cantidad) * precio
        if monto <= 0:
            return 0.0
        if self.clave == "porcentual":
            return round(monto * 0.001, 2)
        if self.clave == "fija":
            return round(min(max(abs(cantidad) * 0.005, 1.00), monto * 0.01), 2)
        return 0.0


PORCENTUAL = Tarifa("porcentual", "Porcentual", "0,10% del monto de cada orden", "Spot de Binance, usuario regular")
FIJA = Tarifa("fija", "Fija por unidad", "0,005 por unidad; mínimo 1,00 y máximo 1% del monto",
              "IBKR Pro, tarifa fija para acciones de EE. UU.")
NINGUNA = Tarifa("ninguna", "Sin comisiones", "0", "Solo para comparar")

TARIFAS = {t.clave: t for t in (PORCENTUAL, FIJA, NINGUNA)}
