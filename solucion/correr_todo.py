import paso01_pqr, paso02_geih, paso03_dane, paso04_indicadores, paso05_reporte

for m in (paso01_pqr, paso02_geih, paso03_dane, paso04_indicadores, paso05_reporte):
    print("==", m.__name__)
    m.main()
