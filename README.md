# Colombia Mayor: cobertura vs pobreza (departamentos)
1. `pip install -r requirements.txt`
2. Poner los dos Excel del PQR en `datos/pqr/`.
3. `python descargar_datos.py` (baja proyecciones, IPM, geometría; lista lo que haya que bajar a mano: GEIH 2022-2025 en `datos/geih/<año>/`).
4. Pobreza monetaria departamental: guardar `datos/dane/pobreza_depto.csv` con columnas `cod_depto,anio,pobreza`.
5. `python correr_todo.py` -> `salidas/cobertura_vs_pobreza.html`.
