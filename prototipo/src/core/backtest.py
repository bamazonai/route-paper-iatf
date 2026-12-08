"""Backtest con costos (especificación, componente 8).

Repite la estrategia día por día y la compara con comprar y mantener. Todas las propuestas se
ejecutan: no se simulan el mandato ni la aprobación de la persona. Con estos datos sintéticos el
resultado es ilustrativo: muestra el mecanismo y el peso de las comisiones, no que la estrategia funcione.
"""

import math
import statistics
from dataclasses import dataclass, field
from datetime import date

from .broker import BrokerSimulado
from .comisiones import Tarifa
from .datos import Mercado
from .perfil import Perfil
from .rebalanceo import proponer
from .senal import Senal

CAPITAL = 10_000.0
DIAS_ANIO = 252

ESTRATEGIAS = {
    "senal": "Señal con eventos cyber",
    "precio": "Señal solo precio",
    "mantener": "Comprar y mantener",
}


@dataclass(frozen=True)
class Metricas:
    valor_final: float
    retorno_total: float
    retorno_anual: float
    volatilidad_anual: float
    sharpe: float
    maxima_caida: float
    comisiones: float
    ordenes: int


@dataclass(frozen=True)
class Resultado:
    estrategia: str
    nombre: str
    fechas: tuple[date, ...]
    valores: tuple[float, ...]
    metricas: Metricas = field(hash=False)


def correr(mercado: Mercado, senales: dict[date, Senal], perfil: Perfil, tarifa: Tarifa,
           estrategia: str, capital: float = CAPITAL) -> Resultado:
    if estrategia not in ESTRATEGIAS:
        raise ValueError(f"Estrategia desconocida: {estrategia}.")
    fechas = [f for f in mercado.fechas if f in senales]
    broker = BrokerSimulado.con_deposito(capital)
    valores, n = [], 0

    for i, f in enumerate(fechas):
        precios = mercado.precios_del_dia(f)
        if i == 0:
            tipo = "BUY"  # todas arrancan invertidas según el perfil
        elif estrategia == "mantener":
            tipo = "HOLD"
        else:
            s = senales[f]
            tipo = s.tipo if estrategia == "senal" else s.tipo_sin_ajuste
        p = proponer(f, tipo, perfil, broker.posiciones(), broker.efectivo(), precios, tarifa)
        if p is not None:
            for k, o in enumerate(p.ordenes):
                broker.ejecutar(f"{f.isoformat()}-{k}", o, f)
                n += 1
        valores.append(broker.cartera(precios)["total"])

    return Resultado(estrategia, ESTRATEGIAS[estrategia], tuple(fechas), tuple(valores),
                     metricas(valores, broker.comisiones_pagadas(), n, capital))


def metricas(valores: list[float], comisiones: float, ordenes: int, capital: float = CAPITAL) -> Metricas:
    retornos = [b / a - 1 for a, b in zip(valores, valores[1:])]
    total = valores[-1] / capital - 1
    anios = len(retornos) / DIAS_ANIO
    anual = (1 + total) ** (1 / anios) - 1 if anios > 0 and total > -1 else 0.0
    vol = statistics.stdev(retornos) * math.sqrt(DIAS_ANIO) if len(retornos) > 1 else 0.0
    media = statistics.fmean(retornos) if retornos else 0.0
    sharpe = media / statistics.stdev(retornos) * math.sqrt(DIAS_ANIO) if len(retornos) > 1 and statistics.stdev(retornos) > 0 else 0.0
    pico, caida = valores[0], 0.0
    for v in valores:
        pico = max(pico, v)
        caida = min(caida, v / pico - 1)
    return Metricas(round(valores[-1], 2), round(total, 4), round(anual, 4), round(vol, 4), round(sharpe, 2),
                    round(caida, 4), round(comisiones, 2), ordenes)


def comparar(mercado: Mercado, senales: dict[date, Senal], perfil: Perfil, tarifa: Tarifa) -> dict[str, Resultado]:
    return {e: correr(mercado, senales, perfil, tarifa, e) for e in ESTRATEGIAS}
