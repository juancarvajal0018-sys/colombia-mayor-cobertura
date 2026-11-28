"""Descarga lo que se pueda de forma automática. Lo que falle queda listado con instrucciones manuales."""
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


def main():
    fallos = []
    pares = [(URLS["proy_dep"], DATOS / "dane" / "proyecciones_departamental.xlsx"),
             (URLS["proy_mun"], DATOS / "dane" / "proyecciones_municipal.xlsx"),
             (URLS["ipm_mun"], DATOS / "dane" / "ipm_municipal_2018.xlsx"),
             (URLS["geo_dep"], DATOS / "geo" / "co_2018_MGN_DPTO_POLITICO.geojson")]
    for u, d in pares:
        if not bajar(u, d):
            fallos.append((u, d))
    print("\nGEIH: el DANE exige aceptar términos en el catálogo; la descarga directa puede fallar.")
    for anio, cat in GEIH_CATALOGO.items():
        carpeta = DATOS / "geih" / str(anio)
        carpeta.mkdir(parents=True, exist_ok=True)
        if any(carpeta.glob("*.zip")):
            print("GEIH", anio, "ya está")
            continue
        fallos.append((f"https://microdatos.dane.gov.co/index.php/catalog/{cat}/get-microdata", carpeta))
    if fallos:
        print("\nDescarga manual pendiente:")
        for u, d in fallos:
            print(" -", u, "->", d)


if __name__ == "__main__":
    main()
