<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../assets/img/fase-06-oscuro.svg">
    <img src="../../assets/img/fase-06.svg" alt="Fase 06: Paper trading y producto" width="100%">
  </picture>
</p>

[← Fase 5](../05-copiloto-plataforma-y-defensa/) · [Inicio](../../README.md)

| Período | Estado | Hito de cierre |
|---|---|---|
| Sep 2027 en adelante | **Pendiente** | Paper trading coherente con el backtest durante un período sostenido (meta: 6 meses) |

## Objetivo

Comprobar que lo que funcionó en el backtest funciona con datos en vivo, sin arriesgar capital, y preparar el sistema como producto. Esta fase queda **fuera del TIF**.

## Qué se hace y por qué

### Paper trading en Interactive Brokers
Las señales se siguen en una cuenta de paper trading (dinero simulado con precios reales).
**Por qué:** el backtest siempre es optimista. El paper trading muestra los costos, los horarios y los errores operativos reales.

### Bitácora de decisiones
Cada señal seguida o descartada se registra con su motivo, lo esperado y el resultado.
**Por qué:** con el tiempo, la bitácora muestra si los resultados vienen de una ventaja repetible o de la suerte.

### Monitoreo de drift y reentrenamiento
Se compara el comportamiento del modelo en vivo con el del backtest. Si se separan, se revisa y se reentrena.

```mermaid
flowchart LR
    A[Señales en vivo] --> B[Paper trading]
    B --> C[Bitácora]
    C --> D{¿Coherente con<br/>el backtest?}
    D -- sí --> E[Seguir midiendo]
    E --> A
    D -- no --> F[Revisar drift<br/>y reentrenar]
    F --> A
    style D fill:#FBEAEA,stroke:#D91E2B,color:#141414
```

### Propuesta de producto
Definir el cliente objetivo, el modelo de ingresos y los requisitos legales para ofrecer señales de inversión.
**Por qué:** ofrecer señales puede estar regulado según el país. El sistema se posiciona como soporte a la decisión, y antes de comercializarlo se hace una consulta legal.

## Qué se estudia

| Fuente | Para qué |
|---|---|
| Documentación de paper trading de Interactive Brokers | Operar la cuenta simulada y conectar las señales. |
| Material sobre drift de datos y de concepto | Detectar cuándo el modelo deja de valer. |

## Entregables

- [ ] Cuenta de paper trading conectada a las señales
- [ ] Bitácora de decisiones
- [ ] Tablero de monitoreo de drift
- [ ] Propuesta de producto con revisión legal

## Criterio de cierre

Resultados de paper trading coherentes con el backtest durante un período sostenido (meta: 6 meses) antes de considerar capital real.

## Riesgos de la fase

| Riesgo | Mitigación |
|---|---|
| Pasar a capital real demasiado pronto | Regla fija: no antes de cumplir el criterio de cierre. |
| Requisitos regulatorios | Consulta legal antes de cualquier oferta comercial. |

---

[← Fase 5](../05-copiloto-plataforma-y-defensa/) · [Inicio](../../README.md)
