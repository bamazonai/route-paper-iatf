"""Demo por consola: perfil → señal → órdenes → motor de reglas → cartera.

Uso, desde la carpeta prototipo/:
    python demo.py                          # último día de los datos, perfil moderado
    python demo.py 2024-02-05 3 3 3         # fecha y respuestas del perfil (horizonte, caída, experiencia)
    python demo.py 2024-02-05 2 2 2 fija    # con el tarifario fijo (por defecto, porcentual)
    python demo.py backtest                 # compara las tres estrategias para los tres perfiles
"""

import sys
from datetime import date

from src.core import datos
from src.core.backtest import comparar
from src.core.broker import BrokerSimulado
from src.core.comisiones import TARIFAS
from src.core.formato import monto, pct


def num(x: float, formato: str = "g") -> str:
    return format(x, formato).replace(".", ",")
from src.core.perfil import calcular_perfil
from src.core.rebalanceo import proponer
from src.core.reglas import RECHAZAR, Mandato, evaluar
from src.core.senal import senales_diarias

mercado = datos.cargar_mercado()
senales = senales_diarias(mercado.serie(), list(mercado.eventos))

if sys.argv[1:2] == ["backtest"]:
    for respuestas in ((1, 1, 1), (2, 2, 2), (3, 3, 3)):
        perfil = calcular_perfil(*respuestas)
        print(f"\nPerfil {perfil.nombre} · tarifario porcentual (ilustrativo, datos sintéticos)")
        for r in comparar(mercado, senales, perfil, TARIFAS["porcentual"]).values():
            m = r.metricas
            print(f"  {r.nombre:<26} final {monto(m.valor_final):>10}  retorno {pct(m.retorno_total):>6}  "
                  f"Sharpe {num(m.sharpe, '.2f'):>5}  máx. caída {pct(m.maxima_caida):>6}  comisiones {monto(m.comisiones):>6}")
    sys.exit(0)

fecha = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else max(senales)
respuestas = [int(x) for x in sys.argv[2:5]] if len(sys.argv) >= 5 else [2, 2, 2]
tarifa = TARIFAS[sys.argv[5]] if len(sys.argv) > 5 else TARIFAS["porcentual"]

broker = BrokerSimulado.con_deposito()
perfil = calcular_perfil(*respuestas)
objetivo = ", ".join(f"{a.lower()} {pct(p, 0)}" for a, p in perfil.pesos.items() if p)
print(f"1. Perfil: {perfil.nombre} (puntaje {perfil.puntaje}) → {objetivo}")

senal = senales[fecha]
print(f"2. Señal del {senal.fecha:%d/%m/%Y}: {senal.tipo}")
print(f"   {senal.explicacion}")

propuesta = proponer(fecha, senal.tipo, perfil, broker.posiciones(), broker.efectivo(),
                     mercado.precios_del_dia(fecha), tarifa)
if propuesta is None:
    print("3. Órdenes: no hay nada que mover.")
    sys.exit(0)
print(f"3. Órdenes ({tarifa.nombre.lower()}: {tarifa.detalle}):")
for o in propuesta.ordenes:
    print(f"   {o.lado:<6} {o.activo:<8} {num(o.cantidad):>12} × {monto(o.precio):>10} = {monto(o.monto):>9}  comisión {monto(o.comision)}")
print(f"   Total {monto(propuesta.monto_total)} · comisiones {monto(propuesta.comisiones)}")

resultado = evaluar(propuesta, Mandato(), broker.posiciones(), broker.efectivo())
print(f"4. Motor de reglas: {resultado.decision} (regla {resultado.regla})")
print(f"   {resultado.motivo}")

if resultado.decision != RECHAZAR:
    for i, o in enumerate(propuesta.ordenes):
        broker.ejecutar(f"demo-{i}", o, fecha)
    c = broker.cartera(mercado.precios_del_dia(fecha))
    print(f"5. Cartera después de confirmar: total {monto(c['total'])}, efectivo {monto(c['efectivo'])}, "
          f"comisiones {monto(c['comisiones'])}. Asientos cuadran: {'sí' if broker.cuadra() else 'no'}.")
