<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../assets/img/fase-02-oscuro.svg">
    <img src="../../assets/img/fase-02.svg" alt="Fase 02: Datos y análisis exploratorio" width="100%">
  </picture>
</p>

[← Fase 1](../01-fundamentos/) · [Inicio](../../README.md) · [Fase 3 →](../03-features-y-modelado/)

| Período | Estado | Hito de cierre |
|---|---|---|
| Dic 2026 – Ene 2027 | **En curso** | Dataset unificado y alineado en el tiempo, con su informe de EDA |

## Objetivo

Tener un entorno que cualquiera pueda levantar con un comando y entender a fondo los datos antes de modelar. Corresponde a las etapas 02 y 03 de CRISP-DM.

## Qué se hace y por qué

### Entorno reproducible con Docker Compose
Un contenedor con Jupyter Lab y las dependencias fijadas en `requirements.txt`. La estructura del proyecto ya está creada (`src/data.py`, `Dockerfile`, `docker-compose.yml`, notebook inicial); falta levantarla con `docker-compose up`.
**Por qué:** el mismo entorno corre en la laptop y después en AWS. Si un resultado no se puede reproducir, no sirve para el TIF.

### Datos de mercado: SPY 2022–2026
Precios diarios OHLCV de SPY (ETF del S&P 500) descargados con `yfinance` y guardados en Parquet. Ocupan unas 1.195 filas y unos 66 KB.
**Por qué SPY:** es el activo más líquido y con datos más limpios. Sirve para validar el método antes de sumar otros activos.
**Por qué Parquet:** formato columnar, liviano, con tipos de datos, y el mismo que se usará en S3.

### Noticias financieras y eventos de ciberseguridad
Se evalúan dos fuentes de eventos: **VCDB** (base pública de incidentes) y **World Monitor**. La condición para usarlas es que cada evento tenga **fecha y hora de publicación confiables**.
**Por qué:** si no se sabe cuándo se conoció un evento, no se puede saber si el modelo lo habría tenido disponible. Sin eso, hay fuga de información.

### Análisis exploratorio (EDA)
Notebook `01_eda_spy.ipynb` con:
- retornos diarios y su distribución (colas gruesas);
- volatilidad móvil y cambios de régimen;
- valores faltantes y outliers;
- alineación temporal de eventos con precios: ¿el evento se conoció antes o después del cierre?

**Por qué:** el EDA decide qué variables tienen sentido construir en la Fase 3.

## Cómo se trabaja la alineación temporal

```mermaid
flowchart LR
    A[Evento publicado<br/>con fecha y hora] --> B{¿Antes del<br/>cierre del día?}
    B -- sí --> C[Se asigna a ese día]
    B -- no --> D[Se asigna al<br/>día hábil siguiente]
    C --> E[Se cruza con el<br/>retorno del día siguiente]
    D --> E
    style B fill:#FBEAEA,stroke:#D91E2B,color:#141414
```

La regla es simple: una variable solo puede usar información conocida **antes** del momento de la predicción.

## Qué se estudia

| Fuente | Para qué |
|---|---|
| Quantra, *Python for Trading: Basic* | Manejo de series de precios en Python. |
| Documentación de pandas | Índices de fecha, remuestreo y ventanas móviles. |
| Documentación de VCDB | Formato de los incidentes y qué campos tienen fecha. |

## Entregables

- [x] Datos OHLCV de SPY 2022–2026 en Parquet
- [x] Estructura del proyecto con Docker y notebook inicial
- [ ] Entorno levantado y verificado con `docker-compose up`
- [ ] Fuente de eventos de ciberseguridad elegida, con fechas verificadas
- [ ] Fuente de noticias financieras elegida
- [ ] Notebook de EDA completo
- [ ] Dataset unificado y alineado en el tiempo

## Criterio de cierre

Un único dataset con precios, noticias y eventos alineados por fecha, sin información futura, más el informe de EDA que lo describe.

## Riesgos de la fase

| Riesgo | Mitigación |
|---|---|
| Los eventos cyber no tienen fecha y hora confiables | Si una fuente no las tiene, se descarta. El proyecto puede seguir solo con precio y noticias, y se reporta la limitación. |
| Pocos eventos relevantes para SPY | Evaluar eventos que afecten a empresas grandes del índice, no solo al índice entero. |

---

[← Fase 1](../01-fundamentos/) · [Inicio](../../README.md) · [Fase 3 →](../03-features-y-modelado/)
