"""API del prototipo (especificación, componente 7) y servidor de las pantallas.

Uso, desde la carpeta prototipo/:
    uvicorn src.api.app:app --reload
y abrir http://127.0.0.1:8000
"""

import uuid
from dataclasses import asdict, replace
from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.core import datos
from src.core.billetera import Billetera
from src.core.perfil import PREGUNTAS, Perfil, calcular_perfil
from src.core.rebalanceo import Propuesta, proponer
from src.core.reglas import RECHAZAR, Mandato, evaluar
from src.core.senal import calcular_senal

RAIZ = Path(__file__).resolve().parents[3]
WEB = Path(__file__).resolve().parents[1] / "web"

app = FastAPI(title="Robo-advisor para bancos (prototipo)", version="0.1.0")
app.mount("/fonts", StaticFiles(directory=RAIZ / "assets" / "fonts"), name="fonts")
app.mount("/static", StaticFiles(directory=WEB), name="static")

PRECIOS, EVENTOS = datos.cargar()
FECHAS = [p.fecha for p in PRECIOS]
PRIMERA_FECHA_CON_SENAL = FECHAS[21]


class Estado:
    """Estado en memoria de un único usuario. Se pierde al reiniciar el servidor."""

    def __init__(self) -> None:
        self.perfil: Perfil = calcular_perfil(2, 2, 2)
        self.mandato = Mandato()
        self.billetera = Billetera.con_deposito()
        self.propuestas: dict[str, Propuesta] = {}


estado = Estado()


# ---------- modelos de entrada ----------
class RespuestasPerfil(BaseModel):
    horizonte: int = Field(ge=1, le=3)
    caida: int = Field(ge=1, le=3)
    experiencia: int = Field(ge=1, le=3)


class CambioMandato(BaseModel):
    monto_maximo: float | None = Field(default=None, gt=0)
    umbral_confirmacion: float | None = Field(default=None, gt=0)
    corte_activo: bool | None = None


class PedidoPropuesta(BaseModel):
    fecha: date | None = None


class PedidoAprobacion(BaseModel):
    id: str


# ---------- helpers ----------
def _fecha(fecha: date | None) -> date:
    if fecha is None:
        return FECHAS[-1]
    if fecha < PRIMERA_FECHA_CON_SENAL or fecha > FECHAS[-1]:
        raise HTTPException(422, f"La fecha tiene que estar entre {PRIMERA_FECHA_CON_SENAL} y {FECHAS[-1]}.")
    return fecha


def _mandato() -> dict:
    d = asdict(estado.mandato)
    d["activos_permitidos"] = list(d["activos_permitidos"])
    return d


# ---------- pantallas ----------
@app.get("/", include_in_schema=False)
def inicio():
    return FileResponse(WEB / "index.html")


# ---------- API ----------
@app.get("/api/preguntas")
def preguntas():
    return PREGUNTAS


@app.get("/api/perfil")
def ver_perfil():
    return asdict(estado.perfil)


@app.post("/api/perfil")
def definir_perfil(r: RespuestasPerfil):
    estado.perfil = calcular_perfil(r.horizonte, r.caida, r.experiencia)
    return asdict(estado.perfil)


@app.get("/api/fechas")
def fechas():
    return {"desde": PRIMERA_FECHA_CON_SENAL, "hasta": FECHAS[-1],
            "fechas": [f for f in FECHAS if f >= PRIMERA_FECHA_CON_SENAL]}


@app.get("/api/senal")
def senal(fecha: date | None = None):
    return asdict(calcular_senal(PRECIOS, EVENTOS, _fecha(fecha)))


@app.get("/api/historial")
def historial(fecha: date | None = None, dias: int = 90, despues: int = 0):
    """Precios y eventos de los últimos `dias` hábiles hasta `fecha`, con la señal de cada día.

    `despues` agrega los precios de los días siguientes solo para el gráfico: la señal nunca los usa.
    """
    hasta = _fecha(fecha)
    i = FECHAS.index(hasta)
    futuro = [{"fecha": p.fecha, "precio": p.precio} for p in PRECIOS[i + 1: i + 1 + max(despues, 0)]]
    ventana = PRECIOS[max(0, i - dias + 1): i + 1]
    puntos = []
    for p in ventana:
        tipo = calcular_senal(PRECIOS, EVENTOS, p.fecha).tipo if p.fecha >= PRIMERA_FECHA_CON_SENAL else None
        puntos.append({"fecha": p.fecha, "precio": p.precio, "senal": tipo})
    desde = ventana[0].fecha
    eventos = [asdict(e) for e in EVENTOS if desde <= e.fecha <= hasta]
    return {"puntos": puntos, "eventos": eventos, "despues": futuro}


@app.get("/api/mandato")
def ver_mandato():
    return _mandato()


@app.post("/api/mandato")
def cambiar_mandato(c: CambioMandato):
    cambios = {k: v for k, v in c.model_dump().items() if v is not None}
    estado.mandato = replace(estado.mandato, **cambios)
    return _mandato()


@app.post("/api/propuesta")
def propuesta(p: PedidoPropuesta):
    s = calcular_senal(PRECIOS, EVENTOS, _fecha(p.fecha))
    saldos = estado.billetera.saldos()
    prop = proponer(s, estado.perfil, saldos)
    if prop is None:
        return {"id": None, "propuesta": None, "resultado": None, "senal": asdict(s)}
    id_ = uuid.uuid4().hex[:12]
    estado.propuestas[id_] = prop
    return {"id": id_, "propuesta": asdict(prop), "resultado": asdict(evaluar(prop, estado.mandato, saldos)),
            "senal": asdict(s)}


@app.post("/api/aprobar")
def aprobar(a: PedidoAprobacion):
    prop = estado.propuestas.get(a.id)
    if prop is None:
        raise HTTPException(404, "No existe una propuesta con ese identificador.")
    # El motor de reglas se vuelve a correr acá: la aprobación de la persona no salta las reglas.
    resultado = evaluar(prop, estado.mandato, estado.billetera.saldos())
    if a.id in estado.billetera.ids:
        return {"registrado": False, "motivo": "Ese movimiento ya estaba registrado.", "billetera": billetera()}
    if resultado.decision == RECHAZAR:
        raise HTTPException(409, resultado.motivo)
    estado.billetera.mover(a.id, prop.origen, prop.destino, prop.monto,
                           concepto=f"Rebalanceo por señal {prop.senal}")
    return {"registrado": True, "motivo": resultado.motivo, "billetera": billetera()}


@app.get("/api/billetera")
def billetera():
    b = estado.billetera
    return {"saldos": b.saldos(), "lineas": [asdict(l) for l in b.lineas], "cuadra": b.cuadra()}


@app.post("/api/reiniciar")
def reiniciar():
    global estado
    estado = Estado()
    return {"ok": True}
