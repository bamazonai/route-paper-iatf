# Glosario

[← Volver al inicio](../README.md)

Términos de mercado, modelado y validación que aparecen en la hoja de ruta, en orden alfabético.

## Backtest
Simulación de la estrategia sobre datos históricos. Responde "¿qué habría pasado si hubiera seguido estas señales?". Es útil pero engañoso: un backtest bueno no garantiza resultados futuros, sobre todo si se probaron muchas variantes.

## Baseline
Punto de comparación mínimo. Acá hay dos: **buy & hold** (comprar y mantener) y **Kronos**. Si un modelo no supera a sus baselines, no aporta valor.

## Buy & hold
Comprar el activo al inicio del período y mantenerlo hasta el final. Es la estrategia más simple y, para muchos índices, difícil de superar después de costos.

## Concept drift (deriva)
Cambio en la relación entre las variables y el resultado a lo largo del tiempo. Un modelo entrenado en un régimen de mercado puede dejar de funcionar en otro. En este proyecto, 2026 se usa como ventana para medirlo.

## Costos de transacción
Comisiones, spread y deslizamiento al operar. Un backtest sin costos sobreestima el resultado, sobre todo si la estrategia opera seguido.

## Criterio de Kelly
Fórmula que indica qué fracción del capital arriesgar según la probabilidad de ganar y la relación ganancia/pérdida. Si la probabilidad está sobreestimada, lleva a arriesgar de más. Por eso se usa **Kelly fraccional**: solo una parte de lo que indica la fórmula.

## Drawdown máximo
La mayor caída desde un pico hasta un valle antes de recuperar ese pico. Mide el peor momento que habría vivido quien siguiera la estrategia.

## FinBERT
Modelo de lenguaje preentrenado para clasificar el sentimiento de textos financieros (positivo, negativo o neutral).

## Fuga de información (look-ahead bias)
Usar en el entrenamiento o la evaluación un dato que en ese momento no se conocía. Es el error más común en modelos financieros e infla los resultados.

## Human in the loop
Diseño en el que el sistema recomienda y una persona toma la decisión final.

## Kronos
Modelo fundacional de código abierto entrenado con series de velas (OHLCV). Se usa como baseline cuantitativo.

## OHLCV
Precio de apertura (*open*), máximo (*high*), mínimo (*low*), cierre (*close*) y volumen de un período. Es el formato base de los datos de mercado.

## Paper trading
Operar en un entorno real de mercado con dinero simulado. Valida el sistema con datos en vivo sin arriesgar capital.

## Ratio de Sharpe
Retorno extra por unidad de riesgo (volatilidad). Permite comparar estrategias con distinto nivel de riesgo.

## Sharpe deflactado
Corrección del ratio de Sharpe que descuenta la cantidad de variantes probadas. Si se prueban cien estrategias, alguna sale bien por azar; el Sharpe deflactado lo tiene en cuenta.

## Validación cruzada purgada con embargo
Variante de la validación cruzada para series temporales, propuesta por López de Prado. **Purgar** quita del entrenamiento las observaciones cuyo período se solapa con el de prueba. El **embargo** deja un margen de tiempo después del bloque de prueba. Las dos evitan la fuga de información.

## VCDB
VERIS Community Database: base pública de incidentes de seguridad descritos con un formato común. Es una de las fuentes candidatas para los eventos de ciberseguridad.
