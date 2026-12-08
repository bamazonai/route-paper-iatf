---
name: linea-grafica-tif
description: Línea gráfica del repositorio del TIF. Úsalo para crear o modificar banners, diagramas, cabeceras de fase o cualquier imagen del repo, y para escribir README que las usen.
---

# Línea gráfica del TIF

Todas las imágenes del repo salen de un solo script, `tools/build_assets.py`. Nunca se editan los SVG a mano: se cambia el script y se regenera.

```bash
pip install fonttools uharfbuzz      # cairosvg solo para las vistas previas
python tools/build_assets.py         # escribe assets/img/*.svg (versión clara y -oscuro)
python tools/build_assets.py --png /tmp/preview
```

## Principios
1. **Editorial y sobrio.** Fondo crema, un solo color de acento (rojo) y mucho aire. Nada de degradados, sombras, emojis ni íconos decorativos.
2. **El rojo marca lo importante.** Úsalo para la etiqueta de sección, el estado actual y el diferencial del proyecto (los eventos de ciberseguridad), y para nada más. Si todo es rojo, nada lo es.
3. **Cada imagen cuenta algo.** Un gráfico decorativo se reemplaza por uno que explique el proyecto. Si los datos son inventados, se marca "serie ilustrativa".
4. **Funciona en los dos temas de GitHub.** Toda pieza nueva se genera en versión clara y oscura.
5. **Sin marcas ajenas.** Este es un entregable académico: no lleva logos de empresas ni de terceros.

## Tokens
Están definidos en `TEMAS` dentro del script; no los repitas en otro lado.

| Token | Claro | Oscuro | Uso |
|---|---|---|---|
| `rojo` | `#D91E2B` | `#F0505B` | Texto y trazos de acento |
| `rojo_fill` | `#D91E2B` | `#D91E2B` | Rellenos con texto blanco encima |
| `tinta` | `#141414` | `#F3EEE6` | Títulos y texto principal |
| `gris` | `#6B655E` | `#A39B91` | Texto secundario y flechas |
| `hueso` | `#FAF7F2` | `#161412` | Fondo de la pieza |
| `papel` | `#FFFFFF` | `#1F1C19` | Fondo de tarjetas |
| `linea` | `#DDD6CB` | `#3A352F` | Bordes y divisores |
| `suave` | `#F1ECE4` | `#24201C` | Bandas y chips |
| `rosado` | `#FBEAEA` | `#3A1A1D` | Tarjeta destacada |

`blanco` se usa solo para texto sobre rojo. Si usaras `blanco` como fondo de una tarjeta, se rompe el modo oscuro: para eso está `papel`.

## Tipografía
- **DM Serif Display** (`SERIF`): títulos, números grandes y nombres de fase. Nunca se usa para párrafos.
- **Instrument Sans** (`SANS`, `SANS_B`): textos, etiquetas y estados.
- Etiquetas de sección: `SANS_B` de 11 a 13 px, en MAYÚSCULAS, tracking 1.2–2.2 y color `rojo`.
- El texto se convierte a trazos (`T`, `TL`), así que los SVG se ven igual en cualquier máquina. Las fuentes viven en `assets/fonts/` (OFL).

## Medidas
- Ancho fijo `W = 1280` y margen `M = 64`. El alto lo calcula cada pieza a partir de su contenido.
- Tarjetas: `rx=12`, borde de 1.25 y 18 px de padding interno.
- Pastillas de estado (`pill`): Completado (relleno rojo), En curso (borde rojo) y Pendiente (borde gris).
- `heading(título, subtítulo)` abre cada diagrama: título en serif de 34 y subtítulo en sans de 15.

## Componentes del script
`T` (texto), `TL` (texto con salto de línea), `fits` (valida que entre), `rect`, `line` (flecha), `card` (con `accent=True` para la tarjeta final en rojo y `destacar="ETIQUETA"` para marcar un diferencial), `pill`, `heading`, `doc` (envuelve la pieza).

## Cómo agregar una pieza nueva
1. Escribí una función que devuelva `doc(alto, cuerpo, título_accesible)`, usando solo los colores de `C[...]`.
2. Registrala en `generar()` con su nombre y `{sufijo}`, para que salgan las dos versiones.
3. Si `fits` o `wrap` lanzan "No entra", acortá el texto en vez de achicar la letra. El texto corrido no baja de 13 px; solo las etiquetas en mayúscula van de 10 a 12.
4. Generá las vistas previas con `--png` y miralas en las dos versiones antes de hacer commit.

## En los README
Las imágenes van siempre con `<picture>`, para que GitHub elija según el tema:

```html
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/img/NOMBRE-oscuro.svg">
    <img src="assets/img/NOMBRE.svg" alt="Descripción de la imagen" width="100%">
  </picture>
</p>
```

En los diagramas Mermaid, el nodo clave se destaca así:
`style X fill:#FBEAEA,stroke:#D91E2B,color:#141414`

## Tono de los textos
Español claro e impersonal, como el resto del repo ("se valida", "se entrena"). Las etiquetas describen qué es cada cosa, no venden. Las fechas futuras se marcan como estimadas.

## El prototipo: misma paleta, otra estructura
`prototipo/src/web/index.html` usa la paleta de este repo con una estructura de producto fintech.
- **Fondo:** tinta cálida (`#0F0E0D`) con un brillo rojo muy suave arriba y una retícula de 72 px que se desvanece hacia abajo. En claro, el fondo es hueso.
- **Tipografía:** Poppins (400, 500 y 600) para todo, con tracking cerrado (−0.03em) en títulos y cifras, y cifras tabulares. Ahí no se usa DM Serif Display.
- **Color:** los mismos tokens (`rojo`, `rojo_fill`, `tinta`, `hueso`, `gris`, `linea`). El rojo marca el estado activo, los eventos cyber y las alertas; BUY va en tinta, HOLD en línea y SELL en gris. No se agregan colores nuevos.
- **Activos:** acciones, bitcoin, oro y bonos van en tonos de tinta (100%, 68%, 44% y 24% sobre el papel) y el efectivo en `linea`. En el backtest, la estrategia con eventos cyber va en rojo, la de solo precio en gris y comprar y mantener en tinta punteada.
- **Formas:** tarjetas de radio 18 con borde de 1 px; pastillas redondas para los pasos, los botones y los estados.
- **Temas:** el oscuro es el principal; el claro sale por `prefers-color-scheme: light`.
- **Capturas:** cuando cambia la interfaz, se regeneran las capturas de `prototipo/docs/img/` en los dos temas.
