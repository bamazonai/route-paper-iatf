# Hoja de ruta del curso: robo-advisor para bancos

[← Volver al inicio](../README.md)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../assets/img/hoja-de-ruta-curso-oscuro.svg">
    <img src="../assets/img/hoja-de-ruta-curso.svg" alt="Hoja de ruta del curso en ocho pasos y cuatro sprints" width="100%">
  </picture>
</p>

Versión corta de la hoja de ruta para el curso **IA aplicado a FinTech** (CEIA 25Co2026, Prof. Dr. Hernán Merlino). Parte de la línea de trabajo acordada con el profesor:

> **Robo-advisor:** levantar un sitio que se conecte con billeteras virtuales y ofrecérselo a bancos.

No es un proyecto aparte. Usa como motor el sistema de señales del TIF y le suma tres piezas nuevas: la conexión con billeteras, un sitio mínimo y una propuesta para bancos. El detalle técnico de cada fase del TIF sigue en [fases/](../fases/).

| | |
|---|---|
| **Responsable** | Byron García |
| **Método** | Iteración rápida en cuatro sprints de dos semanas (estimado) |
| **Formato** | Título, lista de pasos y una breve explicación por paso |
| **Relación con el TIF** | Reusa las fases 2 a 4 y la Fase 6 (producto) |

---

## Checklist

### Sprint 1 · Semanas 1–2

- [ ] **1. Definir el problema.**
  Escribir en un párrafo qué problema se resuelve: los bancos no tienen una forma segura de ofrecer asesoría de inversión automatizada sobre las billeteras de sus clientes. Definir quién es el cliente (el banco), quién es el usuario final y qué recibe (una señal explicada).
  **Cierre:** problema validado con el profesor.

- [ ] **2. Estudio de viabilidad.**
  Revisar dos o tres robo-advisors existentes y responder, para cada uno, las cinco preguntas de la cátedra: qué datos usan, qué volumen necesitan, qué familia de algoritmos aplican, qué habilidades requiere el equipo y qué problemas encontraron. Ubicar el diferencial: los eventos de ciberseguridad como señal.
  **Cierre:** tabla comparativa y diferencial declarado.

### Sprint 2 · Semanas 3–4

- [ ] **3. Consulta legal.**
  Antes de escribir código, verificar con un abogado qué regula ofrecer señales de inversión y conectarse a billeteras en el país objetivo. El curso trabaja con el marco argentino (BCRA, CNV y Open Finance). El sistema se posiciona como soporte a la decisión.
  **Cierre:** lista de requisitos legales y qué bloquea o no el proyecto.

- [ ] **4. Arquitectura segura.**
  Separar el plano probabilístico (el modelo y el copiloto) del plano determinista (un motor de políticas que valida límites de monto, lista blanca de destinos y un botón de corte). El usuario firma el mandato; el modelo nunca mueve valor por sí solo. Seguridad desde el diseño, no como parche.
  **Cierre:** diagrama de capas y primeras decisiones de arquitectura por escrito.

### Sprint 3 · Semanas 5–6

- [ ] **5. Motor de señales.**
  Reusar el pipeline del TIF: sentimiento con FinBERT, eventos de ciberseguridad, XGBoost y Kelly fraccional. La salida es BUY, SELL o HOLD con probabilidad calibrada. Es rebalanceo y soporte a la decisión, no trading de alta frecuencia.
  **Cierre:** señal reproducible sobre los datos de [Fase 2](../fases/02-datos-y-eda/) y [Fase 3](../fases/03-features-y-modelado/).

- [ ] **6. Conexión con billeteras.**
  Conectar una billetera en entorno de pruebas mediante APIs con consentimiento explícito y permisos acotados (OAuth 2.0 y FAPI, el esquema de Open Finance). Leer saldo y proponer un rebalanceo. Sin fondos reales.
  **Cierre:** una billetera de prueba conectada y una propuesta de rebalanceo visible.

### Sprint 4 · Semanas 7–8

- [ ] **7. Sitio web mínimo.**
  Un sitio con tres pantallas: perfil de riesgo, señal explicada por el copiloto y aprobación de la persona. Se parte de una especificación en Markdown y se genera el prototipo con Antigravity, citando las herramientas usadas.
  **Cierre:** demo corta de punta a punta.

- [ ] **8. Validación y propuesta a bancos.**
  Aplicar la validación temporal del TIF ([Fase 4](../fases/04-senales-y-validacion/)), probar el sitio con usuarios en ciclos cortos y redactar una propuesta de valor, riesgos y costo para un banco, con la revisión legal del paso 3.
  **Cierre:** documento de propuesta y backtest reproducible.

---

## Cómo se relaciona con el TIF

| Paso del curso | Qué reusa del TIF | Qué es nuevo |
|---|---|---|
| 1 y 2 | [Fase 1](../fases/01-fundamentos/): alcance y estado del arte | Foco en bancos como cliente |
| 3 | Consulta legal de la [Fase 6](../fases/06-paper-trading-y-producto/) | Marco regulatorio de billeteras y Open Finance |
| 4 | Principio de human in the loop | Motor de políticas y mandatos firmados |
| 5 | Fases [2](../fases/02-datos-y-eda/), [3](../fases/03-features-y-modelado/) y [4](../fases/04-senales-y-validacion/) | Nada: se reusa tal cual |
| 6 y 7 | Copiloto de la [Fase 5](../fases/05-copiloto-plataforma-y-defensa/) | Billetera de prueba y sitio |
| 8 | Backtest y validación purgada | Propuesta comercial para bancos |

**Fuera del alcance:** mover dinero real, trading de alta frecuencia y licencias propias. Un ciclo de decisión agéntico tarda unos segundos, y la verificación intermedia es lo que lo hace seguro; por eso el producto es de rebalanceo y no de velocidad.

---

## Riesgos principales

| Riesgo | Mitigación |
|---|---|
| Requisitos regulatorios para ofrecer señales o conectarse a billeteras. | Consulta legal en el paso 3, antes de construir. |
| El modelo propone algo fuera de los límites del usuario. | Motor de políticas determinista independiente del modelo y botón de corte. |
| Abrir un segundo frente junto al TIF y quedarse sin tiempo. | El motor de señales se reusa; billetera y sitio son mínimos y de prueba. |
| Inyección de instrucciones en datos de terceros (noticias, referencias). | Los textos externos se tratan como datos no confiables y no llegan a las herramientas de escritura. |

---

## Herramientas utilizadas

Por indicación de la cátedra, todo trabajo cita las herramientas empleadas: **Claude** (asistente de redacción y revisión), **Gemini Notebook** (estudio sobre las fuentes de la cátedra) y **Antigravity** (generación del prototipo, previsto en el paso 7).

## Base en la cursada

| Clase | Qué se toma |
|---|---|
| 1/8 | Definir el problema por escrito, estudio de viabilidad con cinco preguntas, seguridad desde el diseño y citar las herramientas. |
| 4/8 | Ciclo de decisión agéntico de unos segundos (sin alta frecuencia), guardas y límites de gasto deterministas, rebalanceo de portafolio. |
| 5/8 | Forma de la hoja de ruta (título y lista de pasos), metodología ágil y consulta legal antes de programar. Open Finance y APIs con consentimiento. |
| 6/8 | Sentimiento financiero con modelos livianos como FinBERT y método de especificación en Markdown para generar la aplicación con agentes de código. |
