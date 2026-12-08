"""API del prototipo con FastAPI (especificación, componente 7) y servidor de las pantallas.

La lógica de cada ruta está en `servicio.py`; acá solo se expone por HTTP.

Uso, desde la carpeta prototipo/:
    uvicorn src.api.app:app --reload
y abrir http://127.0.0.1:8000
"""

from datetime import date
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.api import servicio
from src.api.servicio import ErrorApi

RAIZ = Path(__file__).resolve().parents[3]
WEB = Path(__file__).resolve().parents[1] / "web"

servicio.cargar_datos()

app = FastAPI(title="Robo-advisor para bancos (prototipo)", version="0.3.0")
app.mount("/fonts", StaticFiles(directory=RAIZ / "assets" / "fonts"), name="fonts")


@app.exception_handler(ErrorApi)
def _error(_: Request, e: ErrorApi):
    return JSONResponse(status_code=e.estado, content={"detail": e.detalle})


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


class PedidoTarifa(BaseModel):
    clave: str


@app.get("/", include_in_schema=False)
def inicio():
    return FileResponse(WEB / "index.html")


@app.get("/api/preguntas")
def preguntas():
    return servicio.preguntas()


@app.get("/api/perfil")
def ver_perfil():
    return servicio.ver_perfil()


@app.post("/api/perfil")
def definir_perfil(r: RespuestasPerfil):
    return servicio.definir_perfil(r.horizonte, r.caida, r.experiencia)


@app.get("/api/fechas")
def fechas():
    return servicio.fechas()


@app.get("/api/senal")
def senal(fecha: date | None = None):
    return servicio.senal(fecha)


@app.get("/api/historial")
def historial(fecha: date | None = None, dias: int = 90, despues: int = 0):
    return servicio.historial(fecha, dias, despues)


@app.get("/api/mandato")
def ver_mandato():
    return servicio.ver_mandato()


@app.post("/api/mandato")
def cambiar_mandato(c: CambioMandato):
    return servicio.cambiar_mandato(c.monto_maximo, c.umbral_confirmacion, c.corte_activo)


@app.post("/api/propuesta")
def propuesta(p: PedidoPropuesta):
    return servicio.propuesta(p.fecha)


@app.post("/api/aprobar")
def aprobar(a: PedidoAprobacion):
    return servicio.aprobar(a.id)


@app.get("/api/tarifa")
def ver_tarifa():
    return servicio.ver_tarifa()


@app.post("/api/tarifa")
def elegir_tarifa(t: PedidoTarifa):
    return servicio.elegir_tarifa(t.clave)


@app.get("/api/cartera")
def cartera(fecha: date | None = None):
    return servicio.cartera(fecha)


@app.get("/api/backtest")
def backtest(perfil: str | None = None, tarifa: str | None = None):
    return servicio.backtest(perfil, tarifa)


@app.post("/api/reiniciar")
def reiniciar():
    return servicio.reiniciar()
