"""Lógica de la API en Python puro, sin FastAPI.

La usan los dos modos del prototipo:
- en local, `app.py` la expone con FastAPI;
- en GitHub Pages, el navegador la corre con Pyodide y llama a `manejar()`.
Así hay una sola implementación de cada ruta.
"""

import json
import uuid
from dataclasses import asdict, replace
from datetime import date
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from src.core import datos
from src.core.billetera import Billetera
from src.core.perfil import PREGUNTAS, Perfil, calcular_perfil
from src.core.rebalanceo import Propuesta, proponer
from src.core.reglas import RECHAZAR, Mandato, evaluar
from src.core.senal import calcular_senal


class ErrorApi(Exception):
    def __init__(self, estado: int, detalle: str):
        super().__init__(detalle)
        self.estado, self.detalle = estado, detalle


class Estado:
    """Estado en memoria de un único usuario. Se pierde al reiniciar."""

    def __init__(self) -> None:
        self.perfil: Perfil = calcular_perfil(2, 2, 2)
        self.mandato = Mandato()
        self.billetera = Billetera.con_deposito()
        self.propuestas: dict[str, Propuesta] = {}


PRECIOS, EVENTOS = [], []
FECHAS: list[date] = []
estado = Estado()


def cargar_datos(carpeta: Path = datos.CARPETA) -> None:
    global PRECIOS, EVENTOS, FECHAS
    PRECIOS, EVENTOS = datos.cargar(carpeta)
    FECHAS = [p.fecha for p in PRECIOS]


def primera_fecha() -> date:
    return FECHAS[21]


def _fecha(fecha: date | str | None) -> date:
    if fecha in (None, ""):
        return FECHAS[-1]
    if isinstance(fecha, str):
        try:
            fecha = date.fromisoformat(fecha)
        except ValueError:
            raise ErrorApi(422, f"Fecha inválida: {fecha}.")
    if fecha < primera_fecha() or fecha > FECHAS[-1]:
        raise ErrorApi(422, f"La fecha tiene que estar entre {primera_fecha()} y {FECHAS[-1]}.")
    return fecha


def _entero(valor, nombre: str, minimo: int, maximo: int) -> int:
    if isinstance(valor, bool) or not isinstance(valor, int) or not minimo <= valor <= maximo:
        raise ErrorApi(422, f"'{nombre}' tiene que ser un entero entre {minimo} y {maximo}.")
    return valor


# ---------- rutas ----------
def preguntas() -> dict:
    return PREGUNTAS


def ver_perfil() -> dict:
    return asdict(estado.perfil)


def definir_perfil(horizonte: int, caida: int, experiencia: int) -> dict:
    estado.perfil = calcular_perfil(
        _entero(horizonte, "horizonte", 1, 3), _entero(caida, "caida", 1, 3), _entero(experiencia, "experiencia", 1, 3))
    return asdict(estado.perfil)


def fechas() -> dict:
    return {"desde": primera_fecha(), "hasta": FECHAS[-1], "fechas": [f for f in FECHAS if f >= primera_fecha()]}


def senal(fecha=None) -> dict:
    return asdict(calcular_senal(PRECIOS, EVENTOS, _fecha(fecha)))


def historial(fecha=None, dias: int = 90, despues: int = 0) -> dict:
    """Precios y eventos de los últimos `dias` hábiles hasta `fecha`, con la señal de cada día.

    `despues` agrega los precios de los días siguientes solo para el gráfico: la señal nunca los usa.
    """
    hasta = _fecha(fecha)
    i = FECHAS.index(hasta)
    ventana = PRECIOS[max(0, i - int(dias) + 1): i + 1]
    puntos = []
    for p in ventana:
        tipo = calcular_senal(PRECIOS, EVENTOS, p.fecha).tipo if p.fecha >= primera_fecha() else None
        puntos.append({"fecha": p.fecha, "precio": p.precio, "senal": tipo})
    futuro = [{"fecha": p.fecha, "precio": p.precio} for p in PRECIOS[i + 1: i + 1 + max(int(despues), 0)]]
    desde = ventana[0].fecha
    eventos = [asdict(e) for e in EVENTOS if desde <= e.fecha <= hasta]
    return {"puntos": puntos, "eventos": eventos, "despues": futuro}


def ver_mandato() -> dict:
    d = asdict(estado.mandato)
    d["activos_permitidos"] = list(d["activos_permitidos"])
    return d


def cambiar_mandato(monto_maximo=None, umbral_confirmacion=None, corte_activo=None) -> dict:
    cambios = {}
    for nombre, valor in (("monto_maximo", monto_maximo), ("umbral_confirmacion", umbral_confirmacion)):
        if valor is not None:
            if isinstance(valor, bool) or not isinstance(valor, (int, float)) or valor <= 0:
                raise ErrorApi(422, f"'{nombre}' tiene que ser un número mayor a cero.")
            cambios[nombre] = float(valor)
    if corte_activo is not None:
        if not isinstance(corte_activo, bool):
            raise ErrorApi(422, "'corte_activo' tiene que ser verdadero o falso.")
        cambios["corte_activo"] = corte_activo
    estado.mandato = replace(estado.mandato, **cambios)
    return ver_mandato()


def propuesta(fecha=None) -> dict:
    s = calcular_senal(PRECIOS, EVENTOS, _fecha(fecha))
    saldos = estado.billetera.saldos()
    prop = proponer(s, estado.perfil, saldos)
    if prop is None:
        return {"id": None, "propuesta": None, "resultado": None, "senal": asdict(s)}
    id_ = uuid.uuid4().hex[:12]
    estado.propuestas[id_] = prop
    return {"id": id_, "propuesta": asdict(prop), "resultado": asdict(evaluar(prop, estado.mandato, saldos)),
            "senal": asdict(s)}


def aprobar(id: str) -> dict:
    prop = estado.propuestas.get(id)
    if prop is None:
        raise ErrorApi(404, "No existe una propuesta con ese identificador.")
    if id in estado.billetera.ids:
        return {"registrado": False, "motivo": "Ese movimiento ya estaba registrado.", "billetera": billetera()}
    # El motor de reglas se vuelve a correr acá: la aprobación de la persona no salta las reglas.
    resultado = evaluar(prop, estado.mandato, estado.billetera.saldos())
    if resultado.decision == RECHAZAR:
        raise ErrorApi(409, resultado.motivo)
    estado.billetera.mover(id, prop.origen, prop.destino, prop.monto, concepto=f"Rebalanceo por señal {prop.senal}")
    return {"registrado": True, "motivo": resultado.motivo, "billetera": billetera()}


def billetera() -> dict:
    b = estado.billetera
    return {"saldos": b.saldos(), "lineas": [asdict(l) for l in b.lineas], "cuadra": b.cuadra()}


def reiniciar() -> dict:
    global estado
    estado = Estado()
    return {"ok": True}


# ---------- despacho para el modo navegador ----------
RUTAS = {
    ("GET", "/api/preguntas"): lambda q, c: preguntas(),
    ("GET", "/api/perfil"): lambda q, c: ver_perfil(),
    ("POST", "/api/perfil"): lambda q, c: definir_perfil(c.get("horizonte"), c.get("caida"), c.get("experiencia")),
    ("GET", "/api/fechas"): lambda q, c: fechas(),
    ("GET", "/api/senal"): lambda q, c: senal(q.get("fecha")),
    ("GET", "/api/historial"): lambda q, c: historial(q.get("fecha"), int(q.get("dias", 90)), int(q.get("despues", 0))),
    ("GET", "/api/mandato"): lambda q, c: ver_mandato(),
    ("POST", "/api/mandato"): lambda q, c: cambiar_mandato(**c),
    ("POST", "/api/propuesta"): lambda q, c: propuesta(c.get("fecha")),
    ("POST", "/api/aprobar"): lambda q, c: aprobar(c.get("id", "")),
    ("GET", "/api/billetera"): lambda q, c: billetera(),
    ("POST", "/api/reiniciar"): lambda q, c: reiniciar(),
}


def _json(valor) -> str:
    return json.dumps(valor, default=lambda o: o.isoformat() if isinstance(o, date) else str(o), ensure_ascii=False)


def manejar(metodo: str, url: str, cuerpo: str = "") -> str:
    """Atiende un pedido como lo haría la API y devuelve `{"estado": ..., "datos": ...}` en JSON."""
    partes = urlsplit(url)
    ruta = "/" + partes.path.lstrip("/")
    query = {k: v[0] for k, v in parse_qs(partes.query).items()}
    funcion = RUTAS.get((metodo.upper(), ruta))
    if funcion is None:
        return _json({"estado": 404, "datos": {"detail": "Ruta inexistente."}})
    try:
        c = json.loads(cuerpo) if cuerpo else {}
        if not isinstance(c, dict):
            raise ErrorApi(422, "El cuerpo tiene que ser un objeto JSON.")
        return _json({"estado": 200, "datos": funcion(query, c)})
    except ErrorApi as e:
        return _json({"estado": e.estado, "datos": {"detail": e.detalle}})
    except (TypeError, ValueError) as e:
        return _json({"estado": 422, "datos": {"detail": str(e)}})
