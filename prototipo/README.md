# Prototipo: robo-advisor para bancos

MVP del curso **IA aplicado a FinTech** (CEIA). Sigue la [hoja de ruta](../docs/hoja-de-ruta-iatf.md) y todo lo que hace está descrito antes en la [especificación](docs/especificacion.md).

El modelo propone, un motor de reglas revisa y la persona aprueba. Todo es simulado: no hay dinero real ni datos descargados.

**Probalo en el navegador:** https://bamazonai.github.io/route-paper-iatf/

La versión publicada no usa servidor: la página carga [Pyodide](https://pyodide.org) y corre el mismo código Python de `src/` dentro del navegador. La primera carga tarda unos segundos.

## Pantallas

Inspiradas en plataformas que un banco ya conoce: el *Portfolio* y el *PortfolioAnalyst* de Interactive Brokers y el mercado spot de Binance.

**1 · Perfil.** Tres preguntas definen la cartera objetivo entre acciones, bonos, oro, bitcoin y efectivo.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/pantalla-1-perfil-oscuro.png">
  <img src="docs/img/pantalla-1-perfil.png" alt="Pantalla de perfil de riesgo con la cartera objetivo" width="100%">
</picture>

**2 · Señal.** El 28/05/2025 el precio daba BUY, pero un evento de ciberseguridad grave del día anterior bajó la señal a HOLD. La zona sombreada muestra lo que pasó después, que el modelo no ve: el índice cayó 8% al día siguiente.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/pantalla-2-senal-oscuro.png">
  <img src="docs/img/pantalla-2-senal.png" alt="Pantalla de señal con el gráfico de precios y eventos" width="100%">
</picture>

**3 · Órdenes.** La señal se convierte en órdenes de compra y venta, cada una con su comisión: porcentual (0,10%, como el spot de Binance) o fija por unidad (como IBKR Pro). El motor de reglas revisa todas las órdenes contra el mandato y la persona confirma.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/pantalla-3-ordenes-oscuro.png">
  <img src="docs/img/pantalla-3-ordenes.png" alt="Pantalla de órdenes con comisiones, motor de reglas y mandato" width="100%">
</picture>

**4 · Cartera.** Posiciones valuadas al día elegido, con costo promedio, resultado realizado y no realizado, comisiones pagadas, historial de órdenes y asientos de doble entrada. El bróker simulado tiene la misma interfaz que tendría un conector a la cuenta paper de IBKR o al testnet de Binance.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/pantalla-4-cartera-oscuro.png">
  <img src="docs/img/pantalla-4-cartera.png" alt="Pantalla de cartera con posiciones e historial de órdenes" width="100%">
</picture>

**5 · Backtest.** La estrategia con eventos cyber, la misma sin eventos y comprar y mantener, día por día y con comisiones. El resultado es ilustrativo: los datos sintéticos se armaron para que algunos eventos lleguen antes de una caída.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/pantalla-5-backtest-oscuro.png">
  <img src="docs/img/pantalla-5-backtest.png" alt="Pantalla de backtest con las tres curvas y la tabla de métricas" width="100%">
</picture>

## Cómo correrlo en local

Con Python 3.11 o más nuevo, desde esta carpeta:

```bash
pip install -r requirements.txt
python verify.py                     # revisa los datos y corre los tests
uvicorn src.api.app:app --reload     # abrir http://127.0.0.1:8000
```

La documentación de la API queda en http://127.0.0.1:8000/docs.

Para probar la versión estática como queda en GitHub Pages:

```bash
npm pack pyodide@314.0.8 && tar xzf pyodide-314.0.8.tgz
python build_site.py --salida _site --pyodide package
python -m http.server -d _site 8000
```

El workflow `.github/workflows/pages.yml` hace lo mismo en cada push a `main` que toque `prototipo/`: corre `verify.py` y, si todo pasa, publica el sitio.

También hay una demo por consola:

| Comando | Qué pasa |
|---|---|
| `python demo.py 2024-02-05` | BUY, perfil moderado: cuatro órdenes por 8.500 y el motor pide confirmación |
| `python demo.py 2024-02-05 3 3 3` | BUY, perfil agresivo: la orden de acciones es de 6.000 y el motor la rechaza por superar el máximo |
| `python demo.py 2024-02-05 2 2 2 fija` | Lo mismo con el tarifario fijo por unidad |
| `python demo.py backtest` | Las tres estrategias para los tres perfiles, con comisiones |
| `python demo.py 2025-05-28` | El precio da BUY, pero un evento grave del día anterior la baja a HOLD; al día siguiente el índice cae 8% |

## Estado

| Parte | Estado |
|---|---|
| Especificación | Lista |
| Datos sintéticos de cuatro activos, perfil, señal y motor de reglas | Listo, con tests |
| Órdenes con comisiones y bróker simulado | Listo, con tests |
| Backtest con costos | Listo, con tests |
| API y cinco pantallas | Listas |
| Publicación en GitHub Pages | Lista (con Pyodide) |

## Estructura

```
prototipo/
├── docs/
│   ├── especificacion.md
│   └── img/               # capturas de las pantallas (claro y oscuro)
├── data/                  # precios.csv y eventos_cyber.csv (sintéticos, semilla 42)
├── src/
│   ├── core/
│   │   ├── perfil.py      # tres preguntas → cartera objetivo por activo
│   │   ├── datos.py       # acciones, bonos, oro y bitcoin sintéticos, y eventos cyber
│   │   ├── senal.py       # señal base ajustada por eventos de ciberseguridad
│   │   ├── comisiones.py  # tarifarios porcentual (Binance) y fijo (IBKR)
│   │   ├── rebalanceo.py  # señal + perfil + cartera → órdenes
│   │   ├── reglas.py      # motor de reglas determinista
│   │   ├── broker.py      # bróker simulado: posiciones, doble entrada e idempotencia
│   │   └── backtest.py    # estrategias día por día con costos
│   ├── api/
│   │   ├── servicio.py    # lógica de cada ruta, en Python puro
│   │   └── app.py         # FastAPI, para correrlo en local
│   └── web/index.html     # las cinco pantallas (con servidor o con Pyodide)
├── tests/
├── verify.py
├── demo.py
└── build_site.py          # arma la versión estática para GitHub Pages
```

La señal base es una regla simple de momentum con umbrales arbitrarios. Se reemplaza por el modelo del TIF cuando esté listo, sin cambiar el resto.

## Herramientas

Redacción y código con Claude. La especificación está escrita para que también pueda usarse con Antigravity o Claude Code.
