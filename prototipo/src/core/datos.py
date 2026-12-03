"""Datos sintéticos de precios y eventos de ciberseguridad (especificación, componente 2).

Uso:
    python -m src.core.datos            # genera data/precios.csv y data/eventos_cyber.csv
"""

import csv
import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

SEMILLA = 42
DIAS = 500
INICIO = date(2024, 1, 2)
CARPETA = Path(__file__).resolve().parents[2] / "data"

COLUMNAS_PRECIOS = ["fecha", "precio"]
COLUMNAS_EVENTOS = ["fecha", "severidad", "descripcion"]
SEVERIDADES = ("baja", "media", "alta")

DESCRIPCIONES = {
    "alta": [
        "Ransomware en un banco grande del índice",
        "Filtración masiva de datos en un proveedor de pagos",
        "Caída de un exchange por un ataque a su infraestructura",
        "Vulnerabilidad crítica explotada en un software financiero",
    ],
    "media": [
        "Campaña de phishing contra clientes bancarios",
        "Ataque de denegación de servicio a una fintech",
        "Exposición de credenciales en un repositorio público",
    ],
    "baja": [
        "Aviso de parche de seguridad en un sistema de pagos",
        "Intento de fraude detectado y bloqueado",
        "Reporte de malware genérico sin impacto financiero",
    ],
}


@dataclass(frozen=True)
class Precio:
    fecha: date
    precio: float


@dataclass(frozen=True)
class Evento:
    fecha: date
    severidad: str
    descripcion: str


def _dias_habiles(inicio: date, cantidad: int) -> list[date]:
    dias, actual = [], inicio
    while len(dias) < cantidad:
        if actual.weekday() < 5:
            dias.append(actual)
        actual += timedelta(days=1)
    return dias


def generar(semilla: int = SEMILLA, dias: int = DIAS) -> tuple[list[Precio], list[Evento]]:
    """Genera precios y eventos. Con la misma semilla, el resultado es siempre igual."""
    rng = random.Random(semilla)
    fechas = _dias_habiles(INICIO, dias)

    # Cuatro caídas bruscas, separadas y lejos del inicio.
    caidas: set[int] = set()
    while len(caidas) < 4:
        i = rng.randrange(40, dias - 5)
        if all(abs(i - j) > 40 for j in caidas):
            caidas.add(i)

    precios, nivel = [], 100.0
    for i, fecha in enumerate(fechas):
        if i > 0:
            retorno = rng.uniform(-0.08, -0.05) if i in caidas else rng.gauss(0.0004, 0.01)
            nivel *= 1 + retorno
        precios.append(Precio(fecha, round(nivel, 2)))

    eventos: dict[date, Evento] = {}
    # Cada caída viene con un evento alto. En la mitad, el evento llega 2 o 3 días hábiles
    # antes (aviso temprano); en el resto, el mismo día o el anterior.
    for n, i in enumerate(sorted(caidas)):
        adelanto = rng.choice((2, 3)) if n % 2 == 0 else rng.choice((0, 1))
        fecha = fechas[i - adelanto]
        eventos[fecha] = Evento(fecha, "alta", rng.choice(DESCRIPCIONES["alta"]))
    # Ruido: eventos bajos y medios sin relación con el precio.
    while len(eventos) < 4 + 16:
        fecha = rng.choice(fechas[1:])
        if fecha not in eventos:
            severidad = rng.choice(("baja", "baja", "media"))
            eventos[fecha] = Evento(fecha, severidad, rng.choice(DESCRIPCIONES[severidad]))

    return precios, sorted(eventos.values(), key=lambda e: e.fecha)


def guardar(precios: list[Precio], eventos: list[Evento], carpeta: Path = CARPETA) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    with open(carpeta / "precios.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNAS_PRECIOS)
        w.writerows((p.fecha.isoformat(), f"{p.precio:.2f}") for p in precios)
    with open(carpeta / "eventos_cyber.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNAS_EVENTOS)
        w.writerows((e.fecha.isoformat(), e.severidad, e.descripcion) for e in eventos)


def cargar(carpeta: Path = CARPETA) -> tuple[list[Precio], list[Evento]]:
    with open(carpeta / "precios.csv", encoding="utf-8") as f:
        precios = [Precio(date.fromisoformat(r["fecha"]), float(r["precio"])) for r in csv.DictReader(f)]
    with open(carpeta / "eventos_cyber.csv", encoding="utf-8") as f:
        eventos = [Evento(date.fromisoformat(r["fecha"]), r["severidad"], r["descripcion"]) for r in csv.DictReader(f)]
    return precios, eventos


if __name__ == "__main__":
    p, e = generar()
    guardar(p, e)
    print(f"Generados {len(p)} precios y {len(e)} eventos en {CARPETA}")
