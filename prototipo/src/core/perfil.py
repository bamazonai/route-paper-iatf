"""Perfil de riesgo a partir de tres preguntas (especificación, componente 1)."""

from dataclasses import dataclass, field

from .datos import ACCIONES, BONOS, BTC, ORO

EFECTIVO = "EFECTIVO"
RIESGO = (ACCIONES, BTC)       # activos de riesgo: la señal los sube o los baja
DEFENSIVOS = (BONOS, ORO)      # activos defensivos: van a su peso objetivo

PREGUNTAS = {
    "horizonte": "¿Por cuánto tiempo pensás dejar invertido el dinero? (1: menos de 1 año, 2: de 1 a 3 años, 3: más de 3 años)",
    "caida": "Si tu inversión cae un 10% en un mes, ¿qué hacés? (1: vendo todo, 2: espero, 3: compro más)",
    "experiencia": "¿Qué experiencia tenés invirtiendo? (1: ninguna, 2: algo, 3: bastante)",
}

# (puntaje mínimo, puntaje máximo, nombre, cartera objetivo). Los pesos son ilustrativos.
TRAMOS = [
    (3, 4, "conservador", {ACCIONES: 0.20, BONOS: 0.50, ORO: 0.15, BTC: 0.00, EFECTIVO: 0.15}),
    (5, 7, "moderado", {ACCIONES: 0.40, BONOS: 0.30, ORO: 0.10, BTC: 0.05, EFECTIVO: 0.15}),
    (8, 9, "agresivo", {ACCIONES: 0.60, BONOS: 0.10, ORO: 0.10, BTC: 0.15, EFECTIVO: 0.05}),
]


@dataclass(frozen=True)
class Perfil:
    nombre: str
    puntaje: int
    pesos: dict[str, float] = field(hash=False)

    @property
    def peso_riesgo(self) -> float:
        return sum(self.pesos[a] for a in RIESGO)


def calcular_perfil(horizonte: int, caida: int, experiencia: int) -> Perfil:
    respuestas = {"horizonte": horizonte, "caida": caida, "experiencia": experiencia}
    for clave, valor in respuestas.items():
        if isinstance(valor, bool) or valor not in (1, 2, 3):
            raise ValueError(f"La respuesta '{clave}' tiene que ser 1, 2 o 3 (llegó {valor!r}).")

    puntaje = horizonte + caida + experiencia
    for minimo, maximo, nombre, pesos in TRAMOS:
        if minimo <= puntaje <= maximo:
            return Perfil(nombre, puntaje, dict(pesos))
    raise AssertionError("Los tramos cubren de 3 a 9; no debería llegar acá.")
