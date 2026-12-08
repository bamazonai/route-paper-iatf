import json

import pytest
from fastapi.testclient import TestClient

from src.api import app as modulo
from src.api import servicio
from src.core.datos import ACCIONES, BTC


@pytest.fixture
def cliente():
    c = TestClient(modulo.app)
    c.post("/api/reiniciar")
    return c


def test_pantalla_y_fuentes(cliente):
    assert cliente.get("/").status_code == 200
    assert cliente.get("/fonts/Poppins-Regular.woff2").status_code == 200


def test_perfil_con_pesos(cliente):
    r = cliente.post("/api/perfil", json={"horizonte": 3, "caida": 3, "experiencia": 3}).json()
    assert r["nombre"] == "agresivo" and r["pesos"][BTC] == 0.15
    assert cliente.post("/api/perfil", json={"horizonte": 4, "caida": 1, "experiencia": 1}).status_code == 422


def test_senal_con_evento(cliente):
    r = cliente.get("/api/senal", params={"fecha": "2025-05-28"}).json()
    assert (r["tipo_sin_ajuste"], r["tipo"]) == ("BUY", "HOLD")


@pytest.mark.parametrize("fecha", ["2030-01-01", "2024-01-03", "2024-02-03", "no-es-fecha"])
def test_fechas_invalidas(cliente, fecha):
    assert cliente.get("/api/senal", params={"fecha": fecha}).status_code == 422


def test_historial(cliente):
    r = cliente.get("/api/historial", params={"fecha": "2025-06-10", "dias": 60, "despues": 5}).json()
    assert len(r["puntos"]) == 60 and len(r["despues"]) == 5


def test_tarifas(cliente):
    r = cliente.get("/api/tarifa").json()
    assert r["actual"] == "porcentual" and {o["clave"] for o in r["opciones"]} == {"porcentual", "fija"}
    assert cliente.post("/api/tarifa", json={"clave": "fija"}).json()["actual"] == "fija"
    assert cliente.post("/api/tarifa", json={"clave": "ninguna"}).status_code == 422
    assert cliente.post("/api/tarifa", json={"clave": "otra"}).status_code == 422


def test_flujo_completo_pide_confirmacion_y_ejecuta(cliente):
    r = cliente.post("/api/propuesta", json={"fecha": "2024-02-05"}).json()
    assert len(r["ordenes"]) == 4
    assert r["resultado"]["decision"] == "PEDIR_CONFIRMACION"
    assert r["comisiones"] == pytest.approx(r["monto_total"] * 0.001, abs=0.02)

    a = cliente.post("/api/aprobar", json={"id": r["id"]}).json()
    assert a["registrado"] and a["cartera"]["cuadra"]
    assert {p["activo"] for p in a["cartera"]["posiciones"]} == {ACCIONES, "BONOS", "ORO", BTC}
    assert all(o["estado"] == "EJECUTADA" for o in a["cartera"]["ordenes"])

    # Aprobar dos veces no duplica las órdenes.
    assert not cliente.post("/api/aprobar", json={"id": r["id"]}).json()["registrado"]
    assert len(cliente.get("/api/cartera").json()["ordenes"]) == 4


def test_cartera_se_revaloriza_con_la_fecha(cliente):
    r = cliente.post("/api/propuesta", json={"fecha": "2024-02-05"}).json()
    cliente.post("/api/aprobar", json={"id": r["id"]})
    antes = cliente.get("/api/cartera", params={"fecha": "2024-02-05"}).json()
    despues = cliente.get("/api/cartera", params={"fecha": "2025-05-28"}).json()
    assert antes["total"] != despues["total"]
    assert despues["resultado_no_realizado"] == pytest.approx(
        sum(p["valor"] - p["costo"] for p in despues["posiciones"]), abs=0.05)


def test_rechazo_queda_registrado_y_no_ejecuta(cliente):
    cliente.post("/api/perfil", json={"horizonte": 3, "caida": 3, "experiencia": 3})
    r = cliente.post("/api/propuesta", json={"fecha": "2024-02-05"}).json()
    assert r["resultado"]["decision"] == "RECHAZAR" and r["resultado"]["regla"] == 4
    assert cliente.post("/api/aprobar", json={"id": r["id"]}).status_code == 409
    c = cliente.get("/api/cartera").json()
    assert c["posiciones"] == [] and c["efectivo"] == 10_000
    assert c["ordenes"] and all(o["estado"] == "RECHAZADA" for o in c["ordenes"])


def test_corte_activado_despues_de_proponer_bloquea(cliente):
    r = cliente.post("/api/propuesta", json={"fecha": "2024-02-05"}).json()
    cliente.post("/api/mandato", json={"corte_activo": True})
    assert cliente.post("/api/aprobar", json={"id": r["id"]}).status_code == 409
    assert cliente.get("/api/cartera").json()["posiciones"] == []


def test_no_se_opera_antes_de_la_ultima_operacion(cliente):
    r = cliente.post("/api/propuesta", json={"fecha": "2024-06-14"}).json()
    assert r["id"], "debería haber una propuesta ese día"
    assert cliente.post("/api/aprobar", json={"id": r["id"]}).status_code == 200
    cliente.post("/api/reiniciar")
    # Con el bróker vacío se ejecuta una compra el 14/06 y después se intenta otra con fecha anterior.
    nueva = cliente.post("/api/propuesta", json={"fecha": "2024-06-14"}).json()
    vieja = cliente.post("/api/propuesta", json={"fecha": "2024-02-05"}).json()
    cliente.post("/api/aprobar", json={"id": nueva["id"]})
    r = cliente.post("/api/aprobar", json={"id": vieja["id"]})
    assert r.status_code == 409 and "última operación" in r.json()["detail"]


def test_hold_no_genera_propuesta(cliente):
    r = cliente.post("/api/propuesta", json={"fecha": "2025-05-28"}).json()
    assert r["id"] is None and r["ordenes"] == []


def test_backtest(cliente):
    r = cliente.get("/api/backtest", params={"perfil": "moderado", "tarifa": "fija"}).json()
    assert [e["clave"] for e in r["estrategias"]] == ["senal", "precio", "mantener"]
    assert all(len(e["valores"]) == len(r["fechas"]) for e in r["estrategias"])
    assert cliente.get("/api/backtest", params={"perfil": "otro"}).status_code == 422
    assert cliente.get("/api/backtest", params={"tarifa": "otra"}).status_code == 422


def test_aprobar_id_inexistente(cliente):
    assert cliente.post("/api/aprobar", json={"id": "no-existe"}).status_code == 404


# ---------- modo navegador (Pyodide) ----------
def manejar(metodo, url, cuerpo=None):
    r = json.loads(servicio.manejar(metodo, url, json.dumps(cuerpo) if cuerpo is not None else ""))
    return r["estado"], r["datos"]


def test_manejar_da_lo_mismo_que_la_api(cliente):
    for url in ("/api/senal?fecha=2025-05-28", "/api/historial?fecha=2025-05-28&dias=30&despues=5",
                "/api/backtest?perfil=agresivo&tarifa=porcentual", "/api/tarifa", "/api/cartera?fecha=2024-06-14"):
        assert manejar("GET", url)[1] == cliente.get(url).json(), url


def test_manejar_flujo_y_errores():
    manejar("POST", "/api/reiniciar", {})
    estado, r = manejar("POST", "/api/propuesta", {"fecha": "2024-02-05"})
    assert estado == 200 and r["resultado"]["decision"] == "PEDIR_CONFIRMACION"
    estado, a = manejar("POST", "/api/aprobar", {"id": r["id"]})
    assert estado == 200 and a["cartera"]["cuadra"]
    assert manejar("POST", "/api/aprobar", {"id": "x"})[0] == 404
    assert manejar("GET", "/api/senal?fecha=2030-01-01")[0] == 422
    assert manejar("POST", "/api/perfil", {"horizonte": 9, "caida": 1, "experiencia": 1})[0] == 422
    assert manejar("POST", "/api/mandato", {"monto_maximo": -5})[0] == 422
    assert manejar("POST", "/api/mandato", {"otra": 1})[0] == 422
    assert manejar("POST", "/api/tarifa", {"clave": "x"})[0] == 422
    assert manejar("GET", "/api/no-existe")[0] == 404
