# Especificación del MVP: robo-advisor para bancos

[← Hoja de ruta](../../docs/hoja-de-ruta-iatf.md)

Este documento describe el prototipo antes de escribir código. Todo lo que se programe sale de acá; si algo cambia, se cambia primero en este archivo.

## Objetivo

Mostrar, de punta a punta y con datos simulados, cómo un robo-advisor puede proponer un rebalanceo sobre la billetera de un cliente sin mover dinero por su cuenta. El modelo propone, un motor de reglas revisa y la persona aprueba.

## Qué incluye y qué no

| Incluye | No incluye |
|---|---|
| Perfil de riesgo con pocas preguntas | Dinero real o conexión con una billetera real |
| Señal base sobre precios sintéticos | El modelo del TIF (se reemplaza más adelante) |
| Eventos de ciberseguridad sintéticos que ajustan la señal | Datos de mercado descargados de internet |
| Propuesta de rebalanceo | Optimización de cartera con varios activos |
| Motor de reglas con mandato del usuario | Firma criptográfica real del mandato |
| Billetera simulada con asientos de doble entrada | Usuarios, login o base de datos persistente |
| API y tres pantallas simples | Diseño final del sitio |

## Flujo

1. El usuario completa el **perfil de riesgo** y queda como conservador, moderado o agresivo.
2. El sistema lee los **precios** y los **eventos de ciberseguridad** de los datos sintéticos.
3. La **señal base** da BUY, SELL o HOLD.
4. El **rebalanceo** convierte la señal y el perfil en una propuesta: cuánto mover entre efectivo y el índice.
5. El **motor de reglas** revisa la propuesta contra el mandato y responde aprobar, pedir confirmación o rechazar, con un motivo.
6. Si corresponde, el usuario **aprueba** y la **billetera** registra el movimiento.

## Componentes

### 1. Perfil de riesgo

Tres preguntas, cada una con respuestas de 1 a 3: horizonte de inversión, reacción ante una caída del 10% y experiencia previa. La suma da el perfil:

| Puntaje | Perfil | Peso objetivo en el índice |
|---|---|---|
| 3 a 4 | Conservador | 30% |
| 5 a 7 | Moderado | 50% |
| 8 a 9 | Agresivo | 70% |

### 2. Datos sintéticos

Se generan con una semilla fija para que el resultado siempre sea el mismo.

- `data/precios.csv`: `fecha, precio`. Unos 500 días hábiles de un índice simulado con tendencia, volatilidad y algunas caídas bruscas.
- `data/eventos_cyber.csv`: `fecha, severidad, descripcion`. Severidad `baja`, `media` o `alta`. Cada caída del precio viene con un evento alto: en la mitad de los casos llega 2 o 3 días hábiles antes, como aviso temprano, y en el resto el mismo día o el anterior.

### 3. Señal base

Regla simple, pensada como punto de partida y no como estrategia validada:

- Retorno de los últimos 20 días mayor a +2% → **BUY**.
- Retorno menor a −2% → **SELL**.
- En otro caso → **HOLD**.
- Si hubo un evento de severidad **alta** en los últimos 5 días, la señal baja un nivel: BUY pasa a HOLD y HOLD pasa a SELL. SELL queda igual.

Los umbrales (20 días, ±2%, 5 días) son arbitrarios. Cuando el modelo del TIF esté listo, esta función se reemplaza sin tocar el resto.

### 4. Rebalanceo

La billetera tiene dos activos: `EFECTIVO` e `INDICE`.

- **BUY:** llevar el peso del índice al objetivo del perfil, si está por debajo.
- **HOLD:** no proponer movimiento.
- **SELL:** llevar el peso del índice a la mitad del objetivo, si está por encima.

BUY nunca propone vender y SELL nunca propone comprar.

La propuesta indica el activo de origen, el de destino, el monto y la señal que la originó.

### 5. Motor de reglas

Es código determinista y no depende de la señal ni de ningún modelo. Recibe la propuesta y el **mandato** del usuario:

| Campo del mandato | Ejemplo |
|---|---|
| `activos_permitidos` | `["EFECTIVO", "INDICE"]` |
| `monto_maximo` | 5.000 por movimiento |
| `umbral_confirmacion` | 1.000; arriba de eso, pide confirmación |
| `corte_activo` | `false`; si es `true`, nada se ejecuta |

Revisa en este orden y se detiene en la primera que falla:

1. Botón de corte activo → **RECHAZAR**.
2. Activo fuera de los permitidos → **RECHAZAR**.
3. Saldo insuficiente → **RECHAZAR**.
4. Monto mayor al máximo → **RECHAZAR**.
5. Monto mayor al umbral → **PEDIR_CONFIRMACION**.
6. En otro caso → **APROBAR**.

Cada respuesta incluye el motivo en texto, para mostrarlo en pantalla.

### 6. Billetera simulada

Arranca con 10.000 en `EFECTIVO` y 0 en `INDICE`. Lleva un registro de asientos de doble entrada: cada movimiento descuenta de una cuenta y suma en otra por el mismo monto. Cada movimiento tiene un identificador único; si llega dos veces, se registra una sola vez.

### 7. API

| Método | Ruta | Qué hace |
|---|---|---|
| `POST` | `/perfil` | Recibe las respuestas y devuelve el perfil |
| `GET` | `/senal` | Devuelve la señal del día con su explicación |
| `POST` | `/propuesta` | Arma la propuesta y la pasa por el motor de reglas |
| `POST` | `/aprobar` | Ejecuta en la billetera una propuesta aprobada o confirmada |
| `GET` | `/billetera` | Muestra saldos y movimientos |
| `GET` | `/historial` | Precios, eventos y señal de cada día para el gráfico; puede sumar los días siguientes solo para mostrarlos |
| `GET` / `POST` | `/mandato` | Ver o cambiar el monto máximo, el umbral y el botón de corte |
| `POST` | `/reiniciar` | Vuelve la simulación al estado inicial |

Todas las rutas van bajo `/api`. La lógica de cada ruta vive en `src/api/servicio.py`, en Python puro: en local la expone FastAPI y en GitHub Pages la corre el navegador con Pyodide, así que las dos versiones dan el mismo resultado. Al aprobar, el motor de reglas se vuelve a correr: si el mandato cambió después de la propuesta (por ejemplo, se activó el botón de corte), la aprobación se rechaza.

### 8. Pantallas

1. **Perfil de riesgo:** las tres preguntas y el resultado.
2. **Señal explicada:** la señal, por qué salió así y si hubo un evento de ciberseguridad.
3. **Aprobación:** la propuesta, la decisión del motor de reglas con su motivo y el botón para aprobar.

El prototipo usa una estructura de producto fintech (fondo oscuro con brillo suave y retícula fina, Poppins como única tipografía, pastillas y tarjetas de borde fino) con la paleta del repositorio: rojo, rojo profundo, tinta y hueso. El rojo marca lo importante: el estado activo, los eventos de ciberseguridad y las alertas. BUY va en tinta, HOLD en línea y SELL en gris. El tema oscuro es el principal; el claro se activa según el sistema.

## Verificación

`verify.py` corre después de generar los datos y antes de la demo. Revisa que:

- los archivos tengan las columnas esperadas, sin valores vacíos y con fechas ordenadas;
- con la misma semilla, los datos salgan iguales;
- la suma de débitos sea igual a la de créditos en la billetera;
- el motor de reglas nunca apruebe algo fuera del mandato (tests con casos borde);
- un movimiento repetido no se registre dos veces.

## Estructura

```
prototipo/
├── docs/especificacion.md
├── data/                 # se genera con src/core/datos.py
├── src/
│   ├── core/             # perfil, datos, senal, rebalanceo, reglas, billetera
│   ├── api/              # FastAPI
│   └── web/              # tres pantallas en HTML
├── tests/
├── verify.py
└── requirements.txt
```

**Stack:** Python 3.11, FastAPI, pytest y HTML simple. La versión publicada usa Pyodide para correr el mismo Python en el navegador. No usa servicios externos ni descarga datos.

## Plan

| Semana | Qué se termina |
|---|---|
| Al 9 de diciembre | Esta especificación, datos sintéticos, señal, rebalanceo, motor de reglas y tests |
| Al 16 de diciembre | Billetera simulada y API |
| Al 23 de diciembre | Las tres pantallas, el README del prototipo y una demo corta |

## Herramientas

Redacción y código con Claude; la especificación está escrita para que también pueda usarse con Antigravity o Claude Code.
