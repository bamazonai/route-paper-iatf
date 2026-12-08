"""Señal base: momentum de 20 días ajustado por eventos de ciberseguridad (especificación, componente 3).

Es un punto de partida, no una estrategia validada. Los umbrales son arbitrarios y la función
se reemplaza por el modelo del TIF cuando esté listo, sin tocar el resto del prototipo.
"""

from dataclasses import dataclass
from datetime import date

from .datos import Evento, Precio
from .formato import pct as _pct

VENTANA = 20        # días hábiles para medir el retorno
UMBRAL = 0.02       # ±2%
DIAS_EVENTO = 5     # días hábiles hacia atrás en los que un evento alto pesa

NIVELES = ("SELL", "HOLD", "BUY")


@dataclass(frozen=True)
class Senal:
    fecha: date
    tipo: str               # BUY, SELL o HOLD
    tipo_sin_ajuste: str    # la señal antes de mirar los eventos
    retorno: float
    evento: Evento | None   # el evento alto que bajó la señal, si hubo
    explicacion: str


def calcular_senal(
    precios: list[Precio],
    eventos: list[Evento],
    fecha: date | None = None,
    ventana: int = VENTANA,
    umbral: float = UMBRAL,
    dias_evento: int = DIAS_EVENTO,
) -> Senal:
    """Calcula la señal para `fecha` (por defecto, el último día con precio).

    Solo usa información disponible hasta esa fecha.
    """
    hasta = [p for p in precios if fecha is None or p.fecha <= fecha]
    if len(hasta) <= ventana:
        raise ValueError(f"Hacen falta más de {ventana} precios hasta la fecha pedida.")

    hoy, antes = hasta[-1], hasta[-1 - ventana]
    # Redondeo para que un retorno de exactamente ±2% no cruce el umbral por error de punto flotante.
    retorno = round(hoy.precio / antes.precio - 1, 6)

    if retorno > umbral:
        base = "BUY"
    elif retorno < -umbral:
        base = "SELL"
    else:
        base = "HOLD"

    recientes = {p.fecha for p in hasta[-dias_evento:]}
    altos = [e for e in eventos if e.severidad == "alta" and e.fecha in recientes]
    evento = altos[-1] if altos else None

    tipo = base
    if evento is not None:
        tipo = NIVELES[max(NIVELES.index(base) - 1, 0)]

    explicacion = (
        f"El índice {'subió' if retorno >= 0 else 'bajó'} {_pct(abs(retorno), 2)} en los últimos {ventana} días hábiles, "
        f"{'por encima' if retorno > umbral else 'por debajo' if retorno < -umbral else 'dentro'} "
        f"del umbral de ±{_pct(umbral, 0)}, así que la señal base es {base}."
    )
    if evento is not None:
        cambio = f"la señal baja de {base} a {tipo}" if tipo != base else f"la señal se mantiene en {tipo}"
        explicacion += f" Hubo un evento de ciberseguridad grave el {evento.fecha:%d/%m/%Y} ({evento.descripcion}), por eso {cambio}."

    return Senal(hoy.fecha, tipo, base, retorno, evento, explicacion)


def senales_diarias(precios: list[Precio], eventos: list[Evento], ventana: int = VENTANA) -> dict[date, Senal]:
    """La señal de cada día con historia suficiente. Cada una usa solo datos hasta su fecha."""
    return {p.fecha: calcular_senal(precios, eventos, p.fecha, ventana=ventana) for p in precios[ventana + 1:]}
