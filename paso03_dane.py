"""Lee proyecciones de población y pobreza (DANE) ya descargadas en datos/dane.
Salidas: salidas/poblacion_depto_anio.csv (cod_depto, anio, pob_epp) y salidas/pobreza_depto_anio.csv (cod_depto, anio, pobreza)."""
import re
import unicodedata
import pandas as pd
from config import DATOS, SALIDAS, ANIOS, EDAD_MUJER, EDAD_HOMBRE

DANE = DATOS / "dane"


def _norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9_]", "", s)


def poblacion():
    ruta = DANE / "proyecciones_departamental.xlsx"
    if not ruta.exists():
        print("  (sin proyecciones DANE: se usará la población en edad de pensión implícita en la GEIH)")
        return None
    xl = pd.ExcelFile(ruta)
    for hoja in xl.sheet_names:
        crudo = xl.parse(hoja, header=None, nrows=30)
        for i in range(len(crudo)):
            fila = [_norm(c) for c in crudo.iloc[i]]
            if any(c.startswith("hombres_") for c in fila):
                df = xl.parse(hoja, header=i)
                df.columns = [_norm(c) for c in df.columns]
                col_dep = next(c for c in df.columns if c in ("dp", "dpto", "coddpto", "dpcod"))
                col_anio = next(c for c in df.columns if c in ("ano", "anio", "year"))
                col_area = next((c for c in df.columns if c.startswith("area")), None)
                if col_area:
                    df = df[df[col_area].map(_norm).str.contains("total")]
                df["cod_depto"] = df[col_dep].astype(float).astype(int).astype(str).str.zfill(2)
                m = [c for c in df.columns if c.startswith("mujeres_") and int(re.findall(r"\d+", c)[0]) >= EDAD_MUJER]
                h = [c for c in df.columns if c.startswith("hombres_") and int(re.findall(r"\d+", c)[0]) >= EDAD_HOMBRE]
                df["pob_epp"] = df[m + h].sum(axis=1)
                out = df.rename(columns={col_anio: "anio"})[["cod_depto", "anio", "pob_epp"]]
                return out[out.anio.isin(ANIOS)]
    raise ValueError("No se reconoció la estructura del archivo de proyecciones")


def pobreza():
    ruta = DANE / "pobreza_depto.csv"
    if not ruta.exists():
        print("  (sin pobreza departamental: ver README, paso manual)")
        return None
    df = pd.read_csv(ruta, dtype={"cod_depto": str})
    df["cod_depto"] = df.cod_depto.str.zfill(2)
    return df[["cod_depto", "anio", "pobreza"]]


def main():
    p = poblacion()
    if p is not None:
        p.to_csv(SALIDAS / "poblacion_depto_anio.csv", index=False)
    q = pobreza()
    if q is not None:
        q.to_csv(SALIDAS / "pobreza_depto_anio.csv", index=False)


if __name__ == "__main__":
    main()
