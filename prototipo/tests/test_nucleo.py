from datetime import date, timedelta

import pytest

from src.core.datos import ACCIONES, ACTIVOS, BTC, ORO, Evento, Precio, generar, generar_mercado
from src.core.perfil import EFECTIVO, calcular_perfil
from src.core.senal import calcular_senal, senales_diarias


# ---------- helpers ----------
def serie(retorno_total: float, dias: int = 21) -> list[Precio]:
    """Precios planos salvo el último, que mueve el retorno pedido respecto de hace 20 días."""
    inicio = date(2025, 1, 1)
    precios = [Precio(inicio + timedelta(days=i), 100.0) for i in range(dias)]
    precios[-1] = Precio(precios[-1].fecha, 100.0 * (1 + retorno_total))
    return precios


def alto(fecha: date) -> Evento:
    return Evento(fecha, "alta", "Ataque de prueba")


# ---------- perfil ----------
@pytest.mark.parametrize(
    "respuestas, nombre, acciones, btc",
    [((1, 1, 1), "conservador", 0.20, 0.0), ((1, 1, 2), "conservador", 0.20, 0.0), ((2, 2, 1), "moderado", 0.40, 0.05),
     ((3, 2, 2), "moderado", 0.40, 0.05), ((3, 3, 2), "agresivo", 0.60, 0.15), ((3, 3, 3), "agresivo", 0.60, 0.15)],
)
def test_perfil_por_tramos(respuestas, nombre, acciones, btc):
    p = calcular_perfil(*respuestas)
    assert (p.nombre, p.pesos[ACCIONES], p.pesos[BTC]) == (nombre, acciones, btc)


@pytest.mark.parametrize("respuestas", [(1, 1, 1), (2, 2, 2), (3, 3, 3)])
def test_pesos_del_perfil_suman_uno(respuestas):
    p = calcular_perfil(*respuestas)
    assert set(p.pesos) == {*ACTIVOS, EFECTIVO}
    assert abs(sum(p.pesos.values()) - 1) < 1e-9


@pytest.mark.parametrize("malo", [0, 4, -1, "2", None, True])
def test_perfil_rechaza_respuestas_invalidas(malo):
    with pytest.raises(ValueError):
        calcular_perfil(malo, 2, 2)


# ---------- datos ----------
def test_datos_reproducibles_con_la_misma_semilla():
    assert generar(7) == generar(7)
    assert generar(7) != generar(8)


def test_cada_caida_tiene_un_evento_alto_hasta_3_dias_antes():
    precios, eventos = generar()
    altos = {e.fecha for e in eventos if e.severidad == "alta"}
    caidas = [i for i in range(1, len(precios)) if precios[i].precio / precios[i - 1].precio - 1 <= -0.05]
    assert len(caidas) == 4
    for i in caidas:
        assert any(precios[i - k].fecha in altos for k in range(4))


def test_algunos_eventos_llegan_antes_de_la_caida():
    precios, eventos = generar()
    altos = {e.fecha for e in eventos if e.severidad == "alta"}
    caidas = [i for i in range(1, len(precios)) if precios[i].precio / precios[i - 1].precio - 1 <= -0.05]
    tempranos = [i for i in caidas if any(precios[i - k].fecha in altos for k in (2, 3))]
    assert len(tempranos) == 2


# ---------- señal ----------
@pytest.mark.parametrize("retorno, esperado", [(0.05, "BUY"), (-0.05, "SELL"), (0.01, "HOLD"), (0.02, "HOLD"), (-0.02, "HOLD")])
def test_senal_por_umbral(retorno, esperado):
    assert calcular_senal(serie(retorno), []).tipo == esperado


@pytest.mark.parametrize("retorno, esperado", [(0.05, "HOLD"), (0.0, "SELL"), (-0.05, "SELL")])
def test_evento_alto_baja_la_senal_un_nivel(retorno, esperado):
    precios = serie(retorno)
    s = calcular_senal(precios, [alto(precios[-2].fecha)])
    assert s.tipo == esperado
    assert s.evento is not None
    assert "ciberseguridad" in s.explicacion


def test_evento_viejo_o_no_alto_no_cambia_la_senal():
    precios = serie(0.05)
    viejo = alto(precios[-10].fecha)
    medio = Evento(precios[-1].fecha, "media", "Phishing")
    assert calcular_senal(precios, [viejo, medio]).tipo == "BUY"


def test_senal_no_mira_el_futuro():
    precios = serie(0.05, dias=30)
    corte = precios[20].fecha
    futuro = alto(precios[25].fecha)
    s = calcular_senal(precios, [futuro], fecha=corte)
    assert s.fecha == corte and s.evento is None


def test_senal_pide_historia_suficiente():
    with pytest.raises(ValueError):
        calcular_senal(serie(0.05, dias=20), [])


def test_senales_diarias_coinciden_con_el_calculo_de_cada_dia():
    precios, eventos = generar()
    todas = senales_diarias(precios, eventos)
    assert len(todas) == len(precios) - 21
    for p in precios[21::50]:
        assert todas[p.fecha] == calcular_senal(precios, eventos, p.fecha)


# ---------- mercado ----------
def test_mercado_tiene_los_cuatro_activos_alineados():
    m = generar_mercado()
    assert set(m.precios) == set(ACTIVOS)
    assert all(len(serie) == len(m.fechas) for serie in m.precios.values())
    assert all(p > 0 for serie in m.precios.values() for p in serie)


def test_acciones_y_eventos_son_los_de_la_version_1():
    m = generar_mercado()
    precios, eventos = generar()
    assert [p.precio for p in precios] == list(m.precios[ACCIONES])
    assert precios[0].precio == 100.0 and precios[-1].precio == 98.96   # valores de la versión 1
    assert len(eventos) == 20


def test_en_las_caidas_el_oro_sube_y_bitcoin_baja():
    m = generar_mercado()
    acc = m.precios[ACCIONES]
    caidas = [i for i in range(1, len(acc)) if acc[i] / acc[i - 1] - 1 <= -0.05]
    oro_sube = sum(m.precios[ORO][i] > m.precios[ORO][i - 1] for i in caidas)
    btc_baja = sum(m.precios[BTC][i] < m.precios[BTC][i - 1] for i in caidas)
    assert oro_sube >= 3 and btc_baja >= 3
