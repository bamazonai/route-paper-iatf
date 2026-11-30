<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../assets/img/fase-04-oscuro.svg">
    <img src="../../assets/img/fase-04.svg" alt="Fase 04: Señales y validación temporal" width="100%">
  </picture>
</p>

[← Fase 3](../03-features-y-modelado/) · [Inicio](../../README.md) · [Fase 5 →](../05-copiloto-plataforma-y-defensa/)

| Período | Estado | Hito de cierre |
|---|---|---|
| Abr – May 2027 | **Pendiente** | Backtest out-of-sample reproducible y documentado, aunque el resultado sea negativo |

## Objetivo

Pasar de "el modelo predice" a "esta señal habría funcionado", con una validación que resista a un jurado escéptico. Corresponde a la etapa 05 de CRISP-DM, evaluación.

## Qué se hace y por qué

### De predicción a señal
El modelo entrega una probabilidad por clase. La señal sale de esa probabilidad, y el **tamaño de la posición** sale del criterio de Kelly.
**Por qué Kelly fraccional:** Kelly completo asume que la probabilidad es exacta. Si el modelo está sobreconfiado, Kelly completo arriesga de más. Usar una fracción reduce ese riesgo.

### Calibración de probabilidades
Antes de usar Kelly se mide si el modelo está calibrado: cuando dice 70 %, ¿acierta cerca del 70 % de las veces?
**Por qué:** Kelly es tan bueno como la probabilidad que recibe.

### Validación cruzada purgada con embargo
La validación cruzada clásica mezcla días al azar y filtra información, porque los datos financieros están correlacionados en el tiempo. Se usa la variante de López de Prado:

```mermaid
flowchart LR
    A[Bloque de<br/>entrenamiento] --> P[Purga:<br/>se quitan días<br/>que se solapan]
    P --> T[Bloque de<br/>prueba]
    T --> E[Embargo:<br/>margen después<br/>de la prueba]
    E --> B[Bloque de<br/>entrenamiento]
    style T fill:#FBEAEA,stroke:#D91E2B,color:#141414
```

### Esquema temporal final

| Período | Uso |
|---|---|
| 2022 – 2024 | Entrenamiento y validación cruzada purgada |
| 2025 | Prueba out-of-sample, se usa **una sola vez** |
| 2026 | Ventana para medir drift |

### Backtest con costos
Simulación de las señales sobre 2025 con comisiones y spread. Métricas: retorno acumulado, ratio de Sharpe, drawdown máximo y Sharpe deflactado, siempre frente a buy & hold.
**Por qué Sharpe deflactado:** si se probaron muchas variantes en la Fase 3, alguna sale bien por azar. El deflactado lo corrige.

## Qué se estudia

| Fuente | Para qué |
|---|---|
| López de Prado, *Advances in Financial Machine Learning* | Validación purgada, embargo, etiquetado y Sharpe deflactado. |
| Material sobre el criterio de Kelly | Supuestos y versión fraccional. |

## Entregables

- [ ] Pipeline de predicción a señal con Kelly fraccional
- [ ] Análisis de calibración del modelo
- [ ] Validación cruzada purgada con embargo
- [ ] Backtest 2025 con costos de transacción
- [ ] Informe de resultados: retorno, Sharpe, drawdown y Sharpe deflactado frente a buy & hold

## Criterio de cierre

Un backtest out-of-sample que cualquiera puede volver a correr y obtener los mismos números. **Un resultado negativo también cierra la fase**: lo que se evalúa es el rigor del método.

## Riesgos de la fase

| Riesgo | Mitigación |
|---|---|
| Tentación de ajustar el modelo después de ver 2025 | 2025 se usa una sola vez; cualquier ajuste posterior se reporta como tal. |
| Resultados que dependen de pocos días extremos | Revisar la contribución de cada operación al retorno total. |

---

[← Fase 3](../03-features-y-modelado/) · [Inicio](../../README.md) · [Fase 5 →](../05-copiloto-plataforma-y-defensa/)
