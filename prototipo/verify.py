"""Verificación del prototipo (ver docs/especificacion.md, sección Verificación).

Uso, desde la carpeta prototipo/:
    python verify.py
"""

import csv
import subprocess
import sys
from datetime import date

from src.core import datos

ok = True


def check(condicion: bool, mensaje: str) -> None:
    global ok
    print(("  OK   " if condicion else "  FALLA ") + mensaje)
    ok = ok and condicion


def revisar_csv(nombre: str, columnas: list[str]) -> list[dict]:
    ruta = datos.CARPETA / nombre
    check(ruta.exists(), f"{nombre} existe")
    if not ruta.exists():
        return []
    with open(ruta, encoding="utf-8") as f:
        lector = csv.DictReader(f)
        filas = list(lector)
        check(lector.fieldnames == columnas, f"{nombre} tiene las columnas {columnas}")
    check(all(all(v not in (None, "") for v in fila.values()) for fila in filas), f"{nombre} no tiene valores vacíos")
    fechas = [date.fromisoformat(f["fecha"]) for f in filas]
    check(fechas == sorted(fechas), f"{nombre} tiene las fechas ordenadas")
    return filas


print("Datos")
precios = revisar_csv("precios.csv", datos.COLUMNAS_PRECIOS)
check(all(float(f[a]) > 0 for f in precios for a in datos.ACTIVOS), "todos los precios son positivos")
eventos = revisar_csv("eventos_cyber.csv", datos.COLUMNAS_EVENTOS)
check(all(e["severidad"] in datos.SEVERIDADES for e in eventos), "las severidades son baja, media o alta")
check(datos.cargar_mercado() == datos.generar_mercado(), f"los datos coinciden con la semilla {datos.SEMILLA}")

print("Tests")
check(subprocess.call([sys.executable, "-m", "pytest", "-q"]) == 0, "pytest pasa")

print("\nTodo bien." if ok else "\nHay fallas.")
sys.exit(0 if ok else 1)
