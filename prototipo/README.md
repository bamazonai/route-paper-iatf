# Prototipo: robo-advisor para bancos

MVP del curso **IA aplicado a FinTech** (CEIA). Sigue la [hoja de ruta](../docs/hoja-de-ruta-iatf.md) y todo lo que hace está descrito antes en la [especificación](docs/especificacion.md).

El modelo propone, un motor de reglas revisa y la persona aprueba. Todo es simulado: no hay dinero real ni datos descargados.

**Probalo en el navegador:** https://bamazonai.github.io/route-paper-iatf/

La versión publicada no usa servidor: la página carga [Pyodide](https://pyodide.org) y corre el mismo código Python de `src/` dentro del navegador. La primera carga tarda unos segundos.

## Pantallas

**1 · Perfil de riesgo.** Tres preguntas definen cuánto de la billetera va al índice.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/pantalla-1-perfil-oscuro.png">
  <img src="docs/img/pantalla-1-perfil.png" alt="Pantalla de perfil de riesgo" width="100%">
</picture>

**2 · Señal explicada.** El 28/05/2025 el precio daba BUY, pero un evento de ciberseguridad grave del día anterior bajó la señal a HOLD. La zona sombreada muestra lo que pasó después, que el modelo no ve: el índice cayó 8% al día siguiente.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/pantalla-2-senal-oscuro.png">
  <img src="docs/img/pantalla-2-senal.png" alt="Pantalla de señal con el gráfico de precios y eventos" width="100%">
</picture>

**3 · Aprobación.** La propuesta pasa por el motor de reglas, que muestra en qué regla se detuvo y por qué. Si corresponde, la persona confirma y la billetera registra el movimiento con asientos de doble entrada.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/pantalla-3-aprobacion-oscuro.png">
  <img src="docs/img/pantalla-3-aprobacion.png" alt="Pantalla de aprobación con motor de reglas y billetera" width="100%">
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
| `python demo.py 2024-02-05` | BUY, perfil moderado: propone mover 5.000 y el motor pide confirmación |
| `python demo.py 2024-02-05 3 3 3` | BUY, perfil agresivo: propone 7.000 y el motor lo rechaza por superar el máximo |
| `python demo.py 2025-05-28` | El precio da BUY, pero un evento grave del día anterior la baja a HOLD; al día siguiente el índice cae 8% |

## Estado

| Parte | Estado |
|---|---|
| Especificación | Lista |
| Datos sintéticos, perfil, señal, rebalanceo y motor de reglas | Listo, con tests |
| Billetera simulada y API | Lista, con tests |
| Tres pantallas | Listas |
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
│   │   ├── perfil.py      # tres preguntas → conservador, moderado o agresivo
│   │   ├── datos.py       # generador de datos sintéticos
│   │   ├── senal.py       # señal base ajustada por eventos de ciberseguridad
│   │   ├── rebalanceo.py  # señal + perfil → propuesta
│   │   ├── reglas.py      # motor de reglas determinista
│   │   └── billetera.py   # asientos de doble entrada con idempotencia
│   ├── api/
│   │   ├── servicio.py    # lógica de cada ruta, en Python puro
│   │   └── app.py         # FastAPI, para correrlo en local
│   └── web/index.html     # las tres pantallas (con servidor o con Pyodide)
├── tests/
├── verify.py
├── demo.py
└── build_site.py          # arma la versión estática para GitHub Pages
```

La señal base es una regla simple de momentum con umbrales arbitrarios. Se reemplaza por el modelo del TIF cuando esté listo, sin cambiar el resto.

## Herramientas

Redacción y código con Claude. La especificación está escrita para que también pueda usarse con Antigravity o Claude Code.
