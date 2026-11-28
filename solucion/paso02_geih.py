"""Paso 2. GEIH: por departamento y año calcula
  - población en edad de pensión (mujeres 57+, hombres 62+), ponderada
  - proporción que recibe pensión (P7500S2 == 1), con coeficiente de variación aproximado
  - personas que reportan ayuda de Colombia Mayor (P1661S3 == 1), para validar el PQR
Entradas: datos/geih/<año>/*.zip (un zip por mes del DANE). Salida: salidas/geih_depto_anio.csv
"""
import io
import re
import zipfile
import numpy as np
import pandas as pd
from config import ANIOS, DATOS, EDAD_HOMBRE, EDAD_MUJER, SALIDAS

ID = ["DIRECTORIO", "SECUENCIA_P", "ORDEN"]
EDAD, SEXO, DPTO, PESO = "P6040", "P3271", "DPTO", "FEX_C18"      # P3271: 1 hombre, 2 mujer
PENSION, COL_MAYOR = "P7500S2", "P1661S3"                          # P7500S2: 1 sí, 2 no (vacío si P7495 = no)


def _abrir(ruta):
    """Abre el zip mensual. Algunos meses traen el CSV dentro de un zip anidado (CSV.zip)."""
    z = zipfile.ZipFile(ruta)
    if not any(n.lower().endswith(".csv") for n in z.namelist()):
        anidado = next(n for n in z.namelist() if re.search(r"csv[^/]*\.zip$", n.lower()))
        z = zipfile.ZipFile(io.BytesIO(z.read(anidado)))
    return z


def _leer(z, clave, cols):
    nombre = next(n for n in z.namelist() if clave in n.lower() and n.lower().endswith(".csv"))
    cabecera = z.open(nombre).readline().decode("latin1")
    sep = ";" if cabecera.count(";") > cabecera.count(",") else ","     # algunos meses (p. ej. enero 2022) vienen separados por coma
    return pd.read_csv(z.open(nombre), sep=sep, encoding="latin1", low_memory=False, dtype=str,
                       usecols=lambda c: c in cols)


def mes(ruta):
    with _abrir(ruta) as z:
        a = _leer(z, "generales", ID + [EDAD, SEXO, DPTO, PESO])
        b = _leer(z, "otros ingresos", ID + [PENSION, COL_MAYOR])
    m = a.merge(b, on=ID, how="left")
    for c in [EDAD, SEXO, DPTO, PESO, PENSION, COL_MAYOR]:        # todo se leyó como texto: el decimal puede venir con coma o punto
        m[c] = pd.to_numeric(m[c].astype("string").str.replace(",", ".", regex=False), errors="coerce").astype("float64")
    m["en_edad"] = ((m[SEXO] == 2) & (m[EDAD] >= EDAD_MUJER)) | ((m[SEXO] == 1) & (m[EDAD] >= EDAD_HOMBRE))
    m["con_pension"] = (m[PENSION] == 1).astype(int)
    m["cm"] = (m[COL_MAYOR] == 1).astype(int)
    m["cod_depto"] = m[DPTO].astype(int).astype(str).str.zfill(2)
    return m[["cod_depto", PESO, "en_edad", "con_pension", "cm"]]


def resumen(g):
    e = g[g.en_edad]
    sw = e["w"].sum()
    p = (e.con_pension * e["w"]).sum() / sw
    n_ef = sw ** 2 / (e["w"] ** 2).sum()                        # tamaño efectivo de Kish
    return pd.Series({
        "pob_epp_geih": sw,
        "p_pension": p,
        "n_obs": len(e),
        "cv": np.sqrt(p * (1 - p) / n_ef) / p if p > 0 else np.nan,
        "cm_geih": (g.cm * g["w"]).sum(),                          # todas las edades
        "cm_geih_epp": (e.cm * e["w"]).sum(),                      # solo en edad de pensión
    })


def main():
    """Usa datos/geih/geih_compacto.csv.gz (paso02a). Si no existe, lo crea a partir de los zips."""
    ruta = DATOS / "geih" / "geih_compacto.csv.gz"
    if not ruta.exists():
        import paso02a_compactar_geih
        paso02a_compactar_geih.main()
    d = pd.read_csv(ruta)
    d["cod_depto"] = d[DPTO].astype(int).astype(str).str.zfill(2)
    d["en_edad"] = ((d[SEXO] == 2) & (d[EDAD] >= EDAD_MUJER)) | ((d[SEXO] == 1) & (d[EDAD] >= EDAD_HOMBRE))
    d["con_pension"] = (d[PENSION] == 1).astype(int)
    d["cm"] = (d[COL_MAYOR] == 1).astype(int)
    filas = []
    for anio, g in d.groupby("anio"):
        n = g["mes"].nunique()
        g = g.assign(w=g[PESO] / n)                              # al juntar meses, el factor se divide por el número de meses
        res = g.groupby("cod_depto").apply(resumen, include_groups=False).reset_index()
        res["anio"], res["n_meses"] = anio, n
        filas.append(res)
        print(f"GEIH {anio}: {n} meses")
    out = pd.concat(filas, ignore_index=True)
    out.to_csv(SALIDAS / "geih_depto_anio.csv", index=False)
    return out


if __name__ == "__main__":
    main()
