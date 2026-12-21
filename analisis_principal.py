# -----------------------------------------
# Archivo: analisis_principal.py
# Proyecto: UrbanFast Logistics S. A. - entregas de última milla
# Flujo principal: carga, calidad, indicadores, pruebas,
# dashboard y reportes por área. Se ejecuta de principio a fin
# con: python analisis_principal.py
# -----------------------------------------
import pandas as pd

from src.funciones_analisis import (
    cargar_datos,
    preparar_datos,
    indicadores_por_grupo,
    exportar_reportes_excel,
    crear_dashboard,
)
from src.indicadores_logistica import (
    calcular_indicadores,
    comparar_grupos,
    guardar_resultados,
    cargar_resultados,
)
from src.calidad_datos import revisar_calidad

RUTA_DATOS = "data/dataset_set_C_logistica_ultima_milla.xlsx"
SALIDA = "outputs"

pd.set_option("display.width", 120)
pd.set_option("display.max_columns", 10)


def main():
    # 1. Carga y exploración inicial
    df = cargar_datos(RUTA_DATOS)
    print("Registros:", len(df), "| Columnas:", len(df.columns))
    print("Período:", df["fecha_registro"].min().date(), "a", df["fecha_registro"].max().date())

    # 2. Calidad de los datos
    calidad = revisar_calidad(df)
    calidad.to_excel(f"{SALIDA}/calidad_datos.xlsx", index=False)
    print("\nRevisión de calidad")
    print(calidad[["revision", "casos"]].to_string(index=False))

    # 3. Preparación e indicadores por centro y por zona
    df = preparar_datos(df)
    por_centro = indicadores_por_grupo(df, "centro_distribucion")
    por_zona = indicadores_por_grupo(df, "zona_reparto")
    print("\nIndicadores por centro de distribución")
    print(por_centro[["dias", "tasa_entrega", "tiempo_promedio_entrega_hr", "incidencias", "cumple"]])
    print("\nIndicadores por zona de reparto")
    print(por_zona[["dias", "tasa_entrega", "tiempo_promedio_entrega_hr", "incidencias", "cumple"]])

    # 4. Librerías adicionales: NumPy, SciPy y Joblib
    tiempo = calcular_indicadores(df["tiempo_promedio_entrega_hr"])
    costo = calcular_indicadores(df["costo_operativo_diario"])
    cumple = df[df["cumple"] == 1]
    no_cumple = df[df["cumple"] == 0]
    prueba_veh = comparar_grupos(cumple["vehiculos_en_ruta"], no_cumple["vehiculos_en_ruta"])
    prueba_tiempo = comparar_grupos(cumple["tiempo_promedio_entrega_hr"],
                                    no_cumple["tiempo_promedio_entrega_hr"])
    prueba_envios = comparar_grupos(cumple["envios_programados"], no_cumple["envios_programados"])
    resultados = {
        "tiempo_entrega_hr": tiempo,
        "costo_operativo_diario": costo,
        "prueba_t_vehiculos_cumple_vs_no": prueba_veh,
        "prueba_t_tiempo_cumple_vs_no": prueba_tiempo,
        "prueba_t_envios_programados_cumple_vs_no": prueba_envios,
    }
    guardar_resultados(resultados, f"{SALIDA}/resultados_indicadores.joblib")
    print("\nResultados guardados con Joblib:")
    for nombre, valor in cargar_resultados(f"{SALIDA}/resultados_indicadores.joblib").items():
        print(" ", nombre, valor)

    # 5. Dashboard y reportes por área
    costo_mes = df.groupby("mes")["costo_operativo_diario"].mean()
    crear_dashboard(por_centro, por_zona, costo_mes, f"{SALIDA}/dashboard_urbanfast.png")
    rutas = exportar_reportes_excel(df, SALIDA)
    print("\nArchivos generados:")
    for r in rutas + (f"{SALIDA}/dashboard_urbanfast.png", f"{SALIDA}/calidad_datos.xlsx"):
        print(" ", r)


if __name__ == "__main__":
    main()
