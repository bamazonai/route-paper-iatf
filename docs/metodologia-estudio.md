# Metodología de estudio

[← Volver al inicio](../README.md)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../assets/img/metodologia-estudio-oscuro.svg">
    <img src="../assets/img/metodologia-estudio.svg" alt="Metodología de estudio" width="100%">
  </picture>
</p>

## Punto de partida

El proyecto cruza cuatro áreas. Tres ya están cubiertas; la cuarta es la que se estudia:

| Área | Situación |
|---|---|
| Ciberseguridad | Cubierta por experiencia profesional (certificación CEH). |
| Nube e infraestructura (AWS, Docker, Terraform) | Cubierta por experiencia profesional. |
| Machine learning general | Cubierta por la cursada de la CEIA. |
| **Mercados, trading y validación temporal** | **Brecha principal.** Es lo que organiza el plan de estudio. |

Por eso el estudio no es un curso aparte: avanza junto a las fases y cada tema aparece cuando el proyecto lo necesita.

---

## El ciclo de cinco pasos

Cada tema nuevo pasa por este ciclo antes de darse por aprendido.

1. **Entender el concepto.** Se lee el capítulo, se ve la clase o se hace el curso. La meta es la intuición, no la fórmula.
2. **Preguntar a las fuentes.** Se cargan las fuentes en Gemini Notebook y se le hacen preguntas concretas (ver abajo).
3. **Aplicarlo.** El concepto se lleva a un notebook o script con datos reales del proyecto. Si no se puede aplicar, todavía no está claro.
4. **Explicarlo simple.** Técnica Feynman: se explica el tema con palabras simples, como para alguien que no lo conoce. Donde la explicación se traba, hay un hueco, y se vuelve al paso 1.
5. **Documentarlo.** Lo aprendido y las decisiones que generó quedan en el README de la fase.

---

## Gemini Notebook (antes NotebookLM)

Gemini Notebook es la herramienta de investigación de Google sobre fuentes propias. Hasta julio de 2026 se llamaba **NotebookLM**. Se usa porque responde a partir de los documentos cargados y cita el pasaje de donde sale cada respuesta. Eso permite volver al texto original y detectar cuando una respuesta no tiene respaldo.

### Cómo se usa en este proyecto

```mermaid
flowchart LR
    A[Un cuaderno<br/>por fase] --> B[Cargar fuentes:<br/>libros, papers,<br/>diapositivas]
    B --> C[Preguntas<br/>concretas]
    C --> D{¿La respuesta<br/>cita la fuente?}
    D -- sí --> E[Leer el pasaje<br/>citado]
    D -- no --> F[Descartar y<br/>reformular]
    F --> C
    E --> G[Aplicar en<br/>notebook]
    style A fill:#FBEAEA,stroke:#D91E2B,color:#141414
```

- **Un cuaderno por fase.** Mezclar fuentes de todas las fases diluye las respuestas.
- **Preguntas concretas, no "resume el libro".** Ejemplos:
  - "¿Por qué la validación cruzada clásica filtra información en series financieras?"
  - "¿Qué supuestos hace el criterio de Kelly y qué pasa si la probabilidad está sobreestimada?"
  - "Compara cómo Jansen y López de Prado construyen las etiquetas de entrenamiento."
- **Siempre ir al pasaje citado.** La respuesta es un mapa hacia el texto, no un reemplazo.
- **Resúmenes de audio para repasar.** Sirven para repasar un tema ya estudiado, no para aprenderlo por primera vez.
- **Guías de estudio para el paso 4.** Las preguntas que genera sirven para probar si el tema se puede explicar sin mirar.

---

## Fuentes por fase

| Fase | Libros y cursos | Otras fuentes del cuaderno |
|---|---|---|
| [1 · Fundamentos](../fases/01-fundamentos/) | Malkiel, *A Random Walk Down Wall Street* · Quantra, *Stock Market Basics* | Diapositivas de GTI sobre vigilancia tecnológica |
| [2 · Datos y EDA](../fases/02-datos-y-eda/) | Quantra, *Python for Trading: Basic* | Documentación de yfinance y pandas · descripción de VCDB |
| [3 · Features y modelado](../fases/03-features-y-modelado/) | Jansen, *Machine Learning for Algorithmic Trading* · Murphy, *Technical Analysis of the Financial Markets* (capítulos puntuales) | Papers de FinBERT y Kronos |
| [4 · Señales y validación](../fases/04-senales-y-validacion/) | López de Prado, *Advances in Financial Machine Learning* | Papers sobre Kelly y Sharpe deflactado |
| [5 · Copiloto y defensa](../fases/05-copiloto-plataforma-y-defensa/) | — | Documentación de fine-tuning de LLM open source · documentación de AWS · pautas de la CEIA para el TIF |
| [6 · Paper trading](../fases/06-paper-trading-y-producto/) | — | Documentación de paper trading de Interactive Brokers · material sobre drift de datos |

Los libros se compran en orden, cuando llega su fase: Malkiel primero, Jansen y López de Prado después.

---

## Reglas de estudio

- **Concepto antes que código.** Nunca se copia una técnica sin poder explicar qué problema resuelve.
- **Aprender en contexto.** Un tema se estudia cuando la fase lo necesita, no antes "por las dudas".
- **Recordar antes que releer.** Para repasar, primero se intenta explicar de memoria y después se revisa la fuente.
- **El repositorio es la evidencia.** Lo que no quedó en un notebook o en un README no cuenta como aprendido.
