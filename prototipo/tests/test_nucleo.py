from datetime import date, timedelta

import pytest

from src.core.datos import Evento, Precio, generar
from src.core.perfil import calcular_perfil
from src.core.rebalanceo import EFECTIVO, INDICE, Propuesta, proponer
from src.core.reglas import APROBAR, PEDIR_CONFIRMACION, RECHAZAR, Mandato, evaluar
from src.core.senal import calcular_senal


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
    "respuestas, nombre, peso",
    [((1, 1, 1), "conservador", 0.30), ((1, 1, 2), "conservador", 0.30), ((2, 2, 1), "moderado", 0.50),
     ((3, 2, 2), "moderado", 0.50), ((3, 3, 2), "agresivo", 0.70), ((3, 3, 3), "agresivo", 0.70)],
)
def test_perfil_por_tramos(respuestas, nombre, peso):
    p = calcular_perfil(*respuestas)
    assert (p.nombre, p.peso_objetivo) == (nombre, peso)


@pytest.mark.parametrize("malo", [0, 4, -1, "2", None])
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


# ---------- rebalanceo ----------
def test_buy_lleva_al_objetivo_del_perfil():
    perfil = calcular_perfil(2, 2, 2)  # moderado, 50%
    p = proponer(calcular_senal(serie(0.05), []), perfil, {EFECTIVO: 10_000, INDICE: 0})
    assert (p.origen, p.destino, p.monto) == (EFECTIVO, INDICE, 5_000)


def test_sell_lleva_a_la_mitad_del_objetivo():
    perfil = calcular_perfil(2, 2, 2)
    p = proponer(calcular_senal(serie(-0.05), []), perfil, {EFECTIVO: 5_000, INDICE: 5_000})
    assert (p.origen, p.destino, p.monto) == (INDICE, EFECTIVO, 2_500)


def test_sell_nunca_compra_y_buy_nunca_vende():
    conservador, agresivo = calcular_perfil(1, 1, 1), calcular_perfil(3, 3, 3)
    sell, buy = calcular_senal(serie(-0.05), []), calcular_senal(serie(0.05), [])
    assert proponer(sell, agresivo, {EFECTIVO: 10_000, INDICE: 0}) is None
    assert proponer(buy, conservador, {EFECTIVO: 2_000, INDICE: 8_000}) is None


def test_explicacion_usa_coma_decimal():
    assert "5,00%" in calcular_senal(serie(0.05), []).explicacion


def test_hold_no_propone_nada():
    perfil = calcular_perfil(2, 2, 2)
    assert proponer(calcular_senal(serie(0.0), []), perfil, {EFECTIVO: 7_000, INDICE: 3_000}) is None


# ---------- motor de reglas ----------
SALDOS = {EFECTIVO: 10_000, INDICE: 2_000}


def prop(monto, origen=EFECTIVO, destino=INDICE):
    return Propuesta(origen, destino, monto, "BUY", 0.0, 0.5)


@pytest.mark.parametrize(
    "propuesta, mandato, decision, regla",
    [
        (prop(500), Mandato(corte_activo=True), RECHAZAR, 1),
        (prop(500, destino="CRIPTO"), Mandato(), RECHAZAR, 2),
        (prop(500), Mandato(activos_permitidos=(EFECTIVO,)), RECHAZAR, 2),
        (prop(3_000, origen=INDICE, destino=EFECTIVO), Mandato(), RECHAZAR, 3),
        (prop(0), Mandato(), RECHAZAR, 3),
        (prop(-10), Mandato(), RECHAZAR, 3),
        (prop(6_000), Mandato(), RECHAZAR, 4),
        (prop(5_000), Mandato(), PEDIR_CONFIRMACION, 5),
        (prop(1_000.01), Mandato(), PEDIR_CONFIRMACION, 5),
        (prop(1_000), Mandato(), APROBAR, 6),
        (prop(10), Mandato(), APROBAR, 6),
    ],
)
def test_reglas_casos_borde(propuesta, mandato, decision, regla):
    r = evaluar(propuesta, mandato, SALDOS)
    assert (r.decision, r.regla) == (decision, regla)
    assert r.motivo


def test_corte_gana_sobre_todo_lo_demas():
    r = evaluar(prop(999_999, destino="CRIPTO"), Mandato(corte_activo=True), {})
    assert r.regla == 1


def test_nunca_aprueba_fuera_del_mandato():
    """Barrido de montos y mandatos: lo que sale APROBAR o PEDIR_CONFIRMACION siempre cumple el mandato."""
    for corte in (False, True):
        for maximo in (100, 1_000, 5_000):
            for monto in (1, 99, 100, 101, 999, 1_000, 1_001, 4_999, 5_000, 5_001, 20_000):
                mandato = Mandato(monto_maximo=maximo, umbral_confirmacion=maximo / 2, corte_activo=corte)
                r = evaluar(prop(monto), mandato, {EFECTIVO: 10_000})
                if r.decision != RECHAZAR:
                    assert not corte
                    assert monto <= maximo
                    assert monto <= 10_000
