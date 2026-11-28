"""Cobertura, índice de concentración y regresión. Salidas en salidas/."""
import json
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from config import SALIDAS, NUEVOS


def leer(nombre):
    r = SALIDAS / nombre
    return pd.read_csv(r, dtype={"cod_depto": str, "cod_dane": str}) if r.exists() else None


def indice_concentracion(d, orden="pobreza", ben="beneficiarios", pob="sin_pension"):
    d = d.sort_values(orden, ascending=False)
    x = np.r_[0, (d[pob].cumsum() / d[pob].sum()).values]
    y = np.r_[0, (d[ben].cumsum() / d[ben].sum()).values]
    return 2 * np.sum((x[1:] - x[:-1]) * (y[1:] + y[:-1]) / 2) - 1, x, y


def main():
    ben = leer("beneficiarios_depto_anio.csv")
    geih = leer("geih_depto_anio.csv")
    pob = leer("poblacion_depto_anio.csv")
    pobr = leer("pobreza_depto_anio.csv")
    base = ben.merge(geih, on=["cod_depto", "anio"], how="inner")
    base = base[~base.cod_depto.isin(NUEVOS)].copy()
    if pob is not None:
        base = base.merge(pob, on=["cod_depto", "anio"], how="left")
        base["denominador"] = "Proyecciones DANE"
    else:
        base["pob_epp"] = base["pob_epp_geih"]
        base["denominador"] = "Implícita en la GEIH"
    base["sin_pension"] = base.pob_epp * (1 - base.p_pension)
    base["cobertura"] = base.beneficiarios / base.sin_pension
    base["razon_geih_pqr"] = base.cm_geih / base.beneficiarios
    if pobr is not None:
        base = base.merge(pobr, on=["cod_depto", "anio"], how="left")
    base.to_csv(SALIDAS / "indicadores_depto_anio.csv", index=False)

    res = {"anios": sorted(base.anio.unique().tolist()), "ic": {}, "reg": None}
    if "pobreza" in base:
        for a, g in base.dropna(subset=["pobreza"]).groupby("anio"):
            ic, x, y = indice_concentracion(g)
            res["ic"][int(a)] = {"ic": float(ic), "x": x.tolist(), "y": y.tolist()}
        d = base.dropna(subset=["pobreza", "cobertura"])
        m = smf.ols("cobertura ~ pobreza + C(anio)", data=d).fit(cov_type="cluster", cov_kwds={"groups": d["cod_depto"]})
        res["reg"] = {"coef": float(m.params["pobreza"]), "ee": float(m.bse["pobreza"]), "p": float(m.pvalues["pobreza"]),
                      "n": int(m.nobs), "r2": float(m.rsquared), "tabla": m.summary().tables[1].as_text()}
    mun = leer("beneficiarios_municipio_anio.csv")
    pm, ipm = leer("poblacion_mun_anio.csv"), leer("ipm_municipal.csv")
    if mun is not None and pm is not None and ipm is not None:
        pm["cod_dane"] = pm.cod_dane.astype(str).str.zfill(5)
        ipm["cod_dane"] = ipm.cod_dane.astype(str).str.zfill(5)
        m = mun.merge(pm, on=["cod_dane", "anio"]).merge(ipm, on="cod_dane")
        m["cobertura_bruta"] = m.beneficiarios / m.pob_epp_mun
        m.to_csv(SALIDAS / "indicadores_municipal.csv", index=False)
        u = m[m.anio == m.anio.max()]
        res["mun"] = {"n": int(len(u)), "corr": float(u.cobertura_bruta.corr(u.ipm)), "anio": int(m.anio.max())}
    (SALIDAS / "resultados.json").write_text(json.dumps(res))
    print(base.groupby("anio")[["beneficiarios", "cobertura"]].agg(["sum", "median"]))


if __name__ == "__main__":
    main()
