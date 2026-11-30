<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../assets/img/fase-03-oscuro.svg">
    <img src="../../assets/img/fase-03.svg" alt="Fase 03: Features y modelado" width="100%">
  </picture>
</p>

[← Fase 2](../02-datos-y-eda/) · [Inicio](../../README.md) · [Fase 4 →](../04-senales-y-validacion/)

| Período | Estado | Hito de cierre |
|---|---|---|
| Feb – Mar 2027 | **Pendiente** | Un modelo supera a los baselines en validación, sin tocar el período de prueba |

## Objetivo

Convertir los datos en variables con poder predictivo y entrenar los modelos que clasifican cada día en BUY, SELL o HOLD. Corresponde a las etapas 03 y 04 de CRISP-DM.

## Qué se hace y por qué

### Tres familias de variables

| Familia | Ejemplos | Qué aporta |
|---|---|---|
| Técnicas | Medias móviles, RSI, volatilidad, volumen relativo | El comportamiento reciente del precio |
| Sentimiento | Puntaje de FinBERT sobre noticias del día | Lo que el mercado está leyendo |
| Eventos de ciberseguridad | Ocurrencia, tipo e impacto del incidente | El diferencial del proyecto |

**Por qué FinBERT:** es un modelo open source ya entrenado con texto financiero. No hace falta entrenar un modelo de lenguaje desde cero para medir sentimiento.

### Modelos

- **XGBoost y Random Forest** como modelos principales. Son los que mejor funcionan con datos tabulares chicos como estos.
- **LSTM** solo como comparación opcional. Con unas 1.200 filas, una red recurrente tiende a sobreajustar.

**Por qué no deep learning como eje:** con datos diarios de pocos años, los modelos de árboles son más estables y más fáciles de interpretar.

### Baselines

| Baseline | Qué representa |
|---|---|
| Buy & hold | Lo que obtiene cualquiera sin modelo |
| Kronos | Lo que obtiene un modelo fundacional de velas, sin eventos ni sentimiento |

Si el modelo propio no supera a Kronos, las variables de eventos y sentimiento no están aportando.

### Métricas de clasificación
Precisión, recall, F1 y ROC-AUC por clase. Son necesarias pero no suficientes: las métricas de dinero llegan en la Fase 4.

## Cómo se entrena sin hacer trampa

```mermaid
flowchart LR
    A[2022 – 2024<br/>entrenamiento] --> B[Validación<br/>dentro de 2022 – 2024]
    B --> C{¿Supera a los<br/>baselines?}
    C -- no --> D[Revisar variables<br/>o planteo]
    D --> A
    C -- sí --> E[Pasa a la Fase 4]
    F[2025<br/>prueba] -. no se toca .-> E
    style F fill:#FBEAEA,stroke:#D91E2B,color:#141414
```

El año 2025 queda cerrado hasta la Fase 4. Mirarlo antes para ajustar el modelo lo convertiría en parte del entrenamiento.

## Qué se estudia

| Fuente | Para qué |
|---|---|
| Jansen, *Machine Learning for Algorithmic Trading* | Libro central: de variables a modelos en finanzas. |
| Murphy, *Technical Analysis of the Financial Markets* (capítulos puntuales) | Qué mide cada indicador técnico. |
| Paper de FinBERT | Cómo se entrenó y qué limitaciones tiene. |
| Paper de Kronos | Cómo usarlo como baseline de forma justa. |

## Entregables

- [ ] Pipeline de variables técnicas, de sentimiento y de eventos
- [ ] Modelos XGBoost y Random Forest entrenados
- [ ] Baselines buy & hold y Kronos evaluados con el mismo esquema
- [ ] Tabla comparativa de métricas por clase
- [ ] Análisis de importancia de variables

## Criterio de cierre

Al menos un modelo supera a los dos baselines en validación, sin haber usado datos de 2025.

## Riesgos de la fase

| Riesgo | Mitigación |
|---|---|
| Clases desbalanceadas (muchos HOLD) | Pesos por clase y métricas por clase, no solo exactitud global. |
| Las variables de eventos no aportan | Es un resultado válido: se reporta y se analiza por qué. |

---

[← Fase 2](../02-datos-y-eda/) · [Inicio](../../README.md) · [Fase 4 →](../04-senales-y-validacion/)
