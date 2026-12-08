# Hoja de ruta: robo-advisor para bancos

[← Volver al inicio](../README.md)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../assets/img/hoja-de-ruta-curso-oscuro.svg">
    <img src="../assets/img/hoja-de-ruta-curso.svg" alt="Hoja de ruta en ocho pasos y cuatro sprints" width="100%">
  </picture>
</p>

Hoja de ruta para el curso **IA aplicado a FinTech** (CEIA). La idea de partida es un robo-advisor que se conecte con billeteras virtuales y que pueda ofrecerse a bancos.

**Prototipo:** [prototipo/](../prototipo/), con cartera multi-activo, órdenes con comisiones, motor de reglas y backtest. Se puede probar en el navegador en https://bamazonai.github.io/route-paper-iatf/.

El proyecto se apoya en el TIF. El motor de señales sale de ahí, y lo nuevo es la conexión con billeteras, un sitio mínimo y una propuesta para bancos. El detalle de cada fase del TIF está en [fases/](../fases/).

| | |
|---|---|
| **Responsable** | Byron García |
| **Forma de trabajo** | Cuatro sprints de dos semanas (estimado), con revisión al cierre de cada uno |
| **Relación con el TIF** | Usa el motor de señales de las fases 2 a 4 y la parte de producto de la Fase 6 |

---

## Pasos

### Sprint 1 · Semanas 1–2

- [ ] **1. Definir el problema.**
  Describir qué se resuelve, para quién y qué gana el banco. La hipótesis de partida es que un banco podría ofrecer asesoría de inversión automatizada a los clientes que ya usan su billetera; hay que comprobar si eso es cierto. También hay que decidir sobre qué activos se dan las señales, porque el TIF trabaja con SPY y una billetera suele tener saldo en moneda local, fondos o cripto.
  **Entregable:** problema, usuario y activos definidos en una página.

- [ ] **2. Estudio de viabilidad.**
  Revisar dos o tres robo-advisors que ya existen y, para cada uno, anotar qué datos usan, cuánto volumen necesitan, qué tipo de algoritmos aplican, qué conocimientos pide el equipo y qué problemas tuvieron. Con eso se ve si el diferencial que propone el TIF, usar eventos de ciberseguridad como señal, tiene lugar.
  **Entregable:** tabla comparativa y diferencial justificado.

### Sprint 2 · Semanas 3–4

- [ ] **3. Consulta legal.**
  Antes de programar, confirmar con alguien del área legal qué se necesita para dar señales de inversión y para conectarse a billeteras. Como referencia se toma el marco argentino (BCRA, CNV y Open Finance). El sistema se presenta como apoyo a la decisión: la persona aprueba cada movimiento.
  **Entregable:** lista de requisitos legales, con lo que bloquea el proyecto y lo que no.

- [ ] **4. Arquitectura segura.**
  El modelo y el copiloto solo proponen. Un motor de reglas aparte revisa los límites de monto, los destinos permitidos y un botón de corte antes de ejecutar algo, y ese motor no depende del modelo. La persona firma qué permisos le da al sistema.
  **Entregable:** diagrama de capas y las primeras decisiones de arquitectura por escrito.

### Sprint 3 · Semanas 5–6

- [ ] **5. Motor de señales.**
  El pipeline completo del TIF (sentimiento con FinBERT, eventos de ciberseguridad y XGBoost) todavía está en construcción. Por eso el curso arranca con una señal base que dé BUY, SELL o HOLD, y se mide con costos de transacción. A medida que avancen las fases 3 y 4 del TIF, esa señal se reemplaza por la del modelo.
  **Entregable:** señal base reproducible, con su resultado después de costos.

- [ ] **6. Conexión con billeteras.**
  Conectar una billetera de prueba por API, con consentimiento del usuario y permisos acotados (OAuth 2.0 y FAPI, como en Open Finance). Leer el saldo y proponer un rebalanceo. No se usa dinero real.
  **Entregable:** una billetera de prueba conectada que muestra una propuesta de rebalanceo.

### Sprint 4 · Semanas 7–8

- [ ] **7. Sitio web mínimo.**
  Tres pantallas: perfil de riesgo, señal explicada por el copiloto y aprobación del usuario. El sitio se describe primero en Markdown y el prototipo se genera con Antigravity o Claude Code.
  **Entregable:** demo corta de punta a punta.

- [ ] **8. Validación y propuesta a bancos.**
  Probar el sitio con algunas personas en ciclos cortos, medir la señal con validación temporal y escribir una propuesta para un banco: qué ofrece, qué riesgos tiene y cuánto costaría. La propuesta incluye lo que salió de la consulta legal.
  **Entregable:** propuesta escrita y resultados reproducibles.

---

## Relación con el TIF

| Paso | Qué toma del TIF | Qué agrega |
|---|---|---|
| 1 y 2 | Alcance y estado del arte de la [Fase 1](../fases/01-fundamentos/) | Los bancos como cliente |
| 3 | Consulta legal prevista en la [Fase 6](../fases/06-paper-trading-y-producto/) | Regulación de billeteras y Open Finance |
| 4 | La persona decide en cada paso | Motor de reglas y permisos firmados |
| 5 | Datos y modelos de las fases [2](../fases/02-datos-y-eda/), [3](../fases/03-features-y-modelado/) y [4](../fases/04-senales-y-validacion/) | Señal base mientras el modelo se termina |
| 6 y 7 | Copiloto de la [Fase 5](../fases/05-copiloto-plataforma-y-defensa/) | Billetera de prueba y sitio |
| 8 | Validación temporal con purga | Propuesta para bancos |

**Queda afuera:** mover dinero real, operar en alta frecuencia y tramitar licencias propias. Un agente tarda unos segundos en decidir y cada propuesta pasa por controles, así que el producto sirve para rebalancear una cartera y no para competir en velocidad.

---

## Riesgos

| Riesgo | Cómo se mitiga |
|---|---|
| La regulación exige requisitos que el proyecto no puede cumplir. | La consulta legal va en el paso 3, antes de construir. |
| El modelo propone algo fuera de los límites que fijó el usuario. | El motor de reglas revisa cada propuesta y existe un botón de corte. |
| La señal del TIF no está lista a tiempo. | El curso trabaja con la señal base del paso 5. |
| No alcanza el tiempo para llevar este proyecto y el TIF a la vez. | La billetera y el sitio son mínimos y de prueba; el trabajo de fondo es el del TIF. |
| Texto de terceros (noticias, referencias de pagos) con instrucciones escondidas. | Ese texto se trata como dato y nunca llega a las herramientas que ejecutan acciones. |

---

## Herramientas

**Claude** para redactar y revisar, **Gemini Notebook** para estudiar las fuentes del curso y **Antigravity** y **Claude Code** para generar el prototipo del paso 7.
