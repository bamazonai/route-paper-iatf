from datetime import date

import pytest

from src.core.backtest import ESTRATEGIAS, comparar, correr
from src.core.broker import EJECUTADA, BrokerSimulado
from src.core.comisiones import FIJA, NINGUNA, PORCENTUAL, TARIFAS
from src.core.datos import ACCIONES, ACTIVOS, BONOS, BTC, ORO, generar_mercado
from src.core.perfil import EFECTIVO, calcular_perfil
from src.core.rebalanceo import COMPRA, VENTA, Orden, Propuesta, pesos_destino, proponer
from src.core.reglas import APROBAR, PEDIR_CONFIRMACION, RECHAZAR, Mandato, evaluar
from src.core.senal import senales_diarias

DIA = date(2024, 2, 5)
PRECIOS = {ACCIONES: 100.0, BONOS: 100.0, ORO: 100.0, BTC: 40_000.0}
MODERADO, AGRESIVO, CONSERVADOR = calcular_perfil(2, 2, 2), calcular_perfil(3, 3, 3), calcular_perfil(1, 1, 1)


@pytest.fixture(scope="module")
def mercado():
    return generar_mercado()


@pytest.fixture(scope="module")
def senales(mercado):
    return senales_diarias(mercado.serie(), list(mercado.eventos))


# ---------- comisiones ----------
def test_porcentual_es_el_0_1_por_ciento():
    assert PORCENTUAL.comision(10, 100) == 1.00
    assert PORCENTUAL.comision(0.01, 40_000) == 0.40


@pytest.mark.parametrize("cantidad, precio, esperado", [
    (100, 50, 1.00),        # 0,005 × 100 = 0,50 → mínimo 1,00
    (1_000, 50, 5.00),      # 0,005 × 1.000 = 5,00
    (10, 0.5, 0.05),        # mínimo 1,00 pero el tope es 1% de 5,00
    (0.01, 40_000, 1.00),   # bitcoin: mínimo por orden
])
def test_fija_respeta_minimo_y_maximo(cantidad, precio, esperado):
    assert FIJA.comision(cantidad, precio) == esperado


def test_sin_comisiones():
    assert NINGUNA.comision(1_000, 100) == 0


# ---------- rebalanceo ----------
def test_buy_desde_efectivo_arma_la_cartera_del_perfil():
    p = proponer(DIA, "BUY", MODERADO, {}, 10_000, PRECIOS, NINGUNA)
    montos = {o.activo: o.monto for o in p.ordenes}
    assert montos == {ACCIONES: 4_000, BONOS: 3_000, ORO: 1_000, BTC: 500}
    assert all(o.lado == COMPRA for o in p.ordenes)
    assert p.pesos_propuestos[EFECTIVO] == pytest.approx(0.15)


def test_sell_nunca_compra():
    # Sin activos de riesgo, SELL no tiene nada para vender.
    assert proponer(DIA, "SELL", MODERADO, {}, 10_000, PRECIOS, NINGUNA) is None
    p = proponer(DIA, "SELL", MODERADO, {ACCIONES: 50, BTC: 0.05}, 3_000, PRECIOS, NINGUNA)
    assert all(o.lado == VENTA for o in p.ordenes)
    assert {o.activo for o in p.ordenes} <= {ACCIONES, BTC}


def test_sell_baja_riesgo_a_la_mitad_del_objetivo():
    # 10.000 totales: 5.000 en acciones (50%), objetivo moderado 40% → SELL lleva a 20%.
    p = proponer(DIA, "SELL", MODERADO, {ACCIONES: 50}, 5_000, PRECIOS, NINGUNA)
    assert p.pesos_propuestos[ACCIONES] == pytest.approx(0.20)


def test_buy_no_vende_riesgo_que_esta_por_encima():
    destino = pesos_destino("BUY", MODERADO, {ACCIONES: 0.70, BONOS: 0, ORO: 0, BTC: 0, EFECTIVO: 0.30})
    assert destino[ACCIONES] == 0.70
    assert sum(destino.values()) == pytest.approx(1)
    assert all(v >= 0 for v in destino.values())


def test_hold_no_propone_nada():
    assert proponer(DIA, "HOLD", MODERADO, {}, 10_000, PRECIOS, NINGUNA) is None


def test_banda_evita_ordenes_chicas():
    # Cartera casi en el objetivo: las diferencias son menores al 2% y no se opera.
    posiciones = {ACCIONES: 40.5, BONOS: 29.5, ORO: 10, BTC: 0.0125}
    assert proponer(DIA, "BUY", MODERADO, posiciones, 1_500, PRECIOS, NINGUNA) is None


@pytest.mark.parametrize("tarifa", list(TARIFAS.values()))
def test_compras_nunca_superan_el_efectivo(tarifa):
    p = proponer(DIA, "BUY", AGRESIVO, {}, 100, PRECIOS, tarifa)
    gasto = sum(o.monto + o.comision for o in p.ordenes)
    assert gasto <= 100


# ---------- motor de reglas ----------
def prop(*ordenes):
    return Propuesta(DIA, "BUY", tuple(ordenes), {}, {})


def compra(activo, monto, comision=0.0):
    return Orden(activo, COMPRA, monto / PRECIOS[activo], PRECIOS[activo], monto, comision)


def venta(activo, cantidad):
    return Orden(activo, VENTA, cantidad, PRECIOS[activo], cantidad * PRECIOS[activo], 0.0)


@pytest.mark.parametrize("propuesta, mandato, posiciones, efectivo, decision, regla", [
    (prop(compra(ACCIONES, 500)), Mandato(corte_activo=True), {}, 10_000, RECHAZAR, 1),
    (prop(compra(BTC, 500)), Mandato(activos_permitidos=(EFECTIVO, ACCIONES)), {}, 10_000, RECHAZAR, 2),
    (prop(venta(ACCIONES, 10)), Mandato(), {ACCIONES: 5}, 10_000, RECHAZAR, 3),
    (prop(compra(ACCIONES, 900, 2)), Mandato(), {}, 900, RECHAZAR, 3),
    (prop(), Mandato(), {}, 10_000, RECHAZAR, 3),
    (prop(compra(ACCIONES, 6_000)), Mandato(), {}, 10_000, RECHAZAR, 4),
    (prop(compra(ACCIONES, 600), compra(BONOS, 600)), Mandato(), {}, 10_000, PEDIR_CONFIRMACION, 5),
    (prop(compra(ACCIONES, 5_000)), Mandato(), {}, 10_000, PEDIR_CONFIRMACION, 5),
    (prop(compra(ACCIONES, 1_000)), Mandato(), {}, 10_000, APROBAR, 6),
    (prop(venta(ACCIONES, 5), compra(BONOS, 400)), Mandato(), {ACCIONES: 5}, 0, APROBAR, 6),
])
def test_reglas_casos_borde(propuesta, mandato, posiciones, efectivo, decision, regla):
    r = evaluar(propuesta, mandato, posiciones, efectivo)
    assert (r.decision, r.regla) == (decision, regla)
    assert r.motivo


def test_corte_gana_sobre_todo_lo_demas():
    r = evaluar(prop(compra(BTC, 999_999)), Mandato(corte_activo=True, activos_permitidos=()), {}, 0)
    assert r.regla == 1


def test_nunca_aprueba_fuera_del_mandato():
    for corte in (False, True):
        for maximo in (100, 1_000, 5_000):
            for monto in (1, 99, 100, 101, 999, 1_000, 1_001, 4_999, 5_000, 5_001, 20_000):
                mandato = Mandato(monto_maximo=maximo, umbral_confirmacion=maximo / 2, corte_activo=corte)
                r = evaluar(prop(compra(ACCIONES, monto)), mandato, {}, 10_000)
                if r.decision != RECHAZAR:
                    assert not corte and monto <= maximo and monto <= 10_000


# ---------- bróker simulado ----------
def ejecutar_todo(b, p, prefijo="o"):
    for i, o in enumerate(p.ordenes):
        b.ejecutar(f"{prefijo}-{i}", o, p.fecha)


def test_deposito_y_cuadre():
    b = BrokerSimulado.con_deposito(10_000)
    assert b.efectivo() == 10_000 and b.cuadra()
    assert all(c == 0 for c in b.posiciones().values())


def test_compra_venta_y_resultado_realizado():
    b = BrokerSimulado.con_deposito(10_000)
    b.ejecutar("c", Orden(ACCIONES, COMPRA, 10, 100, 1_000, 1), date(2024, 1, 2))
    b.ejecutar("v", Orden(ACCIONES, VENTA, 4, 120, 480, 1), date(2024, 1, 3))
    assert b.posiciones()[ACCIONES] == 6
    assert b.resultado_realizado() == 80        # 4 × (120 − 100)
    assert b.comisiones_pagadas() == 2
    assert b.efectivo() == 10_000 - 1_000 - 1 + 480 - 1
    assert b.cuadra()
    c = b.cartera({ACCIONES: 110, BONOS: 100, ORO: 100, BTC: 1})
    assert c["posiciones"][0]["resultado"] == 60  # 6 × (110 − 100)


def test_orden_repetida_no_se_ejecuta_dos_veces():
    b = BrokerSimulado.con_deposito()
    o = Orden(ACCIONES, COMPRA, 10, 100, 1_000, 1)
    assert b.ejecutar("x", o, DIA)
    assert not b.ejecutar("x", o, DIA)
    assert b.posiciones()[ACCIONES] == 10 and len(b.ordenes) == 1


@pytest.mark.parametrize("orden", [
    Orden(ACCIONES, COMPRA, 200, 100, 20_000, 0),     # sin efectivo
    Orden(ACCIONES, VENTA, 1, 100, 100, 0),           # sin posición
    Orden("CRIPTO", COMPRA, 1, 100, 100, 0),          # activo inexistente
])
def test_ordenes_invalidas(orden):
    b = BrokerSimulado.con_deposito()
    with pytest.raises(ValueError):
        b.ejecutar("x", orden, DIA)
    assert b.cuadra() and b.efectivo() == 10_000


def test_no_se_opera_en_el_pasado():
    b = BrokerSimulado.con_deposito()
    b.ejecutar("a", Orden(ACCIONES, COMPRA, 1, 100, 100, 0), date(2024, 3, 1))
    with pytest.raises(ValueError):
        b.ejecutar("b", Orden(ACCIONES, COMPRA, 1, 100, 100, 0), date(2024, 2, 1))


def test_flujo_real_cuadra_y_registra_estados(mercado):
    b = BrokerSimulado.con_deposito()
    for fecha, senal in ((date(2024, 2, 5), "BUY"), (date(2025, 5, 27), "SELL"), (date(2025, 6, 20), "BUY")):
        p = proponer(fecha, senal, MODERADO, b.posiciones(), b.efectivo(), mercado.precios_del_dia(fecha), FIJA)
        if p:
            ejecutar_todo(b, p, fecha.isoformat())
    assert b.cuadra()
    assert all(r.estado == EJECUTADA for r in b.ordenes)
    c = b.cartera(mercado.precios_del_dia(date(2025, 6, 20)))
    assert c["total"] == pytest.approx(c["efectivo"] + sum(f["valor"] for f in c["posiciones"]), abs=0.02)


# ---------- backtest ----------
def test_backtest_tiene_las_tres_estrategias(mercado, senales):
    r = comparar(mercado, senales, MODERADO, PORCENTUAL)
    assert set(r) == set(ESTRATEGIAS)
    for res in r.values():
        assert len(res.valores) == len(senales)
        assert res.metricas.maxima_caida <= 0


def test_mantener_sin_comisiones_vale_las_cantidades_iniciales(mercado, senales):
    r = correr(mercado, senales, MODERADO, NINGUNA, "mantener")
    primera = r.fechas[0]
    b = BrokerSimulado.con_deposito()
    p = proponer(primera, "BUY", MODERADO, {}, 10_000, mercado.precios_del_dia(primera), NINGUNA)
    ejecutar_todo(b, p)
    for f, v in zip(r.fechas[::40], r.valores[::40]):
        assert v == pytest.approx(b.cartera(mercado.precios_del_dia(f))["total"], abs=0.02)


@pytest.mark.parametrize("perfil", [CONSERVADOR, MODERADO, AGRESIVO])
@pytest.mark.parametrize("tarifa", [PORCENTUAL, FIJA])
def test_con_comisiones_nunca_se_termina_con_mas(mercado, senales, perfil, tarifa):
    con = comparar(mercado, senales, perfil, tarifa)
    sin = comparar(mercado, senales, perfil, NINGUNA)
    for e in ESTRATEGIAS:
        assert con[e].metricas.valor_final <= sin[e].metricas.valor_final
        assert con[e].metricas.comisiones > 0


def test_backtest_es_reproducible(mercado, senales):
    assert correr(mercado, senales, AGRESIVO, FIJA, "senal") == correr(mercado, senales, AGRESIVO, FIJA, "senal")
