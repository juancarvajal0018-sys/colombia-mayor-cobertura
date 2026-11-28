"""Parámetros del proyecto. Todo lo que cambia entre corridas vive aquí."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
DATOS = RAIZ / "datos"
SALIDAS = RAIZ / "salidas"
for _d in (DATOS / "pqr", DATOS / "geih", DATOS / "dane", DATOS / "geo", SALIDAS):
    _d.mkdir(parents=True, exist_ok=True)

ANIOS = [2022, 2023, 2024, 2025]            # años del análisis departamental
EDAD_MUJER, EDAD_HOMBRE = 57, 62             # edad de pensión
# Departamentos "nuevos": la GEIH solo cubre sus ciudades capitales, así que no hay representatividad departamental
NUEVOS = ["81", "85", "86", "88", "91", "94", "95", "97", "99"]

# Catálogos de microdatos DANE (GEIH por año)
GEIH_CATALOGO = {2022: 771, 2023: 782, 2024: 819, 2025: 853}

URLS = {
    "proy_dep": "https://www.dane.gov.co/files/censo2018/proyecciones-de-poblacion/Departamental/PPED-AreaSexoEdadDep-2018-2050_VP.xlsx",
    "proy_mun": "https://www.dane.gov.co/files/censo2018/proyecciones-de-poblacion/Municipal/PPED-AreaSexoEdadMun-2018-2042_VP.xlsx",
    "ipm_mun": "https://www.dane.gov.co/files/investigaciones/condiciones_vida/pobreza/2018/informacion-censal/anexo-censal-pobreza-municipal-2018.xlsx",
    "geo_dep": "https://raw.githubusercontent.com/caticoa3/colombia_mapa/master/co_2018_MGN_DPTO_POLITICO.geojson",
    "pobreza_dep": "https://www.dane.gov.co/files/operaciones/PM/anex-PMDepartamental-2025.xlsx",
    "pobreza_pagina": "https://www.dane.gov.co/index.php/estadisticas-por-tema/pobreza-y-condiciones-de-vida/pobreza-monetaria",
    "microdatos": "https://microdatos.dane.gov.co/index.php/catalog/{cat}/get-microdata",
}
