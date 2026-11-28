"""Arma salidas/reporte_colombia_mayor.html: mini reporte interactivo con selector de departamento."""
import json
import geopandas as gpd
import pandas as pd
from plotly.offline import get_plotlyjs
from config import DATOS, SALIDAS, NUEVOS

PLANTILLA = (SALIDAS.parent / "plantilla_reporte.html").read_text(encoding="utf-8")


def titulo(s):
    return s


def main():
    ind = pd.read_csv(SALIDAS / "indicadores_depto_anio.csv", dtype={"cod_depto": str})
    mun = pd.read_csv(SALIDAS / "beneficiarios_municipio_anio.csv", dtype={"cod_dane": str, "cod_depto": str})
    dep_ben = pd.read_csv(SALIDAS / "beneficiarios_depto_anio.csv", dtype={"cod_depto": str})
    nom = pd.read_csv(SALIDAS / "municipios_nombres.csv", dtype=str)
    nom["cod_depto"] = nom.cod_dane.str[:2]
    nombre_dep = nom.groupby("cod_depto").departamento.first().to_dict()
    nombre_mun = nom.set_index("cod_dane").municipio.to_dict()

    g = gpd.read_file(DATOS / "geo" / "co_2018_MGN_DPTO_POLITICO.geojson")[["DPTO_CCDGO", "geometry"]]
    g["cod"] = g.DPTO_CCDGO.astype(str).str.zfill(2)
    g["geometry"] = g.geometry.simplify(0.012)
    geo = {}
    for _, r in g.iterrows():
        polys = [r.geometry] if r.geometry.geom_type == "Polygon" else list(r.geometry.geoms)
        xs, ys = [], []
        for p in polys:
            cx, cy = p.exterior.coords.xy
            xs += [round(v, 3) for v in cx] + [None]
            ys += [round(v, 3) for v in cy] + [None]
        c = r.geometry.representative_point()
        geo[r.cod] = {"x": xs, "y": ys, "cx": round(c.x, 3), "cy": round(c.y, 3)}

    if "pobreza" not in ind:
        ind["pobreza"] = float("nan")
    res = json.loads((SALIDAS / "resultados.json").read_text())
    mun_ind = {}
    f_mun = SALIDAS / "indicadores_municipal.csv"
    if f_mun.exists():
        mi = pd.read_csv(f_mun, dtype={"cod_dane": str, "cod_depto": str})
        mi = mi[mi.anio == mi.anio.max()]
        for cod, g_ in mi.groupby("cod_depto"):
            mun_ind[cod] = [{"n": nombre_mun.get(r.cod_dane, r.cod_dane), "c": round(float(r.cobertura_bruta), 4), "ipm": float(r.ipm), "b": float(r.beneficiarios)} for r in g_.itertuples()]
    anios = sorted(ind.anio.unique().tolist())
    deptos = {}
    for cod in sorted(nombre_dep):
        if cod not in geo:
            continue
        fila = {"nombre": nombre_dep[cod], "analizado": cod not in NUEVOS and cod in set(ind.cod_depto),
                "pqr": {int(a): float(b) for a, b in dep_ben[dep_ben.cod_depto == cod][["anio", "beneficiarios"]].values}}
        fila["anios"] = {}
        for _, r in ind[ind.cod_depto == cod].iterrows():
            fila["anios"][int(r.anio)] = {k: (None if pd.isna(r[k]) else float(r[k])) for k in
                                          ["beneficiarios", "pob_epp", "p_pension", "sin_pension", "cobertura", "cv", "n_obs", "razon_geih_pqr", "pobreza"]}
        m = mun[mun.cod_depto == cod]
        piv = m.pivot_table(index="cod_dane", columns="anio", values="beneficiarios", aggfunc="sum")
        fila["mun"] = [{"n": nombre_mun.get(c, c), "b": {int(a): (None if pd.isna(v) else float(v)) for a, v in row.items()}} for c, row in piv.iterrows()]
        if cod in mun_ind:
            fila["munb"] = mun_ind[cod]
        deptos[cod] = fila

    meta = {
        "anios": anios,
        "pqr_munis": int(mun.cod_dane.nunique()),
        "pqr_filas": int(len(mun)),
        "geih_personas": int(ind.groupby("anio").n_obs.sum().sum()),
        "n_analizados": int(ind.cod_depto.nunique()),
        "denominador": str(ind.denominador.iloc[0]),
        "nuevos": NUEVOS,
        "reg": res.get("reg"), "mun_res": res.get("mun"),
        "meses": {int(a): int(b) for a, b in pd.read_csv(SALIDAS / "geih_depto_anio.csv").groupby("anio").n_meses.first().items()},
    }
    datos = {"meta": meta, "deptos": deptos, "geo": geo}
    html = (PLANTILLA.replace("/*PLOTLY*/", get_plotlyjs()).replace("/*DATOS*/", "const DATOS = " + json.dumps(datos, ensure_ascii=False) + ";"))
    (SALIDAS / "reporte_colombia_mayor.html").write_text(html, encoding="utf-8")
    print("reporte listo:", round(len(html) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
