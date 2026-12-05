"""Arma la versión estática del prototipo para GitHub Pages.

La página corre el mismo código Python de `src/` dentro del navegador con Pyodide,
así que no hace falta servidor.

Uso, desde la carpeta prototipo/:
    python build_site.py --salida _site --pyodide /ruta/a/pyodide
Después se puede probar con:
    python -m http.server -d _site 8000
"""

import argparse
import json
import shutil
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent

# Solo lo que corre en el navegador: el núcleo, el servicio de la API y los datos.
CODIGO = ["src/__init__.py", "src/api/__init__.py", "src/api/servicio.py",
          *sorted(str(p.relative_to(AQUI)) for p in (AQUI / "src/core").glob("*.py")),
          "data/precios.csv", "data/eventos_cyber.csv"]

ARCHIVOS_PYODIDE = ["pyodide.js", "pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm",
                    "python_stdlib.zip", "pyodide-lock.json"]


def armar(salida: Path, pyodide: Path | None) -> None:
    if salida.exists():
        shutil.rmtree(salida)
    (salida / "py").mkdir(parents=True)

    shutil.copy(AQUI / "src/web/index.html", salida / "index.html")
    (salida / ".nojekyll").touch()

    shutil.copytree(RAIZ / "assets/fonts", salida / "fonts")

    for rel in CODIGO:
        destino = salida / "py" / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(AQUI / rel, destino)
    (salida / "py/manifest.json").write_text(json.dumps(CODIGO, indent=2), encoding="utf-8")

    if pyodide is not None:
        (salida / "pyodide").mkdir()
        for nombre in ARCHIVOS_PYODIDE:
            shutil.copy(pyodide / nombre, salida / "pyodide" / nombre)

    print(f"Sitio armado en {salida} ({len(CODIGO)} archivos de código y datos"
          f"{', con Pyodide' if pyodide else ', sin Pyodide'}).")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--salida", type=Path, default=AQUI / "_site")
    a.add_argument("--pyodide", type=Path, help="carpeta con los archivos de Pyodide (paquete npm 'pyodide')")
    args = a.parse_args()
    armar(args.salida.resolve(), args.pyodide.resolve() if args.pyodide else None)
