"""Datos sintéticos de precios y eventos de ciberseguridad (especificación, componente 2).

Cuatro activos: un índice de acciones (la serie de la versión 1, sin cambios), bonos, oro y bitcoin.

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

ACCIONES, BONOS, ORO, BTC = "ACCIONES", "BONOS", "ORO", "BTC"
ACTIVOS = (ACCIONES, BONOS, ORO, BTC)

COLUMNAS_PRECIOS = ["fecha", *ACTIVOS]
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

# Cómo se mueve cada activo además del índice: (precio inicial, deriva diaria, volatilidad diaria,
# efecto el día de una caída de las acciones, efecto el día de un evento cyber alto).
PARAMETROS = {
    BONOS: (100.0, 0.0001, 0.003, +0.004, 0.0),
    ORO: (100.0, 0.0002, 0.009, +0.012, 0.0),
    BTC: (42_000.0, 0.0008, 0.030, -0.070, -0.050),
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


@dataclass(frozen=True)
class Mercado:
    """Precios de todos los activos, alineados por fecha, y los eventos de ciberseguridad."""

    fechas: tuple[date, ...]
    precios: dict[str, tuple[float, ...]]
    eventos: tuple[Evento, ...]

    def serie(self, activo: str = ACCIONES) -> list[Precio]:
        return [Precio(f, p) for f, p in zip(self.fechas, self.precios[activo])]

    def indice(self, fecha: date) -> int:
        return self._posiciones()[fecha]

    def precios_del_dia(self, fecha: date) -> dict[str, float]:
        i = self.indice(fecha)
        return {a: self.precios[a][i] for a in ACTIVOS}

    def _posiciones(self) -> dict[date, int]:
        cache = self.__dict__.get("_cache_pos")
        if cache is None:
            cache = {f: i for i, f in enumerate(self.fechas)}
            object.__setattr__(self, "_cache_pos", cache)
        return cache


def _dias_habiles(inicio: date, cantidad: int) -> list[date]:
    dias, actual = [], inicio
    while len(dias) < cantidad:
        if actual.weekday() < 5:
            dias.append(actual)
        actual += timedelta(days=1)
    return dias


def generar_mercado(semilla: int = SEMILLA, dias: int = DIAS) -> Mercado:
    """Genera todos los activos y los eventos. Con la misma semilla, el resultado es siempre igual."""
    rng = random.Random(semilla)
    fechas = _dias_habiles(INICIO, dias)

    # Cuatro caídas bruscas, separadas y lejos del inicio.
    caidas: set[int] = set()
    while len(caidas) < 4:
        i = rng.randrange(40, dias - 5)
        if all(abs(i - j) > 40 for j in caidas):
            caidas.add(i)

    acciones, nivel = [], 100.0
    for i in range(dias):
        if i > 0:
            retorno = rng.uniform(-0.08, -0.05) if i in caidas else rng.gauss(0.0004, 0.01)
            nivel *= 1 + retorno
        acciones.append(round(nivel, 2))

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

    # Los demás activos usan otro generador, para no alterar la serie de acciones ni los eventos.
    rng2 = random.Random(semilla + 1_000)
    altos = {e.fecha for e in eventos.values() if e.severidad == "alta"}
    precios = {ACCIONES: tuple(acciones)}
    for activo, (inicial, deriva, vol, en_caida, en_evento) in PARAMETROS.items():
        serie, nivel = [], inicial
        for i, fecha in enumerate(fechas):
            if i > 0:
                retorno = rng2.gauss(deriva, vol)
                if i in caidas:
                    retorno += en_caida
                if fecha in altos:
                    retorno += en_evento
                nivel *= 1 + retorno
            serie.append(round(nivel, 2))
        precios[activo] = tuple(serie)

    return Mercado(tuple(fechas), precios, tuple(sorted(eventos.values(), key=lambda e: e.fecha)))


def generar(semilla: int = SEMILLA, dias: int = DIAS) -> tuple[list[Precio], list[Evento]]:
    """Serie del índice de acciones y eventos (la interfaz de la versión 1)."""
    m = generar_mercado(semilla, dias)
    return m.serie(ACCIONES), list(m.eventos)


def guardar(mercado: Mercado, carpeta: Path = CARPETA) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    with open(carpeta / "precios.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNAS_PRECIOS)
        for i, fecha in enumerate(mercado.fechas):
            w.writerow([fecha.isoformat(), *(f"{mercado.precios[a][i]:.2f}" for a in ACTIVOS)])
    with open(carpeta / "eventos_cyber.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNAS_EVENTOS)
        w.writerows((e.fecha.isoformat(), e.severidad, e.descripcion) for e in mercado.eventos)


def cargar_mercado(carpeta: Path = CARPETA) -> Mercado:
    with open(carpeta / "precios.csv", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    fechas = tuple(date.fromisoformat(r["fecha"]) for r in filas)
    precios = {a: tuple(float(r[a]) for r in filas) for a in ACTIVOS}
    with open(carpeta / "eventos_cyber.csv", encoding="utf-8") as f:
        eventos = tuple(Evento(date.fromisoformat(r["fecha"]), r["severidad"], r["descripcion"]) for r in csv.DictReader(f))
    return Mercado(fechas, precios, eventos)


def cargar(carpeta: Path = CARPETA) -> tuple[list[Precio], list[Evento]]:
    """Serie del índice de acciones y eventos (la interfaz de la versión 1)."""
    m = cargar_mercado(carpeta)
    return m.serie(ACCIONES), list(m.eventos)


if __name__ == "__main__":
    m = generar_mercado()
    guardar(m)
    print(f"Generados {len(m.fechas)} días de {len(ACTIVOS)} activos y {len(m.eventos)} eventos en {CARPETA}")
