<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../assets/img/fase-05-oscuro.svg">
    <img src="../../assets/img/fase-05.svg" alt="Fase 05: Copiloto, plataforma y defensa" width="100%">
  </picture>
</p>

[← Fase 4](../04-senales-y-validacion/) · [Inicio](../../README.md) · [Fase 6 →](../06-paper-trading-y-producto/)

| Período | Estado | Hito de cierre |
|---|---|---|
| Jun – Ago 2027 | **Pendiente** | TIF defendido y aprobado |

## Objetivo

Que cada señal llegue explicada a quien decide, que el sistema corra fuera de la laptop y que el trabajo se defienda ante el jurado. Corresponde a la etapa 06 de CRISP-DM, despliegue.

## Qué se hace y por qué

### Copiloto LLM
Un modelo de lenguaje open source, ajustado con fine-tuning, que explica cada señal: qué variables pesaron, qué evento o noticia la motivó y qué tan confiable es.
**Por qué:** una señal sin explicación no sirve para decidir. El copiloto mantiene a la persona en el circuito.
**Límite importante:** el LLM **explica, no predice**. Su entrenamiento ya incluye noticias del período de prueba, así que usarlo para predecir sería fuga de información.

### Plataforma web
Una interfaz para ver las señales del día, su explicación y el estado del proyecto.
**Por qué:** facilita el seguimiento y la demostración ante el jurado. Es opcional para el TIF: si falta tiempo, se presenta desde notebooks.

### Despliegue en AWS

```mermaid
flowchart LR
    EB[EventBridge<br/>programación] --> L[Lambda<br/>ingesta diaria]
    L --> S3[(S3<br/>Parquet)]
    S3 --> BT[Batch sobre Fargate<br/>entrenamiento]
    BT --> DB[(DynamoDB<br/>señales)]
    S3 --> AT[Athena<br/>consultas]
    DB --> W[Plataforma web<br/>y copiloto]
    style DB fill:#FBEAEA,stroke:#D91E2B,color:#141414
```

| Componente | Para qué |
|---|---|
| EventBridge + Lambda | Descargar datos nuevos cada día sin servidores encendidos |
| S3 + Parquet | Guardar datos con el mismo formato que en local |
| Batch sobre Fargate | Entrenar bajo demanda, sin máquinas fijas |
| DynamoDB | Guardar las señales generadas |
| Athena | Consultar los datos con SQL |

**Seguridad de red:** VPC privada con firewall OPNsense y VPN IKEv2 para el acceso.
**Costo:** el entorno se enciende unas 4 horas por día con un disparador programado, con un presupuesto de unos USD 70 por mes.

### Memoria y defensa del TIF
Redacción de la memoria y armado de la presentación para el jurado.

## Qué se estudia

| Fuente | Para qué |
|---|---|
| Documentación de fine-tuning de LLM open source | Técnica de ajuste y requisitos de cómputo. |
| Documentación de AWS | Servicios del despliegue y costos. |
| Pautas de la CEIA para el TIF | Formato de la memoria y de la defensa. |

## Entregables

- [ ] Copiloto LLM con fine-tuning que explica señales
- [ ] Plataforma web (opcional para el TIF)
- [ ] Infraestructura en AWS con seguridad de red y encendido programado
- [ ] Memoria del TIF
- [ ] Presentación para el jurado
- [ ] Defensa

## Criterio de cierre

TIF defendido y aprobado.

## Riesgos de la fase

| Riesgo | Mitigación |
|---|---|
| El fine-tuning necesita más cómputo del previsto | Usar un modelo chico y técnicas de ajuste eficiente; medir costo antes de entrenar. |
| Falta tiempo para la plataforma o AWS | Son opcionales: el núcleo del TIF corre local en Docker. |
| Las fechas de defensa cambian | Confirmar el calendario con el director al cierre de la Fase 4. |

---

[← Fase 4](../04-senales-y-validacion/) · [Inicio](../../README.md) · [Fase 6 →](../06-paper-trading-y-producto/)
