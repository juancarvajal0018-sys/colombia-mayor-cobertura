"""Mueve los zips de la GEIH que bajaste (carpeta Descargas) a datos/geih/<año>/ según el nombre del archivo."""
import re
import shutil
from pathlib import Path
import requests
from config import DATOS, URLS, GEIH_CATALOGO
from descargar_datos import limpiar, H


def main(origen=Path.home() / "Downloads"):
    nombres = {}
    for anio, cat in GEIH_CATALOGO.items():
        html = requests.get(URLS["microdatos"].format(cat=cat), headers=H, timeout=60).text
        for n, _ in re.findall(r"mostrarModal\('([^']+)'\s*,\s*'([^']+?)\s*'\)", html):
            nombres.setdefault(limpiar(n), anio)
    movidos = 0
    for z in origen.glob("*.zip"):
        base = re.sub(r"_\(\d+\)(?=\.zip$)", "", limpiar(z.name))
        if base in nombres:
            destino = DATOS / "geih" / str(nombres[base])
            destino.mkdir(parents=True, exist_ok=True)
            shutil.move(str(z), destino / base)
            movidos += 1
            print("movido:", z.name, "->", destino.name)
    print(movidos, "archivos organizados")


if __name__ == "__main__":
    main()
