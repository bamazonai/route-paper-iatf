"""Perfil de riesgo a partir de tres preguntas (especificación, componente 1)."""

from dataclasses import dataclass

PREGUNTAS = {
    "horizonte": "¿Por cuánto tiempo pensás dejar invertido el dinero? (1: menos de 1 año, 2: de 1 a 3 años, 3: más de 3 años)",
    "caida": "Si tu inversión cae un 10% en un mes, ¿qué hacés? (1: vendo todo, 2: espero, 3: compro más)",
    "experiencia": "¿Qué experiencia tenés invirtiendo? (1: ninguna, 2: algo, 3: bastante)",
}

# (puntaje mínimo, puntaje máximo, nombre, peso objetivo en el índice)
TRAMOS = [
    (3, 4, "conservador", 0.30),
    (5, 7, "moderado", 0.50),
    (8, 9, "agresivo", 0.70),
]


@dataclass(frozen=True)
class Perfil:
    nombre: str
    puntaje: int
    peso_objetivo: float


def calcular_perfil(horizonte: int, caida: int, experiencia: int) -> Perfil:
    respuestas = {"horizonte": horizonte, "caida": caida, "experiencia": experiencia}
    for clave, valor in respuestas.items():
        if valor not in (1, 2, 3):
            raise ValueError(f"La respuesta '{clave}' tiene que ser 1, 2 o 3 (llegó {valor!r}).")

    puntaje = horizonte + caida + experiencia
    for minimo, maximo, nombre, peso in TRAMOS:
        if minimo <= puntaje <= maximo:
            return Perfil(nombre, puntaje, peso)
    raise AssertionError("Los tramos cubren de 3 a 9; no debería llegar acá.")
