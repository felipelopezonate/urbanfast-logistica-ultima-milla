# -----------------------------------------
# Archivo: funciones_analisis.py
# Proyecto: UrbanFast Logistics S. A. - entregas de última milla
# Funciones reutilizables para cargar los datos, calcular
# indicadores por grupo, armar el dashboard y exportar reportes.
# Librerías: pandas y matplotlib
# -----------------------------------------
import pandas as pd
import matplotlib.pyplot as plt


# -----------------------------------------
# Función: cargar_datos
# Descripción: carga el archivo Excel y retorna un DataFrame.
# Revisa que existan las columnas que usa el análisis.
# -----------------------------------------
COLUMNAS = [
    "fecha_registro", "centro_distribucion", "zona_reparto",
    "envios_programados", "envios_entregados", "tiempo_promedio_entrega_hr",
    "incidencias", "costo_operativo_diario", "vehiculos_en_ruta",
    "cumplimiento_plazo",
]


def cargar_datos(ruta_archivo):
    df = pd.read_excel(ruta_archivo)
    for col in COLUMNAS:
        if col not in df.columns:
            raise ValueError(f"Falta la columna {col} en el archivo")
    return df


# -----------------------------------------
# Función: preparar_datos
# Descripción: agrega las columnas calculadas que usa el análisis.
# - tasa_entrega: envíos entregados / envíos programados
# - cumple: 1 si el día cumplió el plazo, 0 si no
# - registro_consistente: False cuando se entregaron más envíos
#   de los programados (ver calidad_datos.py)
# - mes: mes de la fecha de registro
# -----------------------------------------
def preparar_datos(df):
    df = df.copy()
    df["tasa_entrega"] = (df["envios_entregados"] / df["envios_programados"]).round(3)
    df["cumple"] = (df["cumplimiento_plazo"] == "Cumple").astype(int)
    df["registro_consistente"] = df["envios_entregados"] <= df["envios_programados"]
    df["mes"] = df["fecha_registro"].dt.month
    return df


# -----------------------------------------
# Función: indicadores_por_grupo
# Descripción: agrupa por la columna indicada (centro o zona)
# y calcula los promedios que pide el área de Operaciones.
# La tasa de entrega se calcula solo con registros consistentes.
# -----------------------------------------
def indicadores_por_grupo(df, columna):
    resumen = df.groupby(columna)[[
        "envios_programados",
        "tiempo_promedio_entrega_hr",
        "incidencias",
        "vehiculos_en_ruta",
        "costo_operativo_diario",
        "cumple",
    ]].mean()
    consistentes = df[df["registro_consistente"]]
    resumen["tasa_entrega"] = consistentes.groupby(columna)["tasa_entrega"].mean()
    resumen["dias"] = df.groupby(columna).size()
    return resumen.round(2)


# -----------------------------------------
# Función: exportar_reportes_excel
# Descripción: genera un archivo Excel para cada área de la empresa.
# -----------------------------------------
def exportar_reportes_excel(df, carpeta_salida):
    operaciones = df[[
        "fecha_registro", "centro_distribucion", "zona_reparto",
        "envios_programados", "envios_entregados", "tiempo_promedio_entrega_hr",
        "incidencias", "vehiculos_en_ruta",
    ]].copy()
    # alerta operativa: el día queda en el 25 % con más incidencias
    # o en el 25 % con mayor tiempo de entrega (cuartil superior)
    limite_inc = df["incidencias"].quantile(0.75)
    limite_tiempo = df["tiempo_promedio_entrega_hr"].quantile(0.75)
    operaciones["alerta"] = (
        (df["incidencias"] > limite_inc)
        | (df["tiempo_promedio_entrega_hr"] > limite_tiempo)
    ).map({True: "Revisar", False: "Normal"})
    operaciones["registro_consistente"] = df["registro_consistente"].map({True: "Sí", False: "No"})

    gestion = df[[
        "fecha_registro", "centro_distribucion", "costo_operativo_diario",
        "cumplimiento_plazo", "envios_entregados",
    ]].copy()
    gestion["costo_por_envio_entregado"] = (
        df["costo_operativo_diario"] / df["envios_entregados"]
    ).round(0)

    ruta_op = f"{carpeta_salida}/reporte_area_operaciones.xlsx"
    ruta_ge = f"{carpeta_salida}/reporte_area_gestion_control.xlsx"
    operaciones.to_excel(ruta_op, index=False)
    gestion.to_excel(ruta_ge, index=False)
    return ruta_op, ruta_ge


# -----------------------------------------
# Función: crear_dashboard
# Descripción: arma un dashboard de 2 x 2 gráficos con matplotlib
# y lo guarda como imagen PNG.
# -----------------------------------------
def crear_dashboard(por_centro, por_zona, costo_mes, ruta_imagen):
    plt.figure(figsize=(12, 8))

    plt.subplot(2, 2, 1)
    plt.bar(por_centro.index, por_centro["tasa_entrega"] * 100, color="#4C72B0")
    plt.title("Tasa de entrega promedio por centro (%)")
    plt.ylabel("% entregado")

    plt.subplot(2, 2, 2)
    plt.bar(por_centro.index, por_centro["cumple"] * 100, color="#55A868")
    plt.axhline(50, color="red", linestyle="--")
    plt.title("Días que cumplen el plazo por centro (%)")
    plt.ylabel("% de días")

    plt.subplot(2, 2, 3)
    plt.bar(por_zona.index, por_zona["tiempo_promedio_entrega_hr"], color="#DD8452")
    plt.title("Tiempo promedio de entrega por zona (horas)")
    plt.ylabel("Horas")

    plt.subplot(2, 2, 4)
    plt.plot(costo_mes.index, costo_mes.values / 1_000_000, marker="o")
    plt.title("Costo operativo diario promedio por mes")
    plt.xlabel("Mes (2025)")
    plt.ylabel("Millones de pesos")
    # el eje parte en 0 para no exagerar diferencias pequeñas
    plt.ylim(0, 3.5)

    plt.suptitle("UrbanFast Logistics - Dashboard exploratorio de entregas")
    plt.tight_layout()
    plt.savefig(ruta_imagen, dpi=110)
    plt.close()
    return ruta_imagen
