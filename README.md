# Análisis de entregas de última milla - UrbanFast Logistics S. A.

Proyecto de la asignatura Ciencia de Datos (IACC, semana 8). Autor: Felipe López Oñate.

## Propósito

La jefa de Operaciones Logísticas, Ing. Marcela Paredes Lagos, detectó variaciones en los tiempos de despacho, en el porcentaje de envíos entregados y en las incidencias, sin un patrón claro. Este análisis busca entender cómo influyen el centro de distribución, la zona de reparto, los vehículos en ruta y el volumen de envíos en el cumplimiento de los plazos, y dejar reportes para dos áreas de la empresa.

### Preguntas de análisis

1. ¿Qué centro y qué zona entregan una mayor parte de lo programado y en menos tiempo?
2. ¿Los días que cumplen el plazo tienen más vehículos en ruta o menos envíos programados?
3. ¿Cómo se comporta el costo operativo diario en el período?
4. ¿Qué tan confiables son los datos del archivo?

## Datos

`data/dataset_set_C_logistica_ultima_milla.xlsx`: 200 registros diarios entre el 01-02-2025 y el 19-08-2025, con 10 columnas.

| Columna | Tipo | Descripción |
|---|---|---|
| fecha_registro | Fecha | Día del registro |
| centro_distribucion | Texto | CD Norte, CD Centro o CD Sur |
| zona_reparto | Texto | Urbana, Suburbana o Rural |
| envios_programados | Entero | Envíos planificados para el día |
| envios_entregados | Entero | Envíos entregados |
| tiempo_promedio_entrega_hr | Decimal | Horas promedio de entrega |
| incidencias | Entero | Incidencias reportadas |
| costo_operativo_diario | Entero | Costo del día (el archivo no indica moneda; se asume pesos) |
| vehiculos_en_ruta | Entero | Vehículos que salieron a reparto |
| cumplimiento_plazo | Texto | Cumple / No cumple |

## Estructura del proyecto

```
urbanfast-logistica-ultima-milla/
├── data/                      dataset original (no se modifica)
├── src/
│   ├── funciones_analisis.py     carga, preparación, indicadores, dashboard y reportes (pandas, matplotlib)
│   ├── indicadores_logistica.py  promedio, desviación, IC 95 %, prueba t y guardado (NumPy, SciPy, Joblib)
│   └── calidad_datos.py          revisión de calidad del dataset
├── outputs/                   archivos generados por el análisis
├── analisis_principal.py      flujo completo de principio a fin
├── analisis_principal.ipynb   notebook con el mismo flujo y sus resultados
├── requirements.txt           librerías y versiones usadas
└── README.md
```

## Cómo ejecutarlo

Con Python 3.10 o superior, desde la carpeta del proyecto:

```
pip install -r requirements.txt
python analisis_principal.py
```

El script vuelve a generar todos los archivos de `outputs/`. Para actualizar el análisis con datos nuevos basta con reemplazar el Excel de `data/` por uno con las mismas columnas y ejecutar de nuevo. Si falta una columna, `cargar_datos()` avisa con un error. El notebook también se puede abrir en Google Colab subiendo la carpeta del proyecto.

## Etapas desarrolladas

1. **Carga y exploración**: lectura del Excel, revisión de tipos y primeras filas.
2. **Calidad de los datos**: vacíos, duplicados, fechas repetidas, entregados mayores que programados, ceros, negativos y valores extremos.
3. **Preparación**: columnas calculadas `tasa_entrega`, `cumple`, `registro_consistente` y `mes`.
4. **Indicadores**: promedios por centro y por zona con `groupby`.
5. **Librerías adicionales**: intervalo de confianza del 95 % y prueba t con SciPy, resultados guardados con Joblib.
6. **Dashboard**: cuatro gráficos de matplotlib en `outputs/dashboard_urbanfast.png`.
7. **Reportes por área**: un Excel para Operaciones y otro para Gestión y Control.

## Resultados

| Centro | Días | Tasa de entrega* | Tiempo prom. (h) | Incidencias prom. | Días que cumplen |
|---|---|---|---|---|---|
| CD Centro | 70 | 62 % | 6,60 | 12,5 | 47 % |
| CD Norte | 72 | 62 % | 6,18 | 12,2 | 57 % |
| CD Sur | 58 | 67 % | 6,48 | 10,3 | 45 % |

\* Solo con los 115 registros consistentes.

- CD Norte es el único centro que cumple el plazo más de la mitad de los días.
- La zona urbana es la más rápida (5,7 h) y la rural la más lenta (7,0 h). La rural también es la que menos cumple (45 %).
- El tiempo promedio de entrega es 6,42 horas (IC 95 %: 5,99 a 6,84).
- Los días que cumplen el plazo tienen algo más de vehículos en ruta (23,3 frente a 20,6), pero la prueba t no alcanza a ser significativa (p = 0,056). Tampoco hay diferencia significativa en los envíos programados (256 frente a 272, p = 0,316) ni en el tiempo de entrega (p = 0,625).
- El costo operativo diario promedio es de unos 3 millones y se mantiene parejo entre meses.

## Archivos de salida

| Archivo | Para quién | Contenido |
|---|---|---|
| reporte_area_operaciones.xlsx | Área de Operaciones | fecha, centro, zona, envíos programados y entregados, tiempo, incidencias, vehículos, alerta (día en el 25 % con más incidencias o más horas de entrega) y si el registro es consistente |
| reporte_area_gestion_control.xlsx | Área de Gestión y Control | fecha, centro, costo diario, cumplimiento, envíos entregados y costo por envío entregado |
| dashboard_urbanfast.png | Ambas áreas | dashboard exploratorio |
| calidad_datos.xlsx | Equipo de datos | resultado de cada revisión de calidad |
| resultados_indicadores.joblib | Equipo de datos | indicadores y pruebas guardados para reutilizarlos |

## Calidad de los datos y limitaciones

- No hay vacíos, duplicados ni valores negativos.
- **85 de 200 registros tienen más envíos entregados que programados.** Puede ser que se sumen envíos atrasados de días anteriores, pero el archivo no lo explica. Por eso la tasa de entrega se calculó solo con los registros consistentes.
- Cada fecha tiene un solo centro, así que no hay datos de los tres centros el mismo día y no se pueden comparar en igualdad de condiciones.
- No se sabe cuál es el plazo comprometido: hay 25 días que "cumplen" con más de 9 horas de entrega.
- 9 días con 0 incidencias, que pueden ser reales o falta de registro.
- La moneda del costo no está indicada.

## Consideraciones éticas

Los resultados no deberían usarse para evaluar a los equipos de cada centro mientras no se aclaren los registros inconsistentes, porque una mala tasa podría deberse a cómo se registra y no a cómo se trabaja. En el dashboard el eje del costo parte en 0 para no exagerar diferencias pequeñas. El dataset no tiene datos personales de clientes ni de repartidores.

## Control de versiones

Cada etapa se subió con un commit propio. El módulo de calidad de datos se trabajó en la rama `calidad-datos` y después se unió a `main`. El historial se puede ver en la pestaña *Commits* del repositorio.
