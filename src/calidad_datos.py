# -----------------------------------------
# Archivo: calidad_datos.py
# Proyecto: UrbanFast Logistics S. A. - entregas de última milla
# Revisión de la calidad del dataset antes del análisis.
# Librerías: pandas y NumPy
# -----------------------------------------
import numpy as np
import pandas as pd


def revisar_calidad(df):
    """
    Revisa vacíos, duplicados, tipos de datos y reglas de negocio
    simples. Retorna una tabla con cada revisión y su resultado.
    """
    revisiones = []

    def agregar(revision, casos, comentario):
        revisiones.append({"revision": revision, "casos": int(casos), "comentario": comentario})

    agregar("Valores vacíos", df.isnull().sum().sum(), "Celdas sin dato en todo el archivo")
    agregar("Filas duplicadas", df.duplicated().sum(), "Registros repetidos completos")
    agregar("Fechas repetidas", df["fecha_registro"].duplicated().sum(),
            "Cada fecha aparece una vez: hay un solo centro por día")
    agregar("Entregados mayor que programados",
            (df["envios_entregados"] > df["envios_programados"]).sum(),
            "No debería pasar: se entregan más envíos de los programados")
    agregar("Días con 0 incidencias", (df["incidencias"] == 0).sum(),
            "Puede ser real o un dato no registrado")
    agregar("Valores negativos",
            (df.select_dtypes(include=np.number) < 0).sum().sum(),
            "Montos o cantidades bajo cero")

    # días con más de 3 desviaciones estándar en el tiempo de entrega
    tiempo = df["tiempo_promedio_entrega_hr"]
    z = np.abs((tiempo - np.mean(tiempo)) / np.std(tiempo, ddof=1))
    agregar("Tiempos extremos (más de 3 desv.)", (z > 3).sum(), "Posibles valores atípicos")

    # cumplimiento del plazo frente al tiempo de entrega
    cumple_lento = ((df["cumplimiento_plazo"] == "Cumple") & (tiempo > 9)).sum()
    agregar("Cumple el plazo con más de 9 horas", cumple_lento,
            "El archivo no dice cuál es el plazo comprometido")

    return pd.DataFrame(revisiones)
