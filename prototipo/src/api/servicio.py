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
from src.core.backtest import ESTRATEGIAS, comparar
from src.core.broker import BrokerSimulado
from src.core.comisiones import PORCENTUAL, TARIFAS
from src.core.datos import Mercado
from src.core.perfil import PREGUNTAS, Perfil, calcular_perfil
from src.core.rebalanceo import Propuesta, proponer
from src.core.reglas import RECHAZAR, Mandato, evaluar
from src.core.senal import Senal, senales_diarias


class ErrorApi(Exception):
    def __init__(self, estado: int, detalle: str):
        super().__init__(detalle)
        self.estado, self.detalle = estado, detalle


class Estado:
    """Estado en memoria de un único usuario. Se pierde al reiniciar."""

    def __init__(self) -> None:
        self.perfil: Perfil = calcular_perfil(2, 2, 2)
        self.mandato = Mandato()
        self.tarifa = PORCENTUAL
        self.broker = BrokerSimulado.con_deposito()
        self.propuestas: dict[str, Propuesta] = {}


MERCADO: Mercado | None = None
SENALES: dict[date, Senal] = {}
FECHAS: list[date] = []
_BACKTEST: dict[tuple, dict] = {}
estado = Estado()


def cargar_datos(carpeta: Path = datos.CARPETA) -> None:
    global MERCADO, SENALES, FECHAS
    MERCADO = datos.cargar_mercado(carpeta)
    SENALES = senales_diarias(MERCADO.serie(), list(MERCADO.eventos))
    FECHAS = list(MERCADO.fechas)
    _BACKTEST.clear()


def primera_fecha() -> date:
    return min(SENALES)


def _fecha(fecha: date | str | None) -> date:
    if fecha in (None, ""):
        return FECHAS[-1]
    if isinstance(fecha, str):
        try:
            fecha = date.fromisoformat(fecha)
        except ValueError:
            raise ErrorApi(422, f"Fecha inválida: {fecha}.")
    if fecha not in SENALES:
        raise ErrorApi(422, f"La fecha tiene que ser un día hábil entre {primera_fecha()} y {FECHAS[-1]}.")
    return fecha


def _entero(valor, nombre: str, minimo: int, maximo: int) -> int:
    if isinstance(valor, bool) or not isinstance(valor, int) or not minimo <= valor <= maximo:
        raise ErrorApi(422, f"'{nombre}' tiene que ser un entero entre {minimo} y {maximo}.")
    return valor


def _tarifa(clave: str | None):
    if clave in (None, ""):
        return estado.tarifa
    if clave not in TARIFAS:
        raise ErrorApi(422, f"Tarifario desconocido: {clave}. Opciones: {', '.join(TARIFAS)}.")
    return TARIFAS[clave]


def _perfil(nombre: str | None) -> Perfil:
    if nombre in (None, ""):
        return estado.perfil
    respuestas = {"conservador": (1, 1, 1), "moderado": (2, 2, 2), "agresivo": (3, 3, 3)}
    if nombre not in respuestas:
        raise ErrorApi(422, "El perfil tiene que ser conservador, moderado o agresivo.")
    return calcular_perfil(*respuestas[nombre])


# ---------- perfil y señal ----------
def preguntas() -> dict:
    return PREGUNTAS


def ver_perfil() -> dict:
    return asdict(estado.perfil)


def definir_perfil(horizonte: int, caida: int, experiencia: int) -> dict:
    estado.perfil = calcular_perfil(
        _entero(horizonte, "horizonte", 1, 3), _entero(caida, "caida", 1, 3), _entero(experiencia, "experiencia", 1, 3))
    return asdict(estado.perfil)


def fechas() -> dict:
    return {"desde": primera_fecha(), "hasta": FECHAS[-1], "fechas": sorted(SENALES)}


def senal(fecha=None) -> dict:
    return asdict(SENALES[_fecha(fecha)])


def historial(fecha=None, dias: int = 90, despues: int = 0) -> dict:
    """Precios del índice y eventos de los últimos `dias` hábiles hasta `fecha`, con la señal de cada día.

    `despues` agrega los precios de los días siguientes solo para el gráfico: la señal nunca los usa.
    """
    hasta = _fecha(fecha)
    i = MERCADO.indice(hasta)
    acciones = MERCADO.precios[datos.ACCIONES]
    desde_i = max(0, i - int(dias) + 1)
    puntos = [{"fecha": MERCADO.fechas[k], "precio": acciones[k],
               "senal": SENALES[MERCADO.fechas[k]].tipo if MERCADO.fechas[k] in SENALES else None}
              for k in range(desde_i, i + 1)]
    futuro = [{"fecha": MERCADO.fechas[k], "precio": acciones[k]}
              for k in range(i + 1, min(i + 1 + max(int(despues), 0), len(FECHAS)))]
    desde = MERCADO.fechas[desde_i]
    eventos = [asdict(e) for e in MERCADO.eventos if desde <= e.fecha <= hasta]
    return {"puntos": puntos, "eventos": eventos, "despues": futuro}


# ---------- mandato y tarifa ----------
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


def ver_tarifa() -> dict:
    return {"actual": estado.tarifa.clave,
            "opciones": [asdict(t) for t in TARIFAS.values() if t.clave != "ninguna"]}


def elegir_tarifa(clave: str) -> dict:
    t = _tarifa(clave)
    if t.clave == "ninguna":
        raise ErrorApi(422, "El tarifario sin comisiones es solo para el backtest.")
    estado.tarifa = t
    return ver_tarifa()


# ---------- órdenes y cartera ----------
def _propuesta_json(id_: str, p: Propuesta, resultado) -> dict:
    return {"id": id_, "fecha": p.fecha, "senal": p.senal,
            "ordenes": [asdict(o) for o in p.ordenes], "monto_total": p.monto_total, "comisiones": p.comisiones,
            "pesos_actuales": p.pesos_actuales, "pesos_propuestos": p.pesos_propuestos,
            "tarifa": asdict(estado.tarifa), "resultado": asdict(resultado)}


def propuesta(fecha=None) -> dict:
    f = _fecha(fecha)
    s = SENALES[f]
    b = estado.broker
    p = proponer(f, s.tipo, estado.perfil, b.posiciones(), b.efectivo(), MERCADO.precios_del_dia(f), estado.tarifa)
    if p is None:
        return {"id": None, "fecha": f, "senal": s.tipo, "ordenes": [], "resultado": None, "tarifa": asdict(estado.tarifa)}
    id_ = uuid.uuid4().hex[:12]
    estado.propuestas[id_] = p
    return _propuesta_json(id_, p, evaluar(p, estado.mandato, b.posiciones(), b.efectivo()))


def aprobar(id: str) -> dict:
    p = estado.propuestas.get(id)
    if p is None:
        raise ErrorApi(404, "No existe una propuesta con ese identificador.")
    b = estado.broker
    if f"{id}-0" in b.ids:
        return {"registrado": False, "motivo": "Esas órdenes ya estaban ejecutadas.", "cartera": cartera(p.fecha)}
    if b.ultima_fecha is not None and p.fecha < b.ultima_fecha:
        raise ErrorApi(409, f"No se puede operar el {p.fecha:%d/%m/%Y}: la última operación fue el "
                            f"{b.ultima_fecha:%d/%m/%Y}. Elegí un día igual o posterior.")
    # El motor de reglas se vuelve a correr acá: la aprobación de la persona no salta las reglas.
    resultado = evaluar(p, estado.mandato, b.posiciones(), b.efectivo())
    if resultado.decision == RECHAZAR:
        for k, o in enumerate(p.ordenes):
            b.rechazar(f"{id}-{k}", o, p.fecha, resultado.motivo)
        raise ErrorApi(409, resultado.motivo)
    for k, o in enumerate(p.ordenes):
        b.ejecutar(f"{id}-{k}", o, p.fecha)
    return {"registrado": True, "motivo": resultado.motivo, "cartera": cartera(p.fecha)}


def cartera(fecha=None) -> dict:
    f = _fecha(fecha)
    b = estado.broker
    c = b.cartera(MERCADO.precios_del_dia(f))
    c.update({"fecha": f, "cuadra": b.cuadra(), "ultima_operacion": b.ultima_fecha, "broker": b.nombre,
              "ordenes": [asdict(o) for o in reversed(b.ordenes)], "lineas": [asdict(l) for l in b.lineas]})
    return c


# ---------- backtest ----------
def backtest(perfil=None, tarifa=None) -> dict:
    p, t = _perfil(perfil), _tarifa(tarifa)
    clave = (p.nombre, t.clave)
    if clave not in _BACKTEST:
        resultados = comparar(MERCADO, SENALES, p, t)
        primero = next(iter(resultados.values()))
        _BACKTEST[clave] = {
            "perfil": p.nombre, "tarifa": asdict(t), "fechas": list(primero.fechas),
            "estrategias": [{"clave": e, "nombre": r.nombre, "valores": list(r.valores), "metricas": asdict(r.metricas)}
                            for e, r in resultados.items()],
            "eventos": [asdict(e) for e in MERCADO.eventos if e.severidad == "alta"],
        }
    return _BACKTEST[clave]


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
    ("GET", "/api/tarifa"): lambda q, c: ver_tarifa(),
    ("POST", "/api/tarifa"): lambda q, c: elegir_tarifa(c.get("clave")),
    ("POST", "/api/propuesta"): lambda q, c: propuesta(c.get("fecha")),
    ("POST", "/api/aprobar"): lambda q, c: aprobar(c.get("id", "")),
    ("GET", "/api/cartera"): lambda q, c: cartera(q.get("fecha")),
    ("GET", "/api/backtest"): lambda q, c: backtest(q.get("perfil"), q.get("tarifa")),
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
