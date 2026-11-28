"""Descomprime los zips mensuales de la GEIH y deja un solo archivo con lo estrictamente necesario:
personas de 57+ años (o que reportan Colombia Mayor), con las 8 variables que usa el análisis.
Salida: datos/geih/geih_compacto.csv.gz"""
import pandas as pd
from config import ANIOS, DATOS
from paso02_geih import ID, EDAD, SEXO, DPTO, PESO, PENSION, COL_MAYOR, _abrir, _leer

GATE = "P7495"
VARS = ["anio", "mes", "DPTO", EDAD, SEXO, PESO, GATE, PENSION, COL_MAYOR]


def main():
    partes = []
    for anio in ANIOS:
        zips = sorted((DATOS / "geih" / str(anio)).glob("*.zip"))
        for z in zips:
            with _abrir(z) as zz:
                a = _leer(zz, "generales", ID + [EDAD, SEXO, DPTO, PESO])
                b = _leer(zz, "otros ingresos", ID + [GATE, PENSION, COL_MAYOR])
            m = a.merge(b, on=ID, how="left")
            for c in [EDAD, SEXO, DPTO, PESO, GATE, PENSION, COL_MAYOR]:
                m[c] = pd.to_numeric(m[c].astype("string").str.replace(",", ".", regex=False), errors="coerce").astype("float64")
            m = m[(m[EDAD] >= 57) | (m[COL_MAYOR] == 1)].copy()
            m["anio"], m["mes"] = anio, z.stem
            partes.append(m[VARS])
            print(anio, z.name, len(m))
    out = pd.concat(partes, ignore_index=True)
    out.to_csv(DATOS / "geih" / "geih_compacto.csv.gz", index=False, compression="gzip")
    print("filas:", len(out), "-> datos/geih/geih_compacto.csv.gz")


if __name__ == "__main__":
    main()
