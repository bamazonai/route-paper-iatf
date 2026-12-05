import pytest
from fastapi.testclient import TestClient

from src.api import app as modulo
from src.api import servicio
from src.core.billetera import APORTES, Billetera
from src.core.rebalanceo import EFECTIVO, INDICE


# ---------- billetera ----------
def test_deposito_inicial_y_cuadre():
    b = Billetera.con_deposito(10_000)
    assert b.saldos() == {EFECTIVO: 10_000, INDICE: 0}
    assert b.saldo(APORTES) == -10_000
    assert b.cuadra()


def test_movimiento_y_cuadre():
    b = Billetera.con_deposito()
    assert b.mover("m1", EFECTIVO, INDICE, 2_500, "prueba")
    assert b.saldos() == {EFECTIVO: 7_500, INDICE: 2_500}
    assert b.cuadra()


def test_movimiento_repetido_no_se_registra_dos_veces():
    b = Billetera.con_deposito()
    assert b.mover("m1", EFECTIVO, INDICE, 1_000, "prueba")
    assert not b.mover("m1", EFECTIVO, INDICE, 1_000, "prueba")
    assert b.saldos()[INDICE] == 1_000
    assert len(b.lineas) == 4


@pytest.mark.parametrize("origen, destino, monto", [
    (EFECTIVO, INDICE, 20_000), (EFECTIVO, EFECTIVO, 10), (EFECTIVO, "CRIPTO", 10), (EFECTIVO, INDICE, 0)])
def test_movimientos_invalidos(origen, destino, monto):
    b = Billetera.con_deposito()
    with pytest.raises(ValueError):
        b.mover("x", origen, destino, monto, "prueba")
    assert b.cuadra()


# ---------- API ----------
@pytest.fixture
def cliente():
    c = TestClient(modulo.app)
    c.post("/api/reiniciar")
    return c


def test_pantalla_y_fuentes(cliente):
    assert cliente.get("/").status_code == 200
    assert cliente.get("/fonts/InstrumentSans-Regular.ttf").status_code == 200


def test_perfil(cliente):
    r = cliente.post("/api/perfil", json={"horizonte": 3, "caida": 3, "experiencia": 3}).json()
    assert r["nombre"] == "agresivo"
    assert cliente.post("/api/perfil", json={"horizonte": 4, "caida": 1, "experiencia": 1}).status_code == 422


def test_senal_con_evento(cliente):
    r = cliente.get("/api/senal", params={"fecha": "2025-05-28"}).json()
    assert (r["tipo_sin_ajuste"], r["tipo"]) == ("BUY", "HOLD")
    assert r["evento"]["severidad"] == "alta"


def test_fecha_fuera_de_rango(cliente):
    assert cliente.get("/api/senal", params={"fecha": "2030-01-01"}).status_code == 422


def test_historial(cliente):
    r = cliente.get("/api/historial", params={"fecha": "2025-06-10", "dias": 60}).json()
    assert len(r["puntos"]) == 60
    assert any(e["severidad"] == "alta" for e in r["eventos"])


def test_flujo_completo_pide_confirmacion_y_registra(cliente):
    r = cliente.post("/api/propuesta", json={"fecha": "2024-02-05"}).json()
    assert r["propuesta"]["monto"] == 5_000
    assert r["resultado"]["decision"] == "PEDIR_CONFIRMACION"

    a = cliente.post("/api/aprobar", json={"id": r["id"]}).json()
    assert a["registrado"]
    assert a["billetera"]["saldos"] == {EFECTIVO: 5_000, INDICE: 5_000}
    assert a["billetera"]["cuadra"]

    # Aprobar dos veces no duplica el movimiento.
    otra = cliente.post("/api/aprobar", json={"id": r["id"]}).json()
    assert not otra["registrado"]
    assert cliente.get("/api/billetera").json()["saldos"][INDICE] == 5_000


def test_rechazo_no_se_puede_aprobar(cliente):
    cliente.post("/api/perfil", json={"horizonte": 3, "caida": 3, "experiencia": 3})
    r = cliente.post("/api/propuesta", json={"fecha": "2024-02-05"}).json()
    assert r["resultado"]["decision"] == "RECHAZAR"
    assert cliente.post("/api/aprobar", json={"id": r["id"]}).status_code == 409
    assert cliente.get("/api/billetera").json()["saldos"][INDICE] == 0


def test_corte_activado_despues_de_proponer_bloquea_la_aprobacion(cliente):
    r = cliente.post("/api/propuesta", json={"fecha": "2024-02-05"}).json()
    cliente.post("/api/mandato", json={"corte_activo": True})
    assert cliente.post("/api/aprobar", json={"id": r["id"]}).status_code == 409
    assert cliente.get("/api/billetera").json()["saldos"][INDICE] == 0


def test_hold_no_genera_propuesta(cliente):
    r = cliente.post("/api/propuesta", json={"fecha": "2025-05-28"}).json()
    assert r["propuesta"] is None and r["id"] is None


def test_aprobar_id_inexistente(cliente):
    assert cliente.post("/api/aprobar", json={"id": "no-existe"}).status_code == 404


# ---------- modo navegador (Pyodide) ----------
import json


def manejar(metodo, url, cuerpo=None):
    r = json.loads(servicio.manejar(metodo, url, json.dumps(cuerpo) if cuerpo is not None else ""))
    return r["estado"], r["datos"]


def test_manejar_da_lo_mismo_que_la_api(cliente):
    assert manejar("GET", "/api/senal?fecha=2025-05-28")[1] == cliente.get("/api/senal", params={"fecha": "2025-05-28"}).json()
    assert manejar("GET", "/api/historial?fecha=2025-05-28&dias=30&despues=5")[1] == \
        cliente.get("/api/historial", params={"fecha": "2025-05-28", "dias": 30, "despues": 5}).json()


def test_manejar_flujo_y_errores():
    manejar("POST", "/api/reiniciar", {})
    estado, r = manejar("POST", "/api/propuesta", {"fecha": "2024-02-05"})
    assert estado == 200 and r["resultado"]["decision"] == "PEDIR_CONFIRMACION"
    estado, a = manejar("POST", "/api/aprobar", {"id": r["id"]})
    assert estado == 200 and a["billetera"]["saldos"]["INDICE"] == 5_000
    assert manejar("POST", "/api/aprobar", {"id": "x"})[0] == 404
    assert manejar("GET", "/api/senal?fecha=2030-01-01")[0] == 422
    assert manejar("POST", "/api/perfil", {"horizonte": 9, "caida": 1, "experiencia": 1})[0] == 422
    assert manejar("POST", "/api/mandato", {"monto_maximo": -5})[0] == 422
    assert manejar("POST", "/api/mandato", {"otra": 1})[0] == 422
    assert manejar("GET", "/api/no-existe")[0] == 404
