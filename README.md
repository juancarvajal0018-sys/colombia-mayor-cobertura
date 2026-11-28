# ¿Llega Colombia Mayor a donde más se necesita?
Cobertura territorial del subsidio al adulto mayor, 2022-2025 (departamentos; municipios como extensión descriptiva).

Autores: Juan Esteban Carvajal Cruz (202614312) y Olga Lucia Ramirez Ordoñez (202624900). Introducción a Python, trabajo final.

**Datos para el tutorial en un solo archivo:** [Datos_Colombia_Mayor.zip](https://github.com/juancarvajal0018-sys/colombia-mayor-cobertura/raw/main/Datos_Colombia_Mayor.zip) (18 MB). El tutorial `tutorial-colombia-mayor.html` enlaza a este archivo.

**Entregable del curso (notebook + datos, ejecutable):** [Entrega_Colombia_Mayor.zip](https://github.com/juancarvajal0018-sys/colombia-mayor-cobertura/raw/main/Entrega_Colombia_Mayor.zip) (20 MB). Contiene `Tutorial_Colombia_Mayor.ipynb`, `data/`, `requirements.txt` y el reporte interactivo.

## Contenido
- `tutorial-colombia-mayor.html`: guía paso a paso para reproducir el análisis con un agente de código.
- `reference/reporte_objetivo.html`: reporte final interactivo (selector de departamento y año).
- `data/`: datos de entrada para el tutorial.
- `solucion/`: código completo. Se corre con `python correr_todo.py` desde esa carpeta (`pip install -r requirements.txt`).

## Fuentes
| Dato | Fuente |
|---|---|
| Beneficiarios por municipio 2020-2025 | Prosperidad Social, respuesta S-2026-40104-074574 a los derechos de petición E-2025-0007-277849 y E-2026-10000-053176 (archivos en `data/pqr/`; no se pueden descargar de una página pública) |
| GEIH 2022-2025 | DANE microdatos: [2022](https://microdatos.dane.gov.co/index.php/catalog/771), [2023](https://microdatos.dane.gov.co/index.php/catalog/782), [2024](https://microdatos.dane.gov.co/index.php/catalog/819), [2025](https://microdatos.dane.gov.co/index.php/catalog/853). `data/geih_compacto.csv.gz` conserva solo las personas de 57+ años y 9 variables |
| Proyecciones de población | [Departamental](https://www.dane.gov.co/files/censo2018/proyecciones-de-poblacion/Departamental/PPED-AreaSexoEdadDep-2018-2050_VP.xlsx) · [Municipal](https://www.dane.gov.co/files/censo2018/proyecciones-de-poblacion/Municipal/PPED-AreaSexoEdadMun-2018-2042_VP.xlsx) (125 MB, no incluido; `descargar_datos.py` lo baja) |
| Pobreza monetaria departamental | [DANE, anexo 2025](https://www.dane.gov.co/files/operaciones/PM/anex-PMDepartamental-2025.xlsx) |
| IPM municipal censo 2018 | [DANE](https://www.dane.gov.co/files/investigaciones/condiciones_vida/pobreza/2018/informacion-censal/anexo-censal-pobreza-municipal-2018.xlsx) |
| Límites departamentales | MGN 2018 (copia en `data/geo/`) |

Los resultados describen una asignación por cupos; no deben leerse como efectos causales.
