<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../assets/img/fase-01-oscuro.svg">
    <img src="../../assets/img/fase-01.svg" alt="Fase 01: Fundamentos del emprendimiento" width="100%">
  </picture>
</p>

[← Inicio](../../README.md) · [Fase 2 →](../02-datos-y-eda/)

| Período | Estado | Hito de cierre |
|---|---|---|
| Jun – Nov 2026 | **Completado** | Alcance aprobado por el director |

## Objetivo

Dejar definido **qué** se va a construir, **para qué** y **contra qué** se compara, antes de escribir código. Corresponde a la etapa 01 de CRISP-DM, comprensión del negocio.

## Qué se hizo y por qué

### Charter del TIF
Documento base del proyecto, escrito en LaTeX. Incluye planificación de sprints, diagrama de Gantt, gobierno de datos, gestión de riesgos, gestión de calidad y procesos de cierre. Se presentó en la materia de Gestión de Proyectos.
**Por qué:** fija el alcance por escrito. Cuando aparece una idea nueva, se contrasta con el charter antes de sumarla.

### Definición de la señal y sus métricas
El problema se plantea como clasificación en tres clases: **BUY, SELL o HOLD**. El éxito no se mide solo con precisión, sino con retorno acumulado, ratio de Sharpe y drawdown máximo frente a buy & hold.
**Por qué:** un modelo puede acertar mucho y aun así perder dinero si falla en los movimientos grandes.

### Vigilancia tecnológica (TP1 de GTI)
Búsqueda de patentes en Google Patents (por ejemplo, US8285619B2), análisis de competidores que venden señales basadas en sentimiento (iSENTIUM, Crowdsense.ai), revisión de estudios de eventos sobre incidentes de seguridad y retornos bursátiles, y configuración de Google Alerts.
**Por qué:** confirma que el enfoque no repite algo existente y muestra dónde está el hueco.

### Evaluación de proyectos abiertos
Se revisaron tres proyectos y se hizo fork de cada uno:

| Proyecto | Qué hace | Rol en el TIF |
|---|---|---|
| World Monitor | Detecta eventos de noticias y geopolítica | Fuente candidata de eventos, si exporta fechas confiables |
| Kronos | Modelo fundacional de velas (OHLCV) | Baseline cuantitativo |
| TradingAgents | Agentes LLM que debaten compra o venta | Comparación cualitativa; es poco reproducible |

**Por qué:** ninguno usa eventos de ciberseguridad como señal ni valida con rigor temporal. Ese es el diferencial del proyecto.

### Decisiones de alcance aprobadas por el director
- Se pueden usar modelos open source.
- Se puede hacer fine-tuning de un LLM open source.
- El sistema es de **soporte a la decisión**: genera señales, no ejecuta órdenes.

## Qué se estudió

| Fuente | Para qué |
|---|---|
| Malkiel, *A Random Walk Down Wall Street* | Entender por qué es difícil superar al mercado y qué dice la hipótesis de mercados eficientes. |
| Quantra, *Stock Market Basics* | Mecánica básica: órdenes, índices, OHLCV. |
| Diapositivas de GTI | Vigilancia tecnológica e inteligencia estratégica. |

## Entregables

- [x] Charter del TIF con planificación, riesgos y calidad
- [x] Presentación de Gestión de Proyectos
- [x] Informe de vigilancia tecnológica (TP1 de GTI)
- [x] Forks y evaluación de World Monitor, Kronos y TradingAgents
- [x] Alcance aprobado por el director
- [x] Hoja de ruta (este repositorio)

## Criterio de cierre

La fase cierra cuando el director aprueba el alcance. **Cumplido.**

## Riesgos de la fase

| Riesgo | Qué pasó |
|---|---|
| Alcance demasiado amplio (incluir ejecución de órdenes) | Se separó: la ejecución pasa a la Fase 6, fuera del TIF. |
| Las capturas de proyectos abiertos no muestran métricas reales | Se tratan como hipótesis hasta probarlos con validación temporal propia. |

---

[← Inicio](../../README.md) · [Fase 2 →](../02-datos-y-eda/)
