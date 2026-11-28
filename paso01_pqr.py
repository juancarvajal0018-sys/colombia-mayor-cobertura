"""Paso 1. Limpia el PQR de Prosperidad Social y deja los beneficiarios de Colombia Mayor por municipio y año.

Entradas (datos/pqr/): el Excel 'Detallado' (hoja CM, 2020-2025 por pago) y el 'Anexo' (hoja Colombia Mayor, 2025 por ciclo).
Salidas (salidas/): beneficiarios_municipio_anio.csv y beneficiarios_depto_anio.csv
Definición de beneficiarios por año:
  2020-2022 -> promedio de los 12 pagos (Detallado)
  2023-2024 -> total anual (Detallado; solo existe ese dato)
  2025      -> promedio de los ciclos 1 a 11 (Anexo, 'beneficiarios programados'); el ciclo 12 se guarda aparte porque el programa se amplió
"""
import pandas as pd
from config import DATOS, SALIDAS


def _archivo(prefijo):
    hallados = sorted((DATOS / "pqr").glob(f"{prefijo}*.xlsx"))
    if not hallados:
        raise FileNotFoundError(f"Falta el archivo del PQR que empieza por '{prefijo}' en {DATOS / 'pqr'}")
    return hallados[0]


def _cod(serie):
    return pd.to_numeric(serie).astype(int).astype(str).str.zfill(5)


def detallado():
    raw = pd.read_excel(_archivo("Detallado"), sheet_name="CM", header=None)
    anio, pago, var = raw.iloc[4].ffill(), raw.iloc[5].ffill(), raw.iloc[6]
    datos = raw.iloc[7:].copy()
    datos = datos[datos[0].notna()]                      # quita la fila de totales nacionales
    ident = pd.DataFrame({"cod_dane": _cod(datos[0]), "departamento": datos[1].values, "municipio": datos[2].values})
    filas = []
    for j in range(6, raw.shape[1], 2):
        if pd.isna(anio[j]) or "Número de beneficiarios" not in str(var[j]):
            continue
        t = ident.copy()
        t["anio"], t["pago"] = int(anio[j]), str(pago[j])
        t["beneficiarios"] = pd.to_numeric(datos[j], errors="coerce").values
        filas.append(t)
    det = pd.concat(filas, ignore_index=True)
    det["es_total"] = det["pago"].str.startswith("Total")
    prom = (det[~det.es_total & det.anio.isin([2020, 2021, 2022])]
            .groupby(["cod_dane", "anio"], as_index=False)["beneficiarios"].mean()
            .assign(metodo="promedio de pagos"))
    tot = (det[det.es_total & det.anio.isin([2023, 2024])][["cod_dane", "anio", "beneficiarios"]]
           .assign(metodo="total anual"))
    return pd.concat([prom, tot], ignore_index=True)


def nombres():
    """Catálogo cod_dane -> departamento, municipio (del Detallado y, para municipios nuevos, del Anexo)."""
    raw = pd.read_excel(_archivo("Detallado"), sheet_name="CM", header=None)
    d = raw.iloc[7:]
    d = d[d[0].notna()]
    a = pd.DataFrame({"cod_dane": _cod(d[0]).values, "departamento": d[1].values, "municipio": d[2].values})
    b = pd.read_excel(_archivo("Anexo"), sheet_name="Colombia Mayor", header=None).iloc[4:]
    b = b[pd.to_numeric(b[0], errors="coerce").notna()]
    c = pd.DataFrame({"cod_dane": _cod(b[0]).values, "departamento": b[2].values, "municipio": b[3].values})
    return pd.concat([a, c]).drop_duplicates("cod_dane")


def anexo_2025():
    b = pd.read_excel(_archivo("Anexo"), sheet_name="Colombia Mayor", header=None)
    d = b.iloc[4:].copy()
    d = d[pd.to_numeric(d[0], errors="coerce").notna()]
    ciclos = {k: pd.to_numeric(d[6 + 6 * (k - 1)], errors="coerce").values for k in range(1, 13)}   # programados
    out = pd.DataFrame({"cod_dane": _cod(d[0]).values})
    out["beneficiarios"] = pd.DataFrame({k: ciclos[k] for k in range(1, 12)}).mean(axis=1).values
    out["ben_ciclo12"] = ciclos[12]
    out["anio"], out["metodo"] = 2025, "promedio ciclos 1-11"
    return out


def main():
    nombres().to_csv(SALIDAS / "municipios_nombres.csv", index=False)
    ben = pd.concat([detallado(), anexo_2025()], ignore_index=True)
    ben["cod_depto"] = ben["cod_dane"].str[:2]
    ben.to_csv(SALIDAS / "beneficiarios_municipio_anio.csv", index=False)
    dep = ben.groupby(["cod_depto", "anio"], as_index=False).agg(beneficiarios=("beneficiarios", "sum"),
                                                                ben_ciclo12=("ben_ciclo12", "sum"))
    dep.to_csv(SALIDAS / "beneficiarios_depto_anio.csv", index=False)
    print(ben.groupby("anio").agg(municipios=("cod_dane", "nunique"), beneficiarios=("beneficiarios", "sum")).round(0))
    return dep


if __name__ == "__main__":
    main()
