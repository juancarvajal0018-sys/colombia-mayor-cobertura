# Colombia Mayor: cobertura vs pobreza (departamentos)
1. `pip install -r requirements.txt`
2. Poner los dos Excel del PQR en `datos/pqr/`.
3. `python descargar_datos.py` (baja proyecciones, IPM, geometría y la GEIH; si el DANE pide captcha arma `datos/geih/descargas_geih.html` con los enlaces). Luego descarga desde esa página y corre `python organizar_geih.py`.
4. Pobreza monetaria departamental: guardar `datos/dane/pobreza_depto.csv` con columnas `cod_depto,anio,pobreza`.
5. `python correr_todo.py` -> `salidas/cobertura_vs_pobreza.html`.
