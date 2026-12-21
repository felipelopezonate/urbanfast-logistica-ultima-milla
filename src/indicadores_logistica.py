# -----------------------------------------
# Archivo: indicadores_logistica.py
# Proyecto: UrbanFast Logistics S. A. - entregas de última milla
# Funciones con librerías adicionales:
# - NumPy: promedio y desviación estándar
# - SciPy (stats): intervalo de confianza y prueba t
# - Joblib: guardar y cargar resultados
# -----------------------------------------
import numpy as np
from scipy import stats
from joblib import dump, load


def calcular_indicadores(valores):
    """
    Calcula promedio, desviación estándar e intervalo de
    confianza del 95 % para la media de una serie de valores.
    """
    valores = np.array(valores, dtype=float)
    promedio = np.mean(valores)
    desviacion = np.std(valores, ddof=1)
    ic = stats.t.interval(
        0.95,
        df=len(valores) - 1,
        loc=promedio,
        scale=stats.sem(valores),
    )
    return {
        "promedio": round(float(promedio), 2),
        "desviacion_estandar": round(float(desviacion), 2),
        "ic95": (round(float(ic[0]), 2), round(float(ic[1]), 2)),
        "n": int(len(valores)),
    }


def comparar_grupos(grupo_a, grupo_b):
    """
    Prueba t para dos grupos independientes. Si el valor p es
    menor que 0,05 se considera que los promedios son distintos.
    """
    resultado = stats.ttest_ind(grupo_a, grupo_b)
    return {
        "estadistico_t": round(float(resultado.statistic), 3),
        "valor_p": round(float(resultado.pvalue), 3),
        "diferencia_significativa": bool(resultado.pvalue < 0.05),
    }


def guardar_resultados(resultados, ruta):
    """Guarda un diccionario de resultados con Joblib."""
    dump(resultados, ruta)
    return ruta


def cargar_resultados(ruta):
    """Carga resultados guardados antes con Joblib."""
    return load(ruta)


if __name__ == "__main__":
    # prueba rápida con tiempos de entrega de una semana
    tiempos = [8.9, 8.4, 10.9, 2.3, 3.4, 11.1, 11.0]
    print(calcular_indicadores(tiempos))
