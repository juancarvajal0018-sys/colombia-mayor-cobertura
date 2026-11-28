"""Paso 3. Lee lo descargado del DANE en datos/dane y deja tablas limpias en salidas/:
  poblacion_depto_anio.csv   cod_depto, anio, pob_epp        (proyecciones: mujeres 57+, hombres 62+)
  pobreza_depto_anio.csv     cod_depto, anio, pobreza        (pobreza monetaria, GEIH-DANE)
  poblacion_mun_anio.csv     cod_dane, anio, pob_epp_mun     (proyecciones municipales, misma edad)
  ipm_municipal.csv          cod_dane, ipm                   (IPM del censo 2018)
"""
import re
import unicodedata
import pandas as pd
from openpyxl import load_workbook
from config import DATOS, SALIDAS, ANIOS, EDAD_MUJER, EDAD_HOMBRE

DANE = DATOS / "dane"
HOJA_POBLACION = {"depto": "PobDepartamentalxÁreaSexoEdad", "mun": "PobMunicipalxÁreaSexoEdad"}
COD_DEPTO = {"antioquia": "05", "atlantico": "08", "bogota d.c.": "11", "bolivar": "13", "boyaca": "15", "caldas": "17",
             "caqueta": "18", "cauca": "19", "cesar": "20", "choco": "27", "cordoba": "23", "cundinamarca": "25", "huila": "41",
             "la guajira": "44", "magdalena": "47", "meta": "50", "narino": "52", "norte de santander": "54", "quindio": "63",
             "risaralda": "66", "santander": "68", "sucre": "70", "tolima": "73", "valle del cauca": "76"}


def _sin_tildes(s):
    return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().strip().lower()


def _columnas_edad(cabecera):
    """Índices de las columnas 'Mujeres N años' (N >= 57) y 'Hombres N años' (N >= 62)."""
    idx = []
    for j, c in enumerate(cabecera):
        m = re.match(r"^(hombres|mujeres)\s+(\d+)", _sin_tildes(c))
        if m and int(m.group(2)) >= (EDAD_HOMBRE if m.group(1) == "hombres" else EDAD_MUJER):
            idx.append(j)
    return idx


def _poblacion(archivo, hoja, col_cod, col_anio, col_area):
    """Recorre la hoja en modo lectura (el archivo municipal pesa >100 MB) y suma la población en edad de pensión."""
    wb = load_workbook(archivo, read_only=True, data_only=True)
    filas = wb[hoja].iter_rows(values_only=True)
    cab, out = None, []
    for fila in filas:
        if cab is None:
            if fila and fila[0] == "DP":
                cab = next(filas)            # la fila siguiente trae 'Hombres 0 años', 'Mujeres 0 años'...
                idx = _columnas_edad(cab)
            continue
        if fila[col_area] is None or _sin_tildes(fila[col_area]) != "total" or int(fila[col_anio]) not in ANIOS:
            continue
        out.append((str(fila[col_cod]).zfill(5 if col_cod == 2 else 2), int(fila[col_anio]), sum(float(fila[j] or 0) for j in idx)))
    wb.close()
    return out


def poblacion():
    a = DANE / "proyecciones_departamental.xlsx"
    if not a.exists():
        print("  (sin proyecciones departamentales: ejecuta descargar_datos.py)")
        return None
    d = pd.DataFrame(_poblacion(a, HOJA_POBLACION["depto"], 0, 2, 3), columns=["cod_depto", "anio", "pob_epp"])
    d.to_csv(SALIDAS / "poblacion_depto_anio.csv", index=False)
    return d


def poblacion_municipal():
    a = DANE / "proyecciones_municipal.xlsx"
    if not a.exists():
        return None
    d = pd.DataFrame(_poblacion(a, HOJA_POBLACION["mun"], 2, 4, 5), columns=["cod_dane", "anio", "pob_epp_mun"])
    d.to_csv(SALIDAS / "poblacion_mun_anio.csv", index=False)
    return d


def pobreza():
    """Pobreza monetaria por departamento (anexo del DANE). Si el xlsx no está, usa datos/dane/pobreza_depto.csv."""
    a = DANE / "pobreza_departamental.xlsx"
    if a.exists():
        raw = pd.read_excel(a, sheet_name="Pobreza Monetaria Act.Met.", header=None)
        fila_anios = raw.index[raw[1].astype(str).str.fullmatch(r"2021(\.0)?")][0]
        anios = [int(float(v)) for v in raw.iloc[fila_anios, 1:6]]
        filas = []
        for i in range(fila_anios + 1, len(raw)):
            nombre = _sin_tildes(raw.iloc[i, 0])
            if nombre.startswith("total"):
                break
            for a_, v in zip(anios, raw.iloc[i, 1:6]):
                filas.append((COD_DEPTO[nombre], a_, float(v) / 100))
        d = pd.DataFrame(filas, columns=["cod_depto", "anio", "pobreza"])
    elif (DANE / "pobreza_depto.csv").exists():
        d = pd.read_csv(DANE / "pobreza_depto.csv", dtype={"cod_depto": str})
    else:
        print("  (sin pobreza departamental)")
        return None
    d = d[d.anio.isin(ANIOS)]
    d.to_csv(SALIDAS / "pobreza_depto_anio.csv", index=False)
    return d


def ipm_municipal():
    a = DANE / "ipm_municipal_2018.xlsx"
    if not a.exists():
        return None
    d = pd.read_excel(a, sheet_name="2_IPM Mpio y Dpt", dtype={"ID": str})
    d = d.rename(columns={"ID": "cod_dane", "IPM Municipal": "ipm"})[["cod_dane", "ipm"]].dropna()
    d = d[d.cod_dane.str.len() == 5]                       # quita filas de departamentos
    d["ipm"] = pd.to_numeric(d.ipm, errors="coerce") / 100
    d.to_csv(SALIDAS / "ipm_municipal.csv", index=False)
    return d


def main():
    for f in (poblacion, pobreza, ipm_municipal, poblacion_municipal):
        r = f()
        print(f"  {f.__name__}: {'—' if r is None else len(r)} filas")


if __name__ == "__main__":
    main()
