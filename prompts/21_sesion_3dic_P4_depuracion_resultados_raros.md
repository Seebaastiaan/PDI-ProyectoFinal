# Prompt 4 de la sesión del 3 dic: diagnosticar resultados raros (depuración)

| | |
|---|---|
| **Fuente** | Diario de trabajo, sesión del **3 de diciembre de 2026**, sección «Uso de IA y depuración» |
| **Fase** | Desarrollo y depuración del pipeline de características |

> **El texto de este prompt no se transcribió en el diario**, y el código y las salidas de esa sesión no están en este repositorio. Aquí solo se documenta lo que registró el diario. Resumen de la sesión: [17](17_sesion_3dic_depuracion_pipeline_caracteristicas.md).

## Objetivo del prompt

Pedirle a la IA un diagnóstico cuando un resultado no tiene sentido. Emiliano explicó este prompt al grupo.

Restricciones que el diario indica para los cuatro prompts: «solo usara OpenCV y NumPy (nada de deep learning ni scikit-image)» y «que justificara las fórmulas antes de escribir código».

## Pipeline

```
síntoma MEDIBLE (p. ej. «la media de 2018 da 41.2 °C», «2026 da 0 % de estrés»)
  + algo que SE VE en la imagen (el mar negro, el TIF casi todo azul)
  + una HIPÓTESIS (el negro está más cerca del rojo en CIELAB)
  ─► diagnóstico ─► corrección ─► figura de antes/después
```
Estructura según la reflexión de Emiliano: «un buen prompt de depuración lleva tres cosas: un síntoma que se pueda medir, algo que se vea en la imagen y una hipótesis».

## Resultado y feedback recibido

| Síntoma | Diagnóstico | Corrección |
|---|---|---|
| La IA confundió nuestro reto con el de **calles oscuras** | Faltaba contexto | Se le aclaró el contexto del proyecto |
| La IA **no pudo descargar los TIFF estatales** de Drive | Limitación de acceso | Se trabajó con los 5 mapas disponibles |
| **2026 marca 0 % de estrés** | El TIF de 2026 es casi todo azul, aunque la vista previa PNG se ve naranja | Las figuras se hicieron con **2018**. Verificar las fechas del compuesto quedó pendiente |
| **Media de 2018 = 41.2 °C** (demasiado alta) | El mar negro se clasificaba como 45 °C | Máscara válida + apertura: **27.9 °C** |
| **NaN** tras el cierre | El cierre invadía el mar | Intersección con la máscara válida |

Evidencias que menciona el diario (no están en el repo): `golfo_lst_celsius_2018_cmp_mascara_mar.png`, `golfo_lst_celsius_2018_00_resumen.png`, `caracteristicas_equipo4.csv` y `PDI-Proyecto-Equipo4.zip`.
