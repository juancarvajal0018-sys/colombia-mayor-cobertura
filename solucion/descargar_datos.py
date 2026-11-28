"""Descarga lo que se pueda de forma automática. Lo que falle queda listado con instrucciones manuales."""
import re
import requests
from config import DATOS, URLS, GEIH_CATALOGO

H = {"User-Agent": "Mozilla/5.0"}


def bajar(url, destino):
    if destino.exists() and destino.stat().st_size > 0:
        print("ya existe:", destino.name)
        return True
    try:
        r = requests.get(url, headers=H, timeout=120, stream=True)
        r.raise_for_status()
        with open(destino, "wb") as f:
            for c in r.iter_content(1 << 20):
                f.write(c)
        print("ok:", destino.name)
        return True
    except Exception as e:
        print("FALLÓ:", destino.name, "->", e)
        destino.unlink(missing_ok=True)
        return False


def limpiar(nombre):
    return re.sub(r"\s+", "_", nombre.strip())


def geih_listado():
    """Lee de cada catálogo (nombre del zip, URL de descarga). Los años ya completos (12 zips) se omiten."""
    out = {}
    if (DATOS / "geih" / "geih_compacto.csv.gz").exists():
        print("GEIH: ya existe geih_compacto.csv.gz, no hace falta bajar los zips mensuales")
        return out
    for anio, cat in GEIH_CATALOGO.items():
        if len(list((DATOS / "geih" / str(anio)).glob("*.zip"))) >= 12:
            print("GEIH", anio, "ya está completa")
            continue
        html = requests.get(URLS["microdatos"].format(cat=cat), headers=H, timeout=60).text
        pares = re.findall(r"mostrarModal\('([^']+)'\s*,\s*'([^']+?)\s*'\)", html)
        out[anio] = list(dict(pares).items())
        print("GEIH", anio, ":", len(out[anio]), "archivos en el catálogo")
    return out


def bajar_zip(url, destino):
    if destino.exists() and destino.stat().st_size > 0:
        return True
    try:
        r = requests.get(url, headers=H, timeout=300, stream=True)
        if "zip" not in r.headers.get("Content-Type", "").lower() and "octet" not in r.headers.get("Content-Type", "").lower():
            print("requiere paso manual (captcha):", destino.name)
            return False
        with open(destino, "wb") as f:
            for c in r.iter_content(1 << 20):
                f.write(c)
        print("ok:", destino.name)
        return True
    except Exception as e:
        print("FALLÓ:", destino.name, "->", e)
        return False


def escribir_pagina(pendientes):
    """El DANE protege la descarga con reCAPTCHA. Se arma una página con todos los enlaces para bajarlos con un clic cada uno."""
    filas = []
    for anio, items in pendientes.items():
        for nombre, url in items:
            if not (DATOS / "geih" / str(anio) / limpiar(nombre)).exists():
                filas.append(f"<tr><td>{anio}</td><td><a href='{url}' target='_blank'>{nombre}</a></td></tr>")
    ruta = DATOS / "geih" / "descargas_geih.html"
    ruta.write_text("<meta charset='utf-8'><h2>GEIH pendiente</h2><p>Abre cada enlace, resuelve el captcha y descarga. Luego corre <code>python organizar_geih.py</code>.</p><table>" + "".join(filas) + "</table>", encoding="utf-8")
    print("\nAbre esta página y descarga los archivos:", ruta)


def main():
    fallos = []
    pares = [(URLS["proy_dep"], DATOS / "dane" / "proyecciones_departamental.xlsx"),
             (URLS["proy_mun"], DATOS / "dane" / "proyecciones_municipal.xlsx"),
             (URLS["ipm_mun"], DATOS / "dane" / "ipm_municipal_2018.xlsx"),
             (URLS["pobreza_dep"], DATOS / "dane" / "pobreza_departamental.xlsx"),
             (URLS["geo_dep"], DATOS / "geo" / "co_2018_MGN_DPTO_POLITICO.geojson")]
    for u, d in pares:
        if not bajar(u, d):
            fallos.append((u, d))
    print("\nGEIH: se leen del catálogo los enlaces de cada mes y se intenta la descarga directa.")
    pendientes = geih_listado()
    for anio, items in pendientes.items():
        carpeta = DATOS / "geih" / str(anio)
        carpeta.mkdir(parents=True, exist_ok=True)
        for nombre, url in items:
            destino = carpeta / limpiar(nombre)
            if not bajar_zip(url, destino):
                fallos.append((url, destino))
    if any(d.suffix == ".zip" for _, d in fallos):
        escribir_pagina(pendientes)
    if fallos:
        print("\nDescarga manual pendiente:")
        for u, d in fallos:
            print(" -", u, "->", d)


if __name__ == "__main__":
    main()
