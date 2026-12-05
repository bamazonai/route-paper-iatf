<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/img/banner-oscuro.svg">
    <img src="assets/img/banner.svg" alt="Hoja de ruta del TIF: señales de inversión con ML, NLP y eventos de ciberseguridad" width="100%">
  </picture>
</p>

<p align="center">
  <a href="#la-hoja-de-ruta">Hoja de ruta</a> ·
  <a href="#cómo-lo-vamos-a-lograr">Cómo funciona</a> ·
  <a href="#metodología-de-trabajo">Metodología</a> ·
  <a href="#dependencias-y-riesgos-principales">Riesgos</a> ·
  <a href="#skills-para-claude">Skills</a> ·
  <a href="docs/glosario.md">Glosario</a>
</p>

Hoja de ruta del Trabajo Final de la **Carrera de Especialización en Inteligencia Artificial (CEIA, FIUBA)**. El proyecto construye un sistema de soporte a la decisión que genera señales de inversión (BUY, SELL o HOLD) con datos de mercado, noticias financieras y eventos de ciberseguridad, y las valida con rigor temporal antes de que una persona las use.

| | |
|---|---|
| **Responsable** | Byron García |
| **Director del TIF** | Esp. Ing. Abraham Rodríguez |
| **Plazo** | Diciembre 2026 a agosto 2027 (estimado) |
| **Fase actual** | [Fase 2: Datos y análisis exploratorio](fases/02-datos-y-eda/) |
| **Repositorio del sistema** | [quant-trading-ai](https://github.com/bamazonai/quant-trading-ai) |

---

## Objetivo general

Desarrollar y validar un sistema que genere señales de inversión combinando machine learning, procesamiento de lenguaje natural y eventos de ciberseguridad, con tamaño de posición adaptativo (criterio de Kelly) y validación temporal rigurosa. El sistema se defiende como TIF de la CEIA.

**Alcance.** El sistema recomienda y una persona decide (*human in the loop*). La ejecución de órdenes en un broker queda fuera del TIF y se trabaja después, en la [Fase 6](fases/06-paper-trading-y-producto/).

---

## La hoja de ruta

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/img/hoja-de-ruta-oscuro.svg">
    <img src="assets/img/hoja-de-ruta.svg" alt="Hoja de ruta en seis fases" width="100%">
  </picture>
</p>

| Fase | Período | Objetivo principal | Estado |
|---|---|---|---|
| [**1 · Fundamentos del emprendimiento**](fases/01-fundamentos/) | Jun – Nov 2026 | Definir el TIF, su alcance y el estado del arte del mercado. | Completado |
| [**2 · Datos y análisis exploratorio**](fases/02-datos-y-eda/) | Dic 2026 – Ene 2027 | Montar el entorno reproducible y entender los datos de mercado, noticias y eventos cyber. | En curso |
| [**3 · Features y modelado**](fases/03-features-y-modelado/) | Feb – Mar 2027 | Construir las variables y entrenar los modelos de clasificación. | Pendiente |
| [**4 · Señales y validación temporal**](fases/04-senales-y-validacion/) | Abr – May 2027 | Convertir predicciones en señales con Kelly y validarlas sin fuga de información. | Pendiente |
| [**5 · Copiloto, plataforma y defensa**](fases/05-copiloto-plataforma-y-defensa/) | Jun – Ago 2027 | Explicar las señales con un LLM, desplegar en AWS y defender el TIF. | Pendiente |
| [**6 · Paper trading y producto**](fases/06-paper-trading-y-producto/) | Sep 2027 en adelante | Validar en mercado real sin capital y preparar el producto. | Pendiente |

Cada carpeta de fase explica qué se hace, por qué, con qué método, qué se estudia y cuál es el hito que la cierra.

Para el curso **IA aplicado a FinTech** hay una versión corta, con un robo-advisor para bancos como línea de trabajo: [docs/hoja-de-ruta-iatf.md](docs/hoja-de-ruta-iatf.md). El prototipo de ese curso está en [prototipo/](prototipo/).

---

## Cómo lo vamos a lograr

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/img/flujo-sistema-oscuro.svg">
    <img src="assets/img/flujo-sistema.svg" alt="Flujo del sistema de señales" width="100%">
  </picture>
</p>

El sistema sigue ocho pasos, de la fuente de datos a la persona que decide. Cinco principios guían cada decisión técnica:

1. **Soporte a la decisión, no un bot.** El modelo propone, un copiloto explica el porqué y una persona decide. Esto es más prudente y, además, más defendible en lo académico.
2. **Nada del futuro en el pasado.** Cada dato entra con la fecha en que se conoció. La validación es cruzada, purgada y con embargo ([López de Prado](docs/glosario.md#validación-cruzada-purgada-con-embargo)), y 2025 queda reservado como prueba hasta el final.
3. **Baselines honestos.** Todo modelo se compara contra *buy & hold* y contra Kronos, un modelo fundacional de series de velas. Si no les gana, el resultado se reporta igual.
4. **El diferencial: eventos de ciberseguridad.** Los proyectos abiertos que revisamos (World Monitor, Kronos, TradingAgents) no usan incidentes cyber como señal ni validan con rigor temporal. Ahí está el aporte.
5. **Reproducible de punta a punta.** Docker Compose para el entorno, Parquet para los datos y git para el código. El mismo pipeline corre local y después en AWS.

---

## Metodología de trabajo

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/img/metodologia-proyecto-oscuro.svg">
    <img src="assets/img/metodologia-proyecto.svg" alt="Metodología del proyecto" width="100%">
  </picture>
</p>

El proyecto combina tres marcos que se complementan:

- **CRISP-DM** ordena el trabajo con datos en seis etapas, de la comprensión del negocio al despliegue. Es un ciclo: si la evaluación no alcanza, se vuelve al planteo del problema. Cada etapa corresponde a una fase de esta hoja de ruta.
- **Sprints** ordenan la ejecución. El backlog tiene épicas e historias de usuario con criterios de aceptación, y cada sprint cierra con una revisión y una retrospectiva.
- **Vigilancia tecnológica** (materia Gestión de la Tecnología e Innovación) corre todo el tiempo: patentes, competidores, proyectos abiertos y alertas sobre el estado del arte.

El detalle está en [docs/metodologia-proyecto.md](docs/metodologia-proyecto.md).

---

## Metodología de estudio

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/img/metodologia-estudio-oscuro.svg">
    <img src="assets/img/metodologia-estudio.svg" alt="Metodología de estudio" width="100%">
  </picture>
</p>

La mayor brecha del proyecto es de dominio: mercados, mecánica de trading y validación temporal de modelos. La ciberseguridad, la nube y el machine learning general ya están cubiertos por la experiencia profesional y la cursada. Para cerrar esa brecha, cada tema nuevo pasa por un ciclo de cinco pasos, con una regla: **primero el concepto, después el código**.

El paso central es **Gemini Notebook**, antes conocido como **NotebookLM**. Google lo renombró en julio de 2026 y sigue siendo la herramienta de investigación sobre fuentes propias. En cada fase se carga un cuaderno con los libros, los papers y las diapositivas de esa etapa. Las preguntas se responden citando esas fuentes, lo que evita respuestas inventadas y permite volver al texto original.

El detalle, con las fuentes de cada fase, está en [docs/metodologia-estudio.md](docs/metodologia-estudio.md).

---

## Dependencias y riesgos principales

| Tipo | Descripción | Mitigación |
|---|---|---|
| Dependencia crítica | La Fase 3 necesita eventos de ciberseguridad con fecha y hora confiables. | Evaluar temprano VCDB y World Monitor; sin timestamps confiables, el evento no entra al modelo. |
| Dependencia académica | Las fechas de la Fase 5 dependen del calendario de la CEIA y del director. | Revisar las fechas con el director al cierre de cada fase. |
| Riesgo | Sobreajuste del backtest y fuga de información futura. | Validación purgada con embargo, 2025 reservado como prueba y Sharpe deflactado. |
| Riesgo | El LLM ya conoce eventos del período de prueba por su fecha de corte. | Usar el LLM solo para explicar señales, nunca para predecir. |
| Riesgo | Kelly sobreapuesta si la probabilidad del modelo está sobreestimada. | Kelly fraccional y medición de la calibración. |
| Riesgo | Poco tiempo disponible por el trabajo y el plan de estudio en paralelo. | La plataforma web y AWS son opcionales para el TIF; el núcleo corre local en Docker. |
| Riesgo | El costo de AWS supera el presupuesto (unos USD 70 por mes). | Desarrollo local hasta la Fase 5 y encendido programado del entorno. |
| Riesgo | Requisitos regulatorios para ofrecer señales de inversión. | Posicionarlo como soporte a la decisión y hacer una consulta legal antes de comercializar. |

---

## Skills para Claude

El repo incluye instrucciones (skills) para trabajar el TIF con Claude. Claude Code las carga solas desde `.claude/skills/`; en claude.ai se pueden subir como skills de la cuenta.

| Skill | Para qué |
|---|---|
| [`quant-mentor`](.claude/skills/quant-mentor/SKILL.md) | Modo tutor: explica mercados, ML financiero y validación temporal, con el concepto antes que el código. |
| [`tif-writing`](.claude/skills/tif-writing/SKILL.md) | Redacción y revisión de la memoria y las slides con criterio académico. |
| [`linea-grafica-tif`](.claude/skills/linea-grafica-tif/SKILL.md) | Línea gráfica del repo: tokens, tipografía, componentes y cómo crear o modificar imágenes. |

## Estructura del repositorio

```
route-paper-iatf/
├── README.md                     # esta página
├── .claude/skills/               # skills para Claude (tutor, redacción, línea gráfica)
├── fases/
│   ├── 01-fundamentos/
│   ├── 02-datos-y-eda/
│   ├── 03-features-y-modelado/
│   ├── 04-senales-y-validacion/
│   ├── 05-copiloto-plataforma-y-defensa/
│   └── 06-paper-trading-y-producto/
├── prototipo/                    # MVP del robo-advisor para el curso IA aplicado a FinTech
├── docs/
│   ├── hoja-de-ruta-iatf.md      # versión corta para el curso IA aplicado a FinTech
│   ├── metodologia-proyecto.md   # CRISP-DM, sprints y vigilancia
│   ├── metodologia-estudio.md    # ciclo de estudio y Gemini Notebook
│   └── glosario.md               # términos de mercado y validación
├── prototipo/                    # prototipo del MVP: código, tests y demo
├── assets/
│   ├── img/                      # banner y diagramas (SVG, versión clara y -oscuro)
│   └── fonts/                    # DM Serif Display e Instrument Sans (OFL)
└── tools/
    └── build_assets.py           # regenera las imágenes
```

Cada imagen tiene una versión clara y una oscura (`-oscuro.svg`); GitHub muestra la que corresponde al tema de quien lee. Para cambiar el estado de una fase o una fecha, se edita la lista `FASES` en `tools/build_assets.py` y se corre el script, que regenera las dos versiones:

```bash
pip install fonttools uharfbuzz
python tools/build_assets.py
```

---

<sub>Última actualización: noviembre 2026. Tipografías DM Serif Display e Instrument Sans, bajo SIL Open Font License.</sub>
