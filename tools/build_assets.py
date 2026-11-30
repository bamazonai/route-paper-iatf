#!/usr/bin/env python3
"""Genera las imágenes del repositorio: banner, hoja de ruta, diagramas y cabeceras de fase.

El texto se convierte a trazos vectoriales, así que los SVG se ven con la tipografía
correcta en GitHub sin depender de fuentes instaladas.

Uso:
    pip install fonttools uharfbuzz
    python tools/build_assets.py            # escribe assets/img/*.svg
    python tools/build_assets.py --png DIR  # además, vistas previas PNG (requiere cairosvg)
"""
import math
import os
import sys

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
OUT = os.path.join(ROOT, "assets", "img")

# Paletas. "rojo" es para texto y trazos; "rojo_fill" para rellenos con texto blanco encima.
# "papel" es el fondo de las tarjetas; "blanco" queda solo para texto sobre rojo.
TEMAS = {
    "claro": {
        "rojo": "#D91E2B", "rojo_fill": "#D91E2B", "rojo_p": "#8E1520",
        "tinta": "#141414", "hueso": "#FAF7F2", "papel": "#FFFFFF", "blanco": "#FFFFFF",
        "gris": "#6B655E", "linea": "#DDD6CB", "suave": "#F1ECE4", "rosado": "#FBEAEA",
    },
    "oscuro": {
        "rojo": "#F0505B", "rojo_fill": "#D91E2B", "rojo_p": "#8E1520",
        "tinta": "#F3EEE6", "hueso": "#161412", "papel": "#1F1C19", "blanco": "#FFFFFF",
        "gris": "#A39B91", "linea": "#3A352F", "suave": "#24201C", "rosado": "#3A1A1D",
    },
}
C = dict(TEMAS["claro"])


def tema(nombre):
    C.clear()
    C.update(TEMAS[nombre])

W = 1280  # ancho de todas las piezas
M = 64    # margen lateral


def _n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


class Font:
    def __init__(self, file):
        path = os.path.join(FONTS, file)
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.upm = self.tt["head"].unitsPerEm
        self.order = self.tt.getGlyphOrder()
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(path)))

    def _shape(self, s):
        buf = hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": True})
        return buf.glyph_infos, buf.glyph_positions

    def width(self, s, size, ls=0.0):
        infos, pos = self._shape(s)
        return sum(p.x_advance for p in pos) * size / self.upm + ls * max(len(infos) - 1, 0)

    def uses(self, s, x, y, size, ls=0.0):
        infos, pos = self._shape(s)
        sc = size / self.upm
        cx = x
        parts = []
        for info, p in zip(infos, pos):
            gid = GLYPHS.ref(self, self.order[info.codepoint])
            if gid:
                gx, gy = cx + p.x_offset * sc, y - p.y_offset * sc
                parts.append(f'<use xlink:href="#{gid}" transform="translate({_n(gx)} {_n(gy)}) scale({_s(sc)} {_s(-sc)})"/>')
            cx += p.x_advance * sc + ls
        return "".join(parts)


def _s(v):
    return f"{v:.5f}".rstrip("0").rstrip(".")


class Glyphs:
    """Registro de glifos usados en la pieza actual: se emiten una sola vez en <defs>."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.ids, self.defs = {}, []

    def ref(self, font, name):
        key = (id(font), name)
        if key not in self.ids:
            pen = SVGPathPen(font.gs, ntos=lambda v: str(round(v)))
            font.gs[name].draw(pen)
            d = pen.getCommands()
            if not d:
                self.ids[key] = None
            else:
                gid = f"g{len(self.defs)}"
                self.ids[key] = gid
                self.defs.append(f'<path id="{gid}" d="{d}"/>')
        return self.ids[key]


GLYPHS = Glyphs()


SERIF = Font("DMSerifDisplay-Regular.ttf")
SANS = Font("InstrumentSans-Regular.ttf")
SANS_B = Font("InstrumentSans-SemiBold.ttf")


def T(s, x, y, font, size, fill, anchor="start", ls=0.0, op=None):
    w = font.width(s, size, ls)
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    o = f' fill-opacity="{op}"' if op is not None else ""
    return f'<g fill="{fill}"{o}>{font.uses(s, x, y, size, ls)}</g>'


def wrap(s, font, size, maxw):
    lines, cur = [], ""
    for word in s.split():
        t = f"{cur} {word}".strip()
        if not cur or font.width(t, size) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for line in lines:
        if font.width(line, size) > maxw + 0.5:
            raise ValueError(f"No entra en {maxw}px: {line!r}")
    return lines


def TL(text, x, y, font, size, fill, lh, maxw, anchor="start"):
    """Texto con salto de línea automático. Devuelve (svg, y_de_la_última_línea)."""
    lines = wrap(text, font, size, maxw)
    svg = "".join(T(l, x, y + i * lh, font, size, fill, anchor) for i, l in enumerate(lines))
    return svg, y + (len(lines) - 1) * lh


def fits(s, font, size, maxw, ls=0.0):
    w = font.width(s, size, ls)
    if w > maxw:
        raise ValueError(f"No entra en {maxw}px ({w:.0f}px): {s!r}")


def rect(x, y, w, h, fill, stroke=None, sw=1.25, rx=12, dash=None, op=None):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' fill-opacity="{op}"' if op is not None else ""
    return f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" rx="{rx}" fill="{fill}"{o}{st}{da}/>'


def line(d, color=None, sw=1.5, dash=None, arrow=True):
    color = color or C["gris"]
    da = f' stroke-dasharray="{dash}"' if dash else ""
    mk = ' marker-end="url(#flecha)"' if arrow else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{da}{mk}/>'


def defs():
    return (
        '<defs><marker id="flecha" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{C["gris"]}"/></marker></defs>'
    )


def doc(h, body, title):
    d = defs().replace("</defs>", "".join(GLYPHS.defs) + "</defs>")
    GLYPHS.reset()
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{h}" '
        f'viewBox="0 0 {W} {h}" role="img" aria-label="{title}"><title>{title}</title>{d}'
        + rect(0.5, 0.5, W - 1, h - 1, C["hueso"], C["linea"], 1, rx=20)
        + body
        + "</svg>"
    )


def estados():
    return {
    "Completado": dict(fill=C["rojo_fill"], stroke=C["rojo_fill"], text=C["blanco"]),
    "En curso": dict(fill=C["papel"], stroke=C["rojo"], text=C["rojo"]),
    "Pendiente": dict(fill="none", stroke=C["linea"], text=C["gris"]),
    }


def pill(estado, x, y, anchor="start"):
    st = estados()[estado]
    label = estado.upper()
    tw = SANS_B.width(label, 11, 1.2)
    w, h = tw + 24, 24
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    return rect(x, y, w, h, st["fill"], st["stroke"], 1.25, rx=12) + T(
        label, x + 12, y + 16, SANS_B, 11, st["text"], ls=1.2
    )


def heading(title, sub):
    fits(title, SERIF, 34, W - 2 * M)
    fits(sub, SANS, 15, W - 2 * M)
    return T(title, M, 78, SERIF, 34, C["tinta"]) + T(sub, M, 108, SANS, 15, C["gris"])


FASES = [
    dict(n=1, carpeta="01-fundamentos", nombre="Fundamentos del emprendimiento", corto="Fundamentos",
         periodo="Jun – Nov 2026", estado="Completado",
         objetivo="Definir el TIF, su alcance y el estado del arte del mercado.",
         hito="Alcance aprobado por el director"),
    dict(n=2, carpeta="02-datos-y-eda", nombre="Datos y análisis exploratorio", corto="Datos y análisis exploratorio",
         periodo="Dic 2026 – Ene 2027", estado="En curso",
         objetivo="Montar el entorno reproducible y entender los datos de mercado, noticias y eventos cyber.",
         hito="Dataset unificado y alineado en el tiempo"),
    dict(n=3, carpeta="03-features-y-modelado", nombre="Features y modelado", corto="Features y modelado",
         periodo="Feb – Mar 2027", estado="Pendiente",
         objetivo="Construir las variables y entrenar los modelos de clasificación.",
         hito="Un modelo supera a los baselines en validación"),
    dict(n=4, carpeta="04-senales-y-validacion", nombre="Señales y validación temporal", corto="Señales y validación",
         periodo="Abr – May 2027", estado="Pendiente",
         objetivo="Convertir predicciones en señales con Kelly y validarlas sin fuga de información.",
         hito="Backtest out-of-sample reproducible"),
    dict(n=5, carpeta="05-copiloto-plataforma-y-defensa", nombre="Copiloto, plataforma y defensa", corto="Copiloto y defensa",
         periodo="Jun – Ago 2027", estado="Pendiente",
         objetivo="Explicar las señales con un LLM, desplegar en AWS y defender el TIF.",
         hito="TIF defendido y aprobado"),
    dict(n=6, carpeta="06-paper-trading-y-producto", nombre="Paper trading y producto", corto="Paper trading y producto",
         periodo="Sep 2027 en adelante", estado="Pendiente",
         objetivo="Validar en mercado real sin capital y preparar el producto.",
         hito="Paper trading coherente con el backtest"),
]


# ---------------------------------------------------------------- banner
def banner():
    h = 420
    b = rect(M + 16, 100, 48, 4, C["rojo"], rx=2)
    b += T("HOJA DE RUTA  ·  TIF CEIA  ·  FIUBA", M + 16, 144, SANS_B, 14, C["rojo"], ls=2.2)
    t1 = "Señales de inversión"
    pre, acc = "con ML, NLP y eventos de ", "ciberseguridad"
    b += T(t1, M + 16, 228, SERIF, 70, C["tinta"])
    b += T(pre, M + 16, 284, SERIF, 38, C["tinta"])
    b += T(acc, M + 16 + SERIF.width(pre, 38), 284, SERIF, 38, C["rojo"])
    b += T("Byron García   ·   Director: Esp. Ing. Abraham Rodríguez", M + 16, 344, SANS, 16, C["gris"])
    right = M + 16 + max(SERIF.width(t1, 70), SERIF.width(pre + acc, 38))

    # La historia del proyecto en un gráfico: un incidente cyber, la señal y la reacción del precio.
    # Serie ilustrativa y fija.
    closes = [60, 62, 61, 64, 66, 65, 58, 54, 52, 55, 58, 61, 64, 67]
    ev, sell, buy = 4, 5, 8  # el incidente cae después de la vela 4; SELL al cierre de la 5, BUY en la 8
    step = 26
    x0 = W - M - 10 - (len(closes) - 1) * step
    if x0 < right + 70:
        raise ValueError("El gráfico del banner choca con el título")
    lo, hi = 112, 322
    vmin, vmax = 44, 74
    Y = lambda v: hi - (v - vmin) / (vmax - vmin) * (hi - lo)
    g = ""
    # Línea del incidente
    xe = x0 + ev * step + step / 2
    g += f'<line x1="{_n(xe)}" x2="{_n(xe)}" y1="{lo - 18}" y2="{hi + 18}" stroke="{C["rojo"]}" stroke-width="1.25" stroke-dasharray="4 4"/>'
    g += T("INCIDENTE CYBER", xe - 8, lo - 8, SANS_B, 10, C["rojo"], "end", ls=1.2)
    prev = 59
    for i, c in enumerate(closes):
        x = x0 + i * step
        o = prev
        top, bot = max(o, c) + 1.6 + (i % 3) * 0.6, min(o, c) - 1.6 - (i % 2) * 0.8
        g += f'<line x1="{x}" x2="{x}" y1="{_n(Y(top))}" y2="{_n(Y(bot))}" stroke="{C["tinta"]}" stroke-opacity="0.85" stroke-width="1.5"/>'
        yb, ye = Y(max(o, c)), Y(min(o, c))
        if c >= o:
            g += rect(x - 6, yb, 12, max(ye - yb, 2), C["hueso"], C["tinta"], 1.5, rx=1.5)
        else:
            g += rect(x - 6, yb, 12, max(ye - yb, 2), C["tinta"], None, rx=1.5, op=0.85)
        prev = c
    # Señales
    def marca(i, kind):
        x = x0 + i * step
        c = closes[i]
        o = closes[i - 1]
        if kind == "SELL":
            y = Y(max(o, c) + 4) - 4
            tri = f"M{_n(x - 7)} {_n(y - 12)}H{_n(x + 7)}L{_n(x)} {_n(y)}Z"
            lab_y = y - 20
        else:
            y = Y(min(o, c) - 4) + 4
            tri = f"M{_n(x - 7)} {_n(y + 12)}H{_n(x + 7)}L{_n(x)} {_n(y)}Z"
            lab_y = y + 30
        s = f'<path d="{tri}" fill="{C["rojo"]}"/>'
        s += T(kind, x - 7, lab_y, SANS_B, 11, C["rojo"], ls=1.2)
        return s
    g += marca(sell, "SELL") + marca(buy, "BUY")
    g += f'<line x1="{x0 - 16}" x2="{W - M}" y1="{hi + 30}" y2="{hi + 30}" stroke="{C["linea"]}" stroke-width="1.25"/>'
    g += T("serie ilustrativa", W - M, hi + 50, SANS, 11, C["gris"], "end")
    return doc(h, b + g, "Hoja de ruta del TIF: señales de inversión con ML, NLP y eventos de ciberseguridad")


# ---------------------------------------------------------------- hoja de ruta
def roadmap():
    b = heading("Seis fases, del dato a la defensa del TIF",
                "Períodos desde diciembre 2026 estimados  ·  actualizado en noviembre 2026")
    xs = [M + 64 + i * 206 for i in range(6)]
    ly = 182
    b += f'<line x1="{xs[0]}" x2="{xs[5]}" y1="{ly}" y2="{ly}" stroke="{C["linea"]}" stroke-width="2"/>'
    b += f'<line x1="{xs[0]}" x2="{xs[1]}" y1="{ly}" y2="{ly}" stroke="{C["rojo"]}" stroke-width="3"/>'
    colw = 184
    body_end = []
    cols = []
    for f, x in zip(FASES, xs):
        e = f["estado"]
        if e == "Completado":
            node = f'<circle cx="{x}" cy="{ly}" r="22" fill="{C["rojo_fill"]}"/>'
            numc = C["blanco"]
        elif e == "En curso":
            node = f'<circle cx="{x}" cy="{ly}" r="22" fill="{C["papel"]}" stroke="{C["rojo"]}" stroke-width="3"/>'
            numc = C["rojo"]
        else:
            node = f'<circle cx="{x}" cy="{ly}" r="22" fill="{C["hueso"]}" stroke="{C["linea"]}" stroke-width="2"/>'
            numc = C["gris"]
        s = node + T(str(f["n"]), x, ly + 6, SANS_B, 17, numc, "middle")
        kc = C["gris"] if e == "Pendiente" else C["rojo"]
        s += T(f"FASE 0{f['n']}", x, 240, SANS_B, 12, kc, "middle", ls=1.6)
        nl = len(wrap(f["corto"], SERIF, 22, colw))
        t, y = TL(f["corto"], x, 270 if nl == 2 else 283, SERIF, 22, C["tinta"], 26, colw, "middle")
        if nl > 2:
            raise ValueError(f"Nombre de más de dos líneas: {f['corto']}")
        s += t
        y = 322
        s += T(f["periodo"], x, y, SANS, 14, C["gris"], "middle")
        t, y = TL(f["hito"], x, y + 26, SANS, 13, C["tinta"], 18, colw, "middle")
        s += t
        cols.append(s)
        body_end.append(y)
    py = max(body_end) + 22
    for f, x, s in zip(FASES, xs, cols):
        b += s + pill(f["estado"], x, py, "middle")
    h = py + 24 + 40
    return doc(h, b, "Hoja de ruta en seis fases")


# ---------------------------------------------------------------- flujo del sistema
def card(x, y, w, h, title, body, accent=False, tsize=15, destacar=None):
    if destacar:
        s = rect(x, y, w, h, C["papel"], C["rojo"], 2)
        tc, bc = C["tinta"], C["gris"]
        tw = SANS_B.width(destacar, 10, 1.2) + 20
        s += rect(x + w - tw - 14, y - 10, tw, 20, C["rojo_fill"], None, rx=10)
        s += T(destacar, x + w - tw - 4, y + 4, SANS_B, 10, C["blanco"], ls=1.2)
    elif accent:
        s = rect(x, y, w, h, C["rojo_fill"], C["rojo_fill"], 1.25)
        tc, bc = C["blanco"], C["blanco"]
    else:
        s = rect(x, y, w, h, C["papel"], C["linea"], 1.25)
        tc, bc = C["tinta"], C["gris"]
    t, ty = TL(title, x + 18, y + 30, SANS_B, tsize, tc, 20, w - 36)
    s += t
    if body:
        t, _ = TL(body, x + 18, ty + 24, SANS, 13, bc, 18, w - 36)
        s += t
    return s


def flujo():
    b = heading("Cómo se genera una señal, de la fuente a la persona que decide",
                "Sistema de soporte a la decisión: el modelo propone y una persona decide. La ejecución queda fuera del TIF.")
    gap = 48
    cw = (W - 2 * M - 3 * gap) / 4
    cx = [M + i * (cw + gap) for i in range(4)]
    hdr = lambda s, x, y: T(s, x, y, SANS_B, 12, C["rojo"], ls=1.6)

    # Fila 1
    r1, r1h = 172, 228
    for s, x in zip(["1 · FUENTES", "2 · DATOS", "3 · VARIABLES", "4 · MODELADO"], cx):
        b += hdr(s, x, r1 - 16)
    sh, sg = 68, 12
    fuentes = [("Mercado", "OHLCV diario de SPY (yfinance)"),
               ("Noticias financieras", "Texto para el sentimiento"),
               ("Eventos de ciberseguridad", "VCDB y World Monitor")]
    for i, (t, d) in enumerate(fuentes):
        y = r1 + i * (sh + sg)
        b += card(cx[0], y, cw, sh, t, d, tsize=14, destacar="DIFERENCIAL" if "ciber" in t else None)
        b += line(f"M{_n(cx[0] + cw)} {_n(y + sh / 2)}H{_n(cx[1] - 4)}")
    b += card(cx[1], r1, cw, r1h, "Ingesta y alineación temporal",
              "Parquet versionado. Cada dato entra con la fecha en que se conoció, para no usar información futura.")
    b += line(f"M{_n(cx[1] + cw)} {r1 + r1h / 2}H{_n(cx[2] - 4)}")
    b += card(cx[2], r1, cw, r1h, "Variables",
              "Indicadores técnicos, sentimiento de noticias con FinBERT y clasificación de eventos cyber.")
    b += line(f"M{_n(cx[2] + cw)} {r1 + r1h / 2}H{_n(cx[3] - 4)}")
    b += card(cx[3], r1, cw, r1h, "Clasificación",
              "BUY, SELL o HOLD con XGBoost y Random Forest, comparados contra dos baselines: buy & hold y Kronos.")

    # Fila 2
    r2, r2h = r1 + r1h + 72, 124
    for s, x in zip(["5 · SEÑAL", "6 · VALIDACIÓN", "7 · EXPLICACIÓN", "8 · DECISIÓN"], cx):
        b += hdr(s, x, r2 - 16)
    mid = r1 + r1h + 26
    b += line(f"M{_n(cx[3] + cw / 2)} {r1 + r1h}V{mid}H{_n(cx[0] + cw / 2)}V{r2 - 4}")
    b += card(cx[0], r2, cw, r2h, "Señal y tamaño de posición",
              "Kelly fraccional según la probabilidad calibrada del modelo.")
    b += line(f"M{_n(cx[0] + cw)} {r2 + r2h / 2}H{_n(cx[1] - 4)}")
    b += card(cx[1], r2, cw, r2h, "Validación temporal",
              "CV purgada con embargo, 2025 reservado como prueba y backtest con costos de transacción.")
    b += line(f"M{_n(cx[1] + cw)} {r2 + r2h / 2}H{_n(cx[2] - 4)}")
    b += card(cx[2], r2, cw, r2h, "Copiloto LLM",
              "Modelo open source con fine-tuning que explica cada señal en lenguaje claro.")
    b += line(f"M{_n(cx[2] + cw)} {r2 + r2h / 2}H{_n(cx[3] - 4)}")
    b += card(cx[3], r2, cw, r2h, "La persona decide",
              "Human in the loop: el sistema recomienda, no ejecuta órdenes.", accent=True)

    # Fuera de alcance
    r3 = r2 + r2h + 48
    ox = cx[2]
    ow = cx[3] + cw - ox
    b += line(f"M{_n(cx[3] + cw / 2)} {r2 + r2h}V{r3 - 4}", dash="5 5")
    b += rect(ox, r3, ow, 60, "none", C["gris"], 1.25, dash="6 5")
    b += T("FUERA DEL TIF", ox + 18, r3 + 25, SANS_B, 11, C["gris"], ls=1.4)
    b += T("Ejecución en Interactive Brokers, primero en paper trading (Fase 6)", ox + 18, r3 + 45, SANS, 13, C["tinta"])
    fits("Ejecución en Interactive Brokers, primero en paper trading (Fase 6)", SANS, 13, ow - 36)
    h = r3 + 60 + 40
    return doc(h, b, "Flujo del sistema de señales")


# ---------------------------------------------------------------- metodología de estudio
def estudio():
    b = heading("Cómo estudiamos: del concepto a la evidencia en el repositorio",
                "Un ciclo por cada tema nuevo. Primero el concepto, después el código.")
    gap = 32
    n = 5
    bw = (W - 2 * M - (n - 1) * gap) / n
    bx = [M + i * (bw + gap) for i in range(n)]
    y0, bh = 156, 214
    pasos = [
        ("Entender el concepto", "Libro, curso o clase. Se arma la intuición antes de tocar el código."),
        ("Preguntar a las fuentes", "Gemini Notebook (antes NotebookLM): respuestas con citas, guías y resúmenes de audio."),
        ("Aplicarlo", "Notebook o script en el repo del TIF, con datos reales del proyecto."),
        ("Explicarlo simple", "Técnica Feynman: si no se puede explicar en palabras simples, no está entendido."),
        ("Documentarlo", "README de la fase y bitácora de decisiones, con el porqué de cada elección."),
    ]
    for i, ((t, d), x) in enumerate(zip(pasos, bx)):
        acc = i == 1
        b += rect(x, y0, bw, bh, C["rosado"] if acc else C["papel"], C["rojo"] if acc else C["linea"], 2 if acc else 1.25)
        b += T(str(i + 1), x + 20, y0 + 58, SERIF, 46, C["rojo"])
        tt, ty = TL(t, x + 20, y0 + 96, SANS_B, 16, C["tinta"], 21, bw - 40)
        b += tt
        tt, _ = TL(d, x + 20, ty + 26, SANS, 13, C["gris"], 18, bw - 40)
        b += tt
        if i < n - 1:
            b += line(f"M{_n(x + bw)} {y0 + bh / 2}H{_n(bx[i + 1] - 4)}")
    # Bucle de vuelta desde el paso 4
    ly = y0 + bh + 34
    b += line(f"M{_n(bx[3] + bw / 2)} {y0 + bh}V{ly}H{_n(bx[0] + bw / 2)}V{y0 + bh + 4}", dash="5 5")
    lab = "si algo no se puede explicar simple, se vuelve al concepto"
    b += T(lab, (bx[0] + bx[3] + bw) / 2, ly + 22, SANS, 13, C["gris"], "middle")

    # Fuentes cargadas
    fy = ly + 70
    b += T("FUENTES CARGADAS EN GEMINI NOTEBOOK", M, fy, SANS_B, 12, C["rojo"], ls=1.6)
    chips = ["Libros por fase: Malkiel, Jansen, López de Prado", "Papers y trabajos previos",
             "Diapositivas de clase (CEIA y GTI)", "Documentación técnica"]
    cxp = M
    cy = fy + 16
    for c in chips:
        w = SANS.width(c, 14) + 32
        b += rect(cxp, cy, w, 36, C["papel"], C["linea"], 1.25, rx=18)
        b += T(c, cxp + 16, cy + 23, SANS, 14, C["tinta"])
        cxp += w + 12
    if cxp - 12 > W - M:
        raise ValueError("Las fuentes no entran en una línea")
    h = cy + 36 + 40
    return doc(h, b, "Metodología de estudio")


# ---------------------------------------------------------------- metodología del proyecto
def proyecto():
    b = heading("Cómo se lleva a cabo el proyecto",
                "CRISP-DM guía el trabajo con datos, los sprints ordenan la ejecución y la vigilancia tecnológica corre todo el tiempo.")
    # Banda de sprints
    by = 136
    b += rect(M, by, W - 2 * M, 56, C["suave"], None, rx=12)
    b += T("GESTIÓN ÁGIL POR SPRINTS", M + 20, by + 34, SANS_B, 12, C["rojo"], ls=1.6)
    sx = M + 20 + SANS_B.width("GESTIÓN ÁGIL POR SPRINTS", 12, 1.6) + 24
    b += T("Backlog con épicas e historias de usuario  ·  revisión y retrospectiva al cierre de cada sprint",
           sx, by + 34, SANS, 14, C["tinta"])

    gap, n = 20, 6
    bw = (W - 2 * M - (n - 1) * gap) / n
    bx = [M + i * (bw + gap) for i in range(n)]
    y0, bh = 232, 156
    etapas = [("Comprensión del negocio", "Fase 1"), ("Comprensión de los datos", "Fase 2"),
              ("Preparación de los datos", "Fases 2 y 3"), ("Modelado", "Fase 3"),
              ("Evaluación", "Fase 4"), ("Despliegue", "Fases 5 y 6")]
    b += T("CICLO CRISP-DM  ·  CADA ETAPA CON SU FASE DE LA HOJA DE RUTA", M, y0 - 14, SANS_B, 12, C["gris"], ls=1.4)
    for i, ((t, fase), x) in enumerate(zip(etapas, bx)):
        b += rect(x, y0 + 8, bw, bh, C["papel"], C["linea"], 1.25)
        b += T(f"0{i + 1}", x + 16, y0 + 36, SANS_B, 12, C["rojo"], ls=1.2)
        tt, _ = TL(t, x + 16, y0 + 68, SERIF, 21, C["tinta"], 25, bw - 32)
        b += tt
        pw = SANS_B.width(fase, 12) + 20
        b += rect(x + 16, y0 + 8 + bh - 40, pw, 24, C["suave"], None, rx=12)
        b += T(fase, x + 26, y0 + 8 + bh - 23, SANS_B, 12, C["tinta"])
        if i < n - 1:
            b += line(f"M{_n(x + bw)} {y0 + 8 + bh / 2}H{_n(bx[i + 1] - 3)}")
    # Bucle de iteración
    bot = y0 + 8 + bh
    ly = bot + 34
    b += line(f"M{_n(bx[4] + bw / 2)} {bot}V{ly}H{_n(bx[0] + bw / 2)}V{bot + 4}", dash="5 5")
    b += T("si la evaluación no alcanza, se vuelve al planteo del problema",
           (bx[0] + bx[4] + bw) / 2, ly + 22, SANS, 13, C["gris"], "middle")
    # Banda de vigilancia
    vy = ly + 52
    b += rect(M, vy, W - 2 * M, 56, C["suave"], None, rx=12)
    b += T("VIGILANCIA TECNOLÓGICA CONTINUA", M + 20, vy + 34, SANS_B, 12, C["rojo"], ls=1.6)
    vx = M + 20 + SANS_B.width("VIGILANCIA TECNOLÓGICA CONTINUA", 12, 1.6) + 24
    b += T("Patentes, competidores, proyectos abiertos y alertas sobre el estado del arte (GTI)",
           vx, vy + 34, SANS, 14, C["tinta"])
    h = vy + 56 + 40
    return doc(h, b, "Metodología del proyecto")


# ---------------------------------------------------------------- hoja de ruta del curso
PASOS_CURSO = [
    # (sprint, título, cuerpo)
    (1, "Definir el problema", "Un párrafo: los bancos no tienen cómo ofrecer asesoría de inversión automatizada sobre las billeteras de sus clientes."),
    (1, "Estudio de viabilidad", "Dos o tres robo-advisors reales y las cinco preguntas de la cátedra. Ubicar el diferencial: eventos cyber."),
    (2, "Consulta legal", "Qué regula ofrecer señales y conectarse a billeteras, antes de escribir código."),
    (2, "Arquitectura segura", "El modelo propone y un motor de políticas determinista valida límites, lista blanca y botón de corte."),
    (3, "Motor de señales", "Reusar el pipeline del TIF: FinBERT, eventos cyber, XGBoost y Kelly fraccional. BUY, SELL o HOLD con probabilidad calibrada."),
    (3, "Conexión con billeteras", "Una billetera en entorno de pruebas, con consentimiento y permisos acotados. Sin fondos reales."),
    (4, "Sitio web mínimo", "Perfil de riesgo, señal explicada por el copiloto y aprobación de la persona. Prototipo con Antigravity."),
    (4, "Validación y propuesta a bancos", "Validación temporal del TIF, pruebas en ciclos cortos y propuesta de valor, riesgos y costo."),
]
SPRINTS_CURSO = {1: "SPRINT 1  ·  SEMANAS 1–2", 2: "SPRINT 2  ·  SEMANAS 3–4",
                 3: "SPRINT 3  ·  SEMANAS 5–6", 4: "SPRINT 4  ·  SEMANAS 7–8"}


def curso():
    b = heading("Del TIF a un robo-advisor para bancos, en ocho pasos",
                "Hoja de ruta del curso IA aplicado a FinTech  ·  cuatro sprints de dos semanas (estimado)")
    gap, n = 24, 4
    cw = (W - 2 * M - (n - 1) * gap) / n
    cx = [M + i * (cw + gap) for i in range(n)]
    ctitle, cbody = 15, 13

    def alto(t, d):
        nt = len(wrap(t, SANS_B, ctitle, cw - 36))
        nb = len(wrap(d, SANS, cbody, cw - 36))
        return 24 + nt * 20 + 6 + nb * 18 + 22

    h_card = max(alto(t, d) for _, t, d in PASOS_CURSO)
    y0 = 180
    paso = 0
    for s in range(1, 5):
        x = cx[s - 1]
        b += T(SPRINTS_CURSO[s], x, y0 - 18, SANS_B, 12, C["rojo"], ls=1.6)
        b += f'<line x1="{_n(x)}" x2="{_n(x + cw)}" y1="{y0 - 6}" y2="{y0 - 6}" stroke="{C["rojo"]}" stroke-width="2"/>'
        y = y0 + 8
        for sp, t, d in [p for p in PASOS_CURSO if p[0] == s]:
            paso += 1
            ultimo = paso == len(PASOS_CURSO)
            b += card(x, y, cw, h_card, f"{paso} · {t}", d, accent=ultimo, tsize=ctitle)
            y += h_card + 16
    fin = y0 + 8 + 2 * (h_card + 16) + 12
    # Fuera de alcance
    b += rect(M, fin, W - 2 * M, 60, "none", C["gris"], 1.25, dash="6 5")
    b += T("FUERA DEL ALCANCE", M + 18, fin + 25, SANS_B, 11, C["gris"], ls=1.4)
    txt = "Dinero real, trading de alta frecuencia y licencias propias. La persona siempre decide."
    fits(txt, SANS, 13, W - 2 * M - 36)
    b += T(txt, M + 18, fin + 45, SANS, 13, C["tinta"])
    return doc(fin + 60 + 40, b, "Hoja de ruta del curso en ocho pasos y cuatro sprints")


# ---------------------------------------------------------------- cabeceras de fase
def cabecera(f):
    h = 232
    num = f"0{f['n']}"
    b = T(num, M, 176, SERIF, 140, C["rojo"])
    x2 = M + SERIF.width(num, 140) + 44
    b += f'<line x1="{_n(x2 - 22)}" x2="{_n(x2 - 22)}" y1="64" y2="176" stroke="{C["linea"]}" stroke-width="1.25"/>'
    b += T(f"FASE {num}  ·  {f['periodo'].upper()}", x2, 82, SANS_B, 13, C["rojo"], ls=2)
    fits(f["nombre"], SERIF, 46, W - M - x2 - 180)
    b += T(f["nombre"], x2, 138, SERIF, 46, C["tinta"])
    tt, _ = TL(f["objetivo"], x2, 174, SANS, 17, C["gris"], 22, W - M - x2 - 160)
    b += tt
    b += pill(f["estado"], W - M, 62, "end")
    # Progreso
    for i, g in enumerate(FASES):
        cx = W - M - 8 - (5 - i) * 22
        if g["estado"] == "Completado":
            b += f'<circle cx="{cx}" cy="176" r="6" fill="{C["rojo"]}"/>'
        elif g["estado"] == "En curso":
            b += f'<circle cx="{cx}" cy="176" r="5.5" fill="{C["papel"]}" stroke="{C["rojo"]}" stroke-width="2"/>'
        else:
            b += f'<circle cx="{cx}" cy="176" r="5.5" fill="none" stroke="{C["linea"]}" stroke-width="2"/>'
        if g is f:
            b += f'<circle cx="{cx}" cy="176" r="10" fill="none" stroke="{C["tinta"]}" stroke-width="1.25"/>'
    return doc(h, b, f"Fase {num}: {f['nombre']}")


def generar(sufijo=""):
    piezas = {
        f"banner{sufijo}.svg": banner(),
        f"hoja-de-ruta{sufijo}.svg": roadmap(),
        f"flujo-sistema{sufijo}.svg": flujo(),
        f"metodologia-estudio{sufijo}.svg": estudio(),
        f"metodologia-proyecto{sufijo}.svg": proyecto(),
        f"hoja-de-ruta-curso{sufijo}.svg": curso(),
    }
    for f in FASES:
        piezas[f"fase-0{f['n']}{sufijo}.svg"] = cabecera(f)
    return piezas


def main():
    os.makedirs(OUT, exist_ok=True)
    tema("claro")
    piezas = generar()
    tema("oscuro")
    piezas.update(generar("-oscuro"))
    tema("claro")
    for name, svg in piezas.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
            fh.write(svg)
        print(f"{name:28s} {len(svg) / 1024:7.1f} KB")
    if "--png" in sys.argv:
        import cairosvg
        dest = sys.argv[sys.argv.index("--png") + 1]
        os.makedirs(dest, exist_ok=True)
        for name, svg in piezas.items():
            cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(dest, name.replace(".svg", ".png")), scale=1)


if __name__ == "__main__":
    main()
