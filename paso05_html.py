"""Arma salidas/cobertura_vs_pobreza.html (autocontenido)."""
import json
import geopandas as gpd
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from config import DATOS, SALIDAS

NOMBRES = {}


def fig_html(f, first=False):
    f.update_layout(template="simple_white", margin=dict(l=40, r=20, t=50, b=40), font=dict(family="system-ui, sans-serif"))
    return f.to_html(full_html=False, include_plotlyjs=True if first else False)


def main():
    d = pd.read_csv(SALIDAS / "indicadores_depto_anio.csv", dtype={"cod_depto": str})
    ben = pd.read_csv(SALIDAS / "beneficiarios_depto_anio.csv", dtype={"cod_depto": str})
    res = json.loads((SALIDAS / "resultados.json").read_text())
    g = gpd.read_file(DATOS / "geo" / "co_2018_MGN_DPTO_POLITICO.geojson")[["DPTO_CCDGO", "DPTO_CNMBR", "geometry"]]
    g = g.rename(columns={"DPTO_CCDGO": "cod_depto", "DPTO_CNMBR": "depto"})
    g["cod_depto"] = g.cod_depto.astype(str).str.zfill(2)
    d = d.merge(g[["cod_depto", "depto"]], on="cod_depto", how="left")
    ultimo = int(d.anio.max())
    tiene_pob = "pobreza" in d and d.pobreza.notna().any()
    den = d.denominador.iloc[0]
    partes = []

    u = d[d.anio == ultimo].copy()
    from shapely.geometry.polygon import orient
    g["geometry"] = g.geometry.apply(lambda x: orient(x, sign=-1.0) if x.geom_type == "Polygon" else type(x)([orient(p, sign=-1.0) for p in x.geoms]))
    geo = json.loads(g.to_json())
    from plotly.colors import sample_colorscale
    vmin, vmax = u.cobertura.min(), u.cobertura.max()
    val = u.set_index("cod_depto")
    f = go.Figure()
    for _, r in g.iterrows():
        geoms = [r.geometry] if r.geometry.geom_type == "Polygon" else list(r.geometry.geoms)
        xs, ys = [], []
        for p in geoms:
            xs += list(p.exterior.coords.xy[0]) + [None]
            ys += list(p.exterior.coords.xy[1]) + [None]
        if r.cod_depto in val.index:
            v = val.loc[r.cod_depto, "cobertura"]
            col = sample_colorscale("YlGnBu", (v - vmin) / (vmax - vmin))[0]
            txt = f"{r.depto}<br>Cobertura: {v:.1%}<br>Beneficiarios: {val.loc[r.cod_depto, 'beneficiarios']:,.0f}"
        else:
            col, txt = "#d9d9d9", f"{r.depto}<br>Excluido (sin representatividad GEIH)"
        f.add_trace(go.Scatter(x=xs, y=ys, fill="toself", mode="lines", line=dict(width=0.6, color="white"),
                               fillcolor=col, text=txt, hoverinfo="text", showlegend=False))
    f.add_trace(go.Scatter(x=[None], y=[None], mode="markers", showlegend=False,
                           marker=dict(colorscale="YlGnBu", cmin=vmin, cmax=vmax, color=[vmin], showscale=True,
                                       colorbar=dict(title="Cobertura", tickformat=".0%"))))
    f.update_xaxes(visible=False)
    f.update_yaxes(visible=False, scaleanchor="x", scaleratio=1)
    f.update_layout(title=f"Cobertura de Colombia Mayor sobre mayores sin pensión, {ultimo}", height=560)
    partes.append(("Mapa de cobertura", fig_html(f, first=True), f"Cobertura = beneficiarios del PQR ÷ población en edad de pensión sin pensión. Denominador: {den}. Los 9 departamentos nuevos se excluyen porque la GEIH no es representativa allí."))

    if tiene_pob:
        z = d.dropna(subset=["pobreza", "cobertura"])
        f = px.scatter(z, x="pobreza", y="cobertura", color=z.anio.astype(str), hover_name="depto", trendline="ols",
                       labels={"pobreza": "Pobreza monetaria (%)", "cobertura": "Cobertura", "color": "Año"})
        f.update_yaxes(tickformat=".0%")
        partes.append(("Cobertura vs pobreza", fig_html(f), "Cada punto es un departamento-año."))
        f = go.Figure()
        for a, v in res["ic"].items():
            f.add_scatter(x=v["x"], y=v["y"], mode="lines", name=f"{a} (IC={v['ic']:.3f})")
        f.add_scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(dash="dot", color="gray"), name="Igualdad")
        f.update_layout(title="Curvas de concentración (departamentos ordenados de más a menos pobre)",
                        xaxis_title="% acumulado de mayores sin pensión", yaxis_title="% acumulado de beneficiarios")
        partes.append(("Índice de concentración", fig_html(f), "Curva por encima de la diagonal e IC > 0: los cupos se concentran en departamentos más pobres."))
        if res["reg"]:
            r = res["reg"]
            partes.append(("Regresión", f"<pre>{r['tabla']}</pre><p>Coeficiente de pobreza: {r['coef']:.4f} (EE {r['ee']:.4f}, p = {r['p']:.3f}, n = {r['n']}). OLS con efectos de año y errores robustos por departamento. Es una asociación, no un efecto causal.</p>", ""))
    else:
        partes.append(("Comparación con pobreza", "<p class='pend'>Pendiente: falta el archivo de pobreza monetaria departamental (datos/dane/pobreza_depto.csv). Al agregarlo y correr <code>python correr_todo.py</code> aparecen aquí la dispersión cobertura vs pobreza, el índice de concentración y la regresión.</p>", ""))

    z = d.dropna(subset=["razon_geih_pqr"]).sort_values("cobertura")
    f = px.bar(z[z.anio == ultimo], x="cobertura", y="depto", orientation="h", labels={"cobertura": "Cobertura", "depto": ""})
    f.update_xaxes(tickformat=".0%")
    f.update_layout(height=620, title=f"Cobertura por departamento, {ultimo}")
    partes.append(("Ranking departamental", fig_html(f), ""))

    z = d[d.anio == ultimo]
    f = px.bar(z.sort_values("razon_geih_pqr"), x="razon_geih_pqr", y="depto", orientation="h",
               labels={"razon_geih_pqr": "Beneficiarios GEIH ÷ PQR", "depto": ""})
    f.add_vline(x=1, line_dash="dot")
    f.update_layout(height=620, title="Validación: Colombia Mayor en la GEIH vs registro del PQR")
    partes.append(("Validación GEIH vs PQR", fig_html(f), "La GEIH capta cerca de 83 % del total del PQR a nivel nacional; razones muy distintas de 1 señalan departamentos donde la encuesta y el registro difieren."))

    nac = ben.groupby("anio").beneficiarios.sum().reset_index()
    f = px.bar(nac, x="anio", y="beneficiarios", labels={"anio": "Año", "beneficiarios": "Beneficiarios"})
    f.update_layout(title="Beneficiarios de Colombia Mayor (PQR), total nacional")
    partes.append(("Beneficiarios 2020-2025", fig_html(f), "2020-2022: promedio de 12 pagos. 2023-2024: total anual. 2025: promedio de los ciclos 1 a 11 (el ciclo 12 por expansión se reporta aparte)."))

    html = ["<!doctype html><html lang='es'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
            "<title>Colombia Mayor: cobertura vs pobreza</title>",
            "<style>body{font:16px/1.55 system-ui,sans-serif;max-width:980px;margin:0 auto;padding:24px 16px;color:#1d2433}"
            "h1{font-size:1.7rem}h2{margin-top:2.2rem;font-size:1.25rem}.nota{color:#55607a;font-size:.92rem}"
            ".pend{background:#fff6e0;border-left:4px solid #e0a100;padding:10px 14px}pre{overflow:auto;font-size:.8rem}</style>",
            "<h1>¿Llega Colombia Mayor a donde más se necesita?</h1>",
            "<p class='nota'>Cobertura territorial del subsidio al adulto mayor, 2022-2025 · Juan Esteban Carvajal Cruz y Olga Lucia Ramirez Ordoñez · Introducción a Python</p>",
            f"<p>Años con datos en esta versión: {', '.join(map(str, res['anios']))}. Fuentes: PQR del DPS (beneficiarios), GEIH del DANE (proporción con pensión) y proyecciones de población.</p>"]
    for t, c, n in partes:
        html.append(f"<h2>{t}</h2>{c}" + (f"<p class='nota'>{n}</p>" if n else ""))
    html.append("<h2>Notas metodológicas</h2><ul class='nota'><li>Edad de pensión: mujeres 57+, hombres 62+.</li><li>Los departamentos nuevos (81, 85, 86, 88, 91, 94, 95, 97, 99) se excluyen.</li><li>El resultado describe una asignación por cupos; no se interpreta como causal.</li></ul></html>")
    (SALIDAS / "cobertura_vs_pobreza.html").write_text("\n".join(html), encoding="utf-8")
    print("HTML listo")


if __name__ == "__main__":
    main()
