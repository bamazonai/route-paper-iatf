# Metodología del proyecto

[← Volver al inicio](../README.md)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../assets/img/metodologia-proyecto-oscuro.svg">
    <img src="../assets/img/metodologia-proyecto.svg" alt="Metodología del proyecto" width="100%">
  </picture>
</p>

El proyecto usa tres marcos a la vez, cada uno para una pregunta distinta:

| Marco | Pregunta que responde |
|---|---|
| CRISP-DM | ¿En qué etapa del trabajo con datos estamos y qué sigue? |
| Sprints | ¿Qué se entrega en las próximas semanas y cómo lo revisamos? |
| Vigilancia tecnológica | ¿Qué cambió afuera (competidores, patentes, proyectos) que afecte el plan? |

---

## 1. CRISP-DM: el ciclo del trabajo con datos

CRISP-DM (*Cross-Industry Standard Process for Data Mining*) divide un proyecto de datos en seis etapas. No es lineal: cada etapa puede devolver a una anterior, y la evaluación puede obligar a replantear el problema.

| Etapa | Qué se hace en este proyecto | Fase |
|---|---|---|
| **01 · Comprensión del negocio** | Definir qué es una buena señal: BUY, SELL o HOLD, medida con retorno, Sharpe y drawdown frente a buy & hold. | [Fase 1](../fases/01-fundamentos/) |
| **02 · Comprensión de los datos** | Explorar precios OHLCV, noticias y eventos de ciberseguridad: cobertura, faltantes, outliers y fechas. | [Fase 2](../fases/02-datos-y-eda/) |
| **03 · Preparación de los datos** | Limpiar, normalizar y alinear en el tiempo; construir indicadores técnicos, sentimiento y variables de eventos. | [Fases 2 y 3](../fases/03-features-y-modelado/) |
| **04 · Modelado** | Entrenar clasificadores (XGBoost, Random Forest) y compararlos contra los baselines. | [Fase 3](../fases/03-features-y-modelado/) |
| **05 · Evaluación** | Pasar de predicción a señal, validar con CV purgada y backtest con costos. | [Fase 4](../fases/04-senales-y-validacion/) |
| **06 · Despliegue** | Copiloto que explica, plataforma, AWS y luego paper trading. | [Fases 5 y 6](../fases/05-copiloto-plataforma-y-defensa/) |

**Por qué CRISP-DM.** Es el estándar más usado para proyectos de datos y obliga a empezar por el negocio, no por el modelo. En trading esto importa: un modelo con buena precisión puede perder dinero si no se mide con las métricas correctas.

---

## 2. Sprints: el ritmo de ejecución

La ejecución se organiza en sprints, con un backlog de épicas e historias de usuario. Cada historia tiene criterios de aceptación medibles.

```mermaid
flowchart LR
    A[Backlog de épicas<br/>e historias] --> B[Planificación<br/>del sprint]
    B --> C[Trabajo:<br/>estudio, código, notebooks]
    C --> D[Revisión:<br/>¿se cumplen los criterios?]
    D --> E[Retrospectiva:<br/>qué cambiar]
    E --> A
    style D fill:#FBEAEA,stroke:#D91E2B,color:#141414
```

**Definición de terminado.** Una historia está terminada cuando:

- el código está en el repositorio del sistema y corre en el entorno Docker;
- el notebook se ejecuta de principio a fin sin pasos manuales;
- la decisión y su porqué quedan en la bitácora de la fase.

---

## 3. Vigilancia tecnológica: mirar afuera todo el tiempo

La vigilancia viene de la materia **Gestión de la Tecnología e Innovación** (GTI) y sigue el enfoque de la norma IRAM-ISO 56006. Su objetivo es detectar a tiempo lo que puede cambiar el plan.

| Qué se vigila | Herramienta | Qué se hace con lo encontrado |
|---|---|---|
| Patentes | Google Patents | Verificar que el enfoque no repita una solución protegida. |
| Competidores | Búsqueda y alertas | Ubicar el diferencial frente a productos de sentimiento y señales. |
| Proyectos abiertos | GitHub (forks de World Monitor, Kronos, TradingAgents) | Reusar lo que sirve como fuente o baseline. |
| Novedades | Google Alerts en español e inglés | Revisar al cierre de cada fase si algo cambia el alcance. |

---

## 4. Bitácora de decisiones

Cada fase lleva una bitácora corta con las decisiones importantes. Cada entrada tiene cuatro partes: **qué se decidió**, **qué alternativas había**, **por qué se eligió esta** y **qué la haría cambiar**. Ejemplo:

> **Decisión:** desarrollo local con Docker hasta la Fase 5.
> **Alternativas:** trabajar en AWS desde el inicio.
> **Por qué:** los datos diarios de SPY pesan unos 66 KB; la nube no aporta nada en esta etapa y suma costo.
> **Qué la cambiaría:** que el entrenamiento del copiloto LLM necesite GPU.
