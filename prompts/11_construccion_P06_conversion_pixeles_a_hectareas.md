# Prompt de construcción 6: Conversión de píxeles a hectáreas

| | |
|---|---|
| **Fuente** | `FinalApp/PROMPTS.md`, sección «Prompt 6» (fecha no registrada en el diario) |
| **Fase** | Construcción de la aplicación |
| **Produce** | `niveles_color.py`: `ha_por_pixel`, `agregar_hectareas`, columna `area_hectareas` del CSV |
| **Estructura** | rol → contexto → tarea → especificación matemática → restricciones → criterios de aceptación → formato de salida |

## Prompt (texto literal)

```text
# TAREA
Agrega a niveles_color.py la conversión de área en píxeles → hectáreas.

# MODELO
1 ha = 10 000 m². Cada píxel cubre un área fija en el terreno (GSD, Ground Sample Distance).
Dos modos:
- "resolucion": el usuario da R (metros por lado del píxel)
       ha/px = R² / 10 000          Ej.: Landsat R = 30 m → 900 m² = 0.09 ha/px
- "area": el usuario conoce el área real A (ha) de la zona con datos
       ha/px = A / P_datos
  (útil cuando las imágenes son capturas de pantalla y la resolución no es la del satélite;
  además normaliza todos los años a la misma área total)

Después:  ha_i = A_i · ha/px ;   ha_datos = P_datos · ha/px ;   ha_total = W·H · ha/px

# FUNCIONES
- ha_por_pixel(modo, valor, px_datos) → float. Si el valor es inválido o ≤ 0, devuelve 0
  sin lanzar excepción.
- agregar_hectareas(res, modo, valor): añade res["ha_px"], res["ha_datos"],
  res["ha_total"] y a cada nivel nv["ha"] y nv["intensidad"].
- Amplía filas_csv con la columna area_hectareas y una fila final
  "Hectáreas por píxel = X ha (Y m²)".

# CRITERIOS DE ACEPTACIÓN
- 100 px con R = 30 → 9.0 ha.
- Modo área con A = 1000 → Σ ha_i = 1000 (± error de redondeo).
```

## Pipeline

```
modo "resolucion": ha/px = R² / 10 000      (R = 30 m Landsat → 0.09 ha/px; R = 1000 m MODIS → 100 ha/px)
modo "area":       ha/px = A / P_datos
        ─► ha_i = A_i · ha/px ; ha_datos ; ha_total ─► tabla, resumen, CSV, Comparación
```

## Resultado / evidencia

| Criterio del prompt | Resultado |
|---|---|
| 100 px con R = 30 → 9.0 ha | **Cumple** (0.09 ha/px · 100 = 9 ha) |
| Modo área con A = 1000 → Σ ha_i = 1000 | **Cumple** (1000.000000) |
| Valor inválido o ≤ 0 → 0 sin excepción | **Cumple** |

Tabla real del mapa 2021 con R = 1000 m (MODIS): [`../evidencias/capturas/10_tabla_niveles_2021.csv`](../evidencias/capturas/10_tabla_niveles_2021.csv). En la interfaz aparece el cálculo «1 píxel = 900.00 m² = 0.090000 ha» con el valor por defecto de 30 m:

![Conversión en la interfaz](../evidencias/capturas_interfaz/02_niveles_segmentada.png)

## Feedback recibido y corrección

No se registró feedback específico de este prompt ni en el diario ni en el repositorio. La evidencia de que el resultado se aceptó es el código final y la verificación de abajo.

*Observación:* la interfaz usa **30 m** por defecto (Landsat), pero los mapas son MODIS de **1 km/píxel** (diapositiva 4). La presentación usa 1000 m (`imagenes_presentacion/generar_imagenes.py`). Para hectáreas reales hay que escribir 1000 en la interfaz.
