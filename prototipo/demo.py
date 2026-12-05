"""Demo por consola del núcleo: perfil → señal → propuesta → motor de reglas.

Uso, desde la carpeta prototipo/:
    python demo.py                      # último día de los datos, perfil moderado
    python demo.py 2024-03-14 3 3 3     # fecha y respuestas del perfil (horizonte, caída, experiencia)
"""

import sys
from datetime import date

from src.core import datos
from src.core.formato import monto, pct
from src.core.perfil import calcular_perfil
from src.core.rebalanceo import EFECTIVO, INDICE, proponer
from src.core.reglas import Mandato, evaluar
from src.core.senal import calcular_senal

fecha = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else None
respuestas = [int(x) for x in sys.argv[2:5]] if len(sys.argv) >= 5 else [2, 2, 2]

precios, eventos = datos.cargar()
saldos = {EFECTIVO: 10_000.0, INDICE: 0.0}
mandato = Mandato()

perfil = calcular_perfil(*respuestas)
print(f"1. Perfil: {perfil.nombre} (puntaje {perfil.puntaje}, objetivo {pct(perfil.peso_objetivo, 0)} en el índice)")

senal = calcular_senal(precios, eventos, fecha)
print(f"2. Señal del {senal.fecha:%d/%m/%Y}: {senal.tipo}")
print(f"   {senal.explicacion}")

propuesta = proponer(senal, perfil, saldos)
if propuesta is None:
    print("3. Propuesta: no hay nada que mover.")
    sys.exit(0)
print(f"3. Propuesta: mover {monto(propuesta.monto)} de {propuesta.origen} a {propuesta.destino} "
      f"(peso del índice {pct(propuesta.peso_actual, 0)} → {pct(propuesta.peso_propuesto, 0)})")

resultado = evaluar(propuesta, mandato, saldos)
print(f"4. Motor de reglas: {resultado.decision} (regla {resultado.regla})")
print(f"   {resultado.motivo}")
