# Prototipo: robo-advisor para bancos

MVP del curso **IA aplicado a FinTech** (CEIA). Sigue la [hoja de ruta](../docs/hoja-de-ruta-iatf.md) y todo lo que hace está descrito antes en la [especificación](docs/especificacion.md).

El modelo propone, un motor de reglas revisa y la persona aprueba. Todo es simulado: no hay dinero real ni datos descargados.

## Estado

| Parte | Estado |
|---|---|
| Especificación | Lista |
| Datos sintéticos, perfil, señal, rebalanceo y motor de reglas | Listo, con tests |
| Billetera simulada y API | Pendiente |
| Tres pantallas y demo final | Pendiente |

## Cómo correrlo

Con Python 3.11 o más nuevo, desde esta carpeta:

```bash
pip install -r requirements.txt
python -m src.core.datos     # genera data/ (ya viene generado)
python verify.py             # revisa los datos y corre los tests
python demo.py               # recorrido por consola, último día de los datos
```

Algunas fechas que muestran casos distintos:

| Comando | Qué pasa |
|---|---|
| `python demo.py 2024-02-05` | BUY, perfil moderado: propone mover 5.000 y el motor pide confirmación |
| `python demo.py 2024-02-05 3 3 3` | BUY, perfil agresivo: propone 7.000 y el motor lo rechaza por superar el máximo |
| `python demo.py 2025-05-28` | El precio da BUY, pero un evento grave del día anterior la baja a HOLD; al día siguiente el índice cae 8% |

## Estructura

```
prototipo/
├── docs/especificacion.md
├── data/                  # precios.csv y eventos_cyber.csv (sintéticos, semilla 42)
├── src/core/
│   ├── perfil.py          # tres preguntas → conservador, moderado o agresivo
│   ├── datos.py           # generador de datos sintéticos
│   ├── senal.py           # señal base ajustada por eventos de ciberseguridad
│   ├── rebalanceo.py      # señal + perfil → propuesta
│   └── reglas.py          # motor de reglas determinista
├── tests/
├── verify.py
└── demo.py
```

La señal base es una regla simple de momentum con umbrales arbitrarios. Se reemplaza por el modelo del TIF cuando esté listo, sin cambiar el resto.
