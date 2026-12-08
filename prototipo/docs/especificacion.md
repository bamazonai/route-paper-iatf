# Especificación del MVP: robo-advisor para bancos

[← Hoja de ruta](../../docs/hoja-de-ruta-iatf.md)

Este documento describe el prototipo antes de escribir código. Todo lo que se programe sale de acá; si algo cambia, se cambia primero en este archivo.

**Versión 2.** Suma una cartera con varios activos, órdenes con comisiones y un backtest con costos. La referencia son plataformas que un banco ya conoce: el *Portfolio* y el *PortfolioAnalyst* de Interactive Brokers (IBKR) y el mercado spot de Binance. Todo sigue siendo simulado.

## Objetivo

Mostrar, de punta a punta y con datos simulados, cómo un robo-advisor puede proponer un rebalanceo sobre la cartera de un cliente sin mover dinero por su cuenta. El modelo propone, un motor de reglas revisa y la persona aprueba. Además, medir qué le pasa a esa estrategia cuando se descuentan las comisiones.

## Qué incluye y qué no

| Incluye | No incluye |
|---|---|
| Perfil de riesgo con pocas preguntas | Dinero real o conexión con un bróker o una billetera real |
| Cuatro activos sintéticos: acciones, bonos, oro y bitcoin | Datos de mercado descargados de internet |
| Señal base sobre el índice de acciones, ajustada por eventos de ciberseguridad | El modelo del TIF (se reemplaza más adelante) |
| Órdenes de compra y venta con comisión y estado | Tipos de orden avanzados (límite, stop) o libro de órdenes |
| Motor de reglas con mandato del usuario | Firma criptográfica real del mandato |
| Bróker simulado con posiciones, valor de mercado y asientos de doble entrada | Usuarios, login o base de datos persistente |
| Backtest con costos frente a comprar y mantener | Optimización de cartera o validación estadística de la estrategia |
| API y cinco pantallas | Diseño final del sitio |

## Flujo

1. El usuario completa el **perfil de riesgo**: conservador, moderado o agresivo, con un peso objetivo por activo.
2. El sistema lee los **precios** de los cuatro activos y los **eventos de ciberseguridad**.
3. La **señal base** da BUY, SELL o HOLD a partir del índice de acciones.
4. El **rebalanceo** convierte la señal, el perfil y la cartera actual en una lista de **órdenes**, cada una con su comisión.
5. El **motor de reglas** revisa las órdenes contra el mandato y responde aprobar, pedir confirmación o rechazar, con un motivo.
6. Si corresponde, el usuario **aprueba** y el **bróker simulado** ejecuta las órdenes al precio del día.
7. El **backtest** repite la estrategia día por día sobre toda la serie y la compara con comprar y mantener.

## Componentes

### 1. Perfil de riesgo

Tres preguntas, cada una con respuestas de 1 a 3: horizonte de inversión, reacción ante una caída del 10% y experiencia previa. La suma define el perfil y su cartera objetivo:

| Puntaje | Perfil | Acciones | Bonos | Oro | Bitcoin | Efectivo |
|---|---|---|---|---|---|---|
| 3 a 4 | Conservador | 20% | 50% | 15% | 0% | 15% |
| 5 a 7 | Moderado | 40% | 30% | 10% | 5% | 15% |
| 8 a 9 | Agresivo | 60% | 10% | 10% | 15% | 5% |

Acciones y bitcoin son los **activos de riesgo**; bonos y oro, los **defensivos**. Los pesos son ilustrativos.

### 2. Datos sintéticos

Se generan con una semilla fija para que el resultado siempre sea el mismo.

- `data/precios.csv`: `fecha, ACCIONES, BONOS, ORO, BTC`. Unos 500 días hábiles.
  - **Acciones:** índice con tendencia, volatilidad y cuatro caídas bruscas. Es la serie de la versión 1, sin cambios.
  - **Bonos:** poca volatilidad; suben un poco los días de caída de las acciones.
  - **Oro:** volatilidad media; sube los días de caída, como refugio.
  - **Bitcoin:** mucha volatilidad; cae fuerte los días de caída y también ante eventos de ciberseguridad graves.
- `data/eventos_cyber.csv`: `fecha, severidad, descripcion`. Severidad `baja`, `media` o `alta`. Cada caída de las acciones viene con un evento alto: en la mitad de los casos llega 2 o 3 días hábiles antes, como aviso temprano, y en el resto el mismo día o el anterior.

Los datos se armaron para que el mecanismo se vea. Cualquier resultado sobre ellos es ilustrativo y no es evidencia de que la estrategia funcione con datos reales.

### 3. Señal base

Regla simple sobre el índice de acciones, pensada como punto de partida y no como estrategia validada:

- Retorno de los últimos 20 días mayor a +2% → **BUY**.
- Retorno menor a −2% → **SELL**.
- En otro caso → **HOLD**.
- Si hubo un evento de severidad **alta** en los últimos 5 días, la señal baja un nivel: BUY pasa a HOLD y HOLD pasa a SELL. SELL queda igual.

Los umbrales (20 días, ±2%, 5 días) son arbitrarios. Cuando el modelo del TIF esté listo, esta función se reemplaza sin tocar el resto.

### 4. Rebalanceo y órdenes

A partir de la señal, el perfil y la cartera actual (valuada al precio del día), se calcula un peso destino por activo:

- **BUY:** los activos de riesgo suben hasta su peso objetivo (si ya están por encima, no se venden); los defensivos van a su peso objetivo; el efectivo es lo que sobra.
- **SELL:** los activos de riesgo bajan a la mitad de su peso objetivo (si ya están por debajo, no se compran); el resto queda en efectivo. SELL nunca propone comprar.
- **HOLD:** no se propone nada.

Para no pagar comisiones por diferencias chicas, solo se genera una orden cuando la diferencia supera el 2% del valor total de la cartera (**banda de tolerancia**), salvo que haya que vender una posición completa.

Cada **orden** tiene activo, lado (compra o venta), cantidad, precio, monto y comisión. Las ventas van primero, porque liberan el efectivo para las compras. Si el efectivo no alcanza para las compras más sus comisiones, las compras se achican en la misma proporción.

### 5. Comisiones

Dos tarifarios de referencia, verificados en diciembre de 2026, y uno sin costo para comparar:

| Tarifario | Cálculo | Referencia |
|---|---|---|
| Porcentual | 0,10% del monto de cada orden | Spot de Binance, usuario regular |
| Fija por unidad | 0,005 por unidad; mínimo 1,00 y máximo 1% del monto por orden | IBKR Pro, tarifa fija para acciones de EE. UU. |
| Sin comisiones | 0 | Solo para comparar en el backtest |

### 6. Motor de reglas

Es código determinista y no depende de la señal ni de ningún modelo. Recibe la propuesta completa (todas sus órdenes) y el **mandato** del usuario:

| Campo del mandato | Valor inicial |
|---|---|
| `activos_permitidos` | `EFECTIVO`, `ACCIONES`, `BONOS`, `ORO`, `BTC` |
| `monto_maximo` | 5.000 por orden |
| `umbral_confirmacion` | 1.000 en total; arriba de eso, pide confirmación |
| `corte_activo` | `false`; si es `true`, nada se ejecuta |

Revisa en este orden y se detiene en la primera que falla:

1. Botón de corte activo → **RECHAZAR**.
2. Alguna orden sobre un activo fuera de los permitidos → **RECHAZAR**.
3. Saldo insuficiente: una venta mayor a la posición, o compras más comisiones mayores al efectivo disponible → **RECHAZAR**.
4. Alguna orden mayor al monto máximo → **RECHAZAR**.
5. Monto total operado mayor al umbral → **PEDIR_CONFIRMACION**.
6. En otro caso → **APROBAR**.

Cada respuesta incluye el motivo en texto, para mostrarlo en pantalla.

### 7. Bróker simulado

Reemplaza a la billetera de la versión 1. Arranca con 10.000 en efectivo y sin posiciones.

- **Posiciones:** por activo, la cantidad y el costo promedio. Se valúan al precio del día elegido, con su ganancia o pérdida no realizada.
- **Ejecución:** una propuesta aprobada se ejecuta completa, al precio de cierre del día, en el orden ventas y después compras. No se puede ejecutar en una fecha anterior a la última operación.
- **Asientos de doble entrada:** una compra pasa dinero de `EFECTIVO` a la cuenta del activo; una venta lo devuelve y registra la ganancia o pérdida realizada en `RESULTADO_REALIZADO`; cada comisión va a `COMISIONES`. El debe siempre es igual al haber.
- **Idempotencia:** cada orden tiene un identificador único; si llega dos veces, se ejecuta una sola vez.
- **Historial de órdenes:** cada orden queda con su estado: `EJECUTADA` o `RECHAZADA`, con el motivo.

El bróker simulado sigue una interfaz (`Broker`) con las operaciones que tendría un conector real: ver efectivo y posiciones, y ejecutar una orden. Conectar la cuenta paper de IBKR o el testnet de Binance sería escribir otra clase con la misma interfaz; queda fuera de este prototipo.

### 8. Backtest

Repite la estrategia día por día, desde el primer día con señal hasta el final de la serie, con 10.000 iniciales invertidos según el perfil. Compara tres estrategias:

| Estrategia | Qué hace |
|---|---|
| Señal con eventos cyber | La señal completa del componente 3 |
| Señal solo precio | La misma regla, sin el ajuste por eventos |
| Comprar y mantener | Se queda con la cartera inicial y no opera |

En el backtest todas las propuestas se ejecutan: no se simulan el mandato ni la aprobación de la persona. Para cada estrategia se reporta la curva de valor y estas métricas: retorno total, retorno anualizado, volatilidad anualizada, Sharpe (con tasa libre de riesgo cero, anualizado con 252 días), máxima caída, comisiones pagadas y cantidad de órdenes.

El resultado es ilustrativo: los datos se armaron para que algunos eventos lleguen antes de una caída, así que la estrategia con eventos tiene ventaja por construcción. El backtest muestra cómo funciona el mecanismo y cuánto pesan las comisiones, no que la estrategia funcione en la realidad. Una validación seria (datos reales, validación temporal con purga y Sharpe deflactado) corresponde a las fases 3 y 4 del TIF.

### 9. API

| Método | Ruta | Qué hace |
|---|---|---|
| `GET` | `/preguntas` | Devuelve las preguntas del perfil |
| `GET` / `POST` | `/perfil` | Ver el perfil o recibir las respuestas y devolver el perfil con sus pesos |
| `GET` | `/fechas` | Días con señal disponibles |
| `GET` | `/senal` | Señal del día con su explicación |
| `GET` | `/historial` | Precios del índice, eventos y señal de cada día para el gráfico; puede sumar los días siguientes solo para mostrarlos |
| `GET` / `POST` | `/mandato` | Ver o cambiar el monto máximo, el umbral y el botón de corte |
| `GET` / `POST` | `/tarifa` | Ver los tarifarios o elegir uno |
| `POST` | `/propuesta` | Arma las órdenes del día y las pasa por el motor de reglas |
| `POST` | `/aprobar` | Ejecuta en el bróker una propuesta aprobada o confirmada |
| `GET` | `/cartera` | Posiciones valuadas al día pedido, historial de órdenes y asientos |
| `GET` | `/backtest` | Curvas y métricas de las tres estrategias para un perfil y un tarifario |
| `POST` | `/reiniciar` | Vuelve la simulación al estado inicial |

Todas las rutas van bajo `/api`. La lógica de cada ruta vive en `src/api/servicio.py`, en Python puro: en local la expone FastAPI y en GitHub Pages la corre el navegador con Pyodide, así que las dos versiones dan el mismo resultado. Al aprobar, el motor de reglas se vuelve a correr: si el mandato cambió después de la propuesta (por ejemplo, se activó el botón de corte), la aprobación se rechaza.

### 10. Pantallas

1. **Perfil de riesgo:** las tres preguntas, el perfil y su cartera objetivo por activo.
2. **Señal explicada:** la señal, por qué salió así, si hubo un evento de ciberseguridad y el gráfico del índice.
3. **Órdenes:** las órdenes propuestas con su comisión, la decisión del motor de reglas, el mandato y el tarifario.
4. **Cartera:** valor total, ganancia o pérdida, posiciones al estilo del *Portfolio* de IBKR, historial de órdenes y asientos.
5. **Backtest:** las tres curvas y la tabla de métricas, con el aviso de que el resultado es ilustrativo.

El prototipo usa una estructura de producto fintech (fondo oscuro con brillo suave y retícula fina, Poppins como única tipografía, pastillas y tarjetas de borde fino) con la paleta del repositorio: rojo, rojo profundo, tinta y hueso. El rojo marca lo importante: el estado activo, los eventos de ciberseguridad, las alertas y, en el backtest, la estrategia con eventos. BUY va en tinta, HOLD en línea y SELL en gris. Los activos se distinguen con tonos de tinta, sin colores nuevos. El tema oscuro es el principal; el claro se activa según el sistema.

## Verificación

`verify.py` corre después de generar los datos y antes de la demo. Revisa que:

- los archivos tengan las columnas esperadas, sin valores vacíos y con fechas ordenadas;
- con la misma semilla, los datos salgan iguales;
- la serie de acciones sea la misma de la versión 1;
- el debe sea igual al haber en el bróker, después de cualquier secuencia de órdenes;
- el motor de reglas nunca apruebe algo fuera del mandato (tests con casos borde);
- una orden repetida no se ejecute dos veces;
- las comisiones respeten los mínimos y máximos de cada tarifario;
- en el backtest, comprar y mantener sin comisiones valga exactamente las cantidades iniciales por el precio de cada día;
- con comisiones, ninguna estrategia termine con más valor que la misma estrategia sin comisiones.

## Estructura

```
prototipo/
├── docs/especificacion.md
├── data/                 # se genera con src/core/datos.py
├── src/
│   ├── core/             # perfil, datos, senal, comisiones, rebalanceo, reglas, broker, backtest
│   ├── api/              # servicio.py (lógica) y app.py (FastAPI)
│   └── web/              # cinco pantallas en HTML
├── tests/
├── verify.py
├── demo.py
└── build_site.py         # versión estática para GitHub Pages
```

**Stack:** Python 3.11, FastAPI, pytest y HTML simple. La versión publicada usa Pyodide para correr el mismo Python en el navegador. No usa servicios externos ni descarga datos.

## Plan

| Fecha | Qué se termina |
|---|---|
| 9 de diciembre | Versión 1 publicada: perfil, señal, motor de reglas, billetera y tres pantallas |
| 18 de diciembre (estimado) | Versión 2: cartera multi-activo, órdenes con comisiones, bróker simulado y backtest |
| 23 de diciembre | Entrega: README del prototipo y una demo corta |

## Herramientas

Redacción y código con Claude; la especificación está escrita para que también pueda usarse con Antigravity o Claude Code.
