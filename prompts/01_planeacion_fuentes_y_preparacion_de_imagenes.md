# Prompt de planeación 1: Fuentes, descarga y preparación de imágenes satelitales

| | |
|---|---|
| **Fuente** | Diario de trabajo, sesión del **24 de noviembre de 2026** («prompts de planeación») |
| **Fase** | Planeación (antes de escribir código) |
| **Tipo** | Rol + preguntas numeradas |

## Prompt (texto literal del diario)

```text
Actúa como especialista en teledetección y datos geoespaciales. Necesito obtener imágenes satelitales (por ejemplo, de regiones costeras como el Golfo de México o Veracruz) para un proyecto de análisis ambiental y detección de cambios con Procesamiento Digital de Imágenes en Python.
Explícame de forma práctica y detallada:
1. De dónde obtener las imágenes: Qué plataformas y catálogos gratuitos existen (como Google Earth Engine, NASA Earthdata / LP DAAC para colecciones como MOD13Q1, o catálogos de Sentinel-2 y Landsat), qué diferencias hay entre exportar desde Google Earth Engine frente a descargar productos directos, y qué criterios considerar (resolución espacial, fecha/temporalidad, cobertura de nubes y recorte de área de interés).
2. Formatos y conservación de datos: Qué formatos convienen para conservar la información espacial y de píxeles sin degradación (por ejemplo, GeoTIFF para datos georreferenciados o multibanda y PNG sin pérdida para vistas/mapas procesados), y qué limitaciones tienen formatos como GIF (paleta limitada a 256 colores) o compresiones con pérdida frente a un análisis de píxeles.
3. Espacios de color y representación: Qué ventajas y limitaciones tiene trabajar en espacios perceptualmente uniformes como CIELAB frente a RGB o HSV al segmentar regiones con gradientes o zonas de baja saturación, así como cuándo conviene usar bandas/índices espectrales (NDVI, NDWI) frente a imágenes visuales o mapas de calor.
Dame una guía clara paso a paso de cómo buscar, filtrar, recortar y exportar/preparar las imágenes antes de empezar a programar el procesamiento.
```

## Pipeline

```
Necesidad: mapas satelitales de una zona costera en varios años
   │
   ▼  PROMPT 1 (rol: especialista en teledetección)
   │   1. ¿De dónde? GEE, NASA Earthdata/LP DAAC, Sentinel-2, Landsat
   │   2. ¿En qué formato? GeoTIFF (datos) / PNG sin pérdida (vistas) / evitar GIF y JPEG
   │   3. ¿En qué espacio de color? CIELAB vs RGB/HSV; índices (NDVI, NDWI) vs mapas de calor
   ▼
Guía: buscar → filtrar (fecha, nubes) → recortar AOI → exportar
   │
   ▼
Datos usados: mapas de temperatura MODIS en pseudocolor exportados de Google Earth Engine
```

## Cómo se refleja en la versión final

> **Nota de procedencia:** la respuesta de la IA a este prompt no se guardó en el diario. Lo que sigue compara el prompt con el material final del repositorio. Ojo: la presentación `FinalApp/Detección de Impactos del Cambio Climático mediante PDI.pdf` tiene en la portada «Cortés Áviles Yoshua · Montaño Sánchez Daniela · CDMX · Junio 2026», es decir, es **anterior** a estos prompts (24 nov 2026) y de otro equipo. Puede ser uno de los proyectos previos que Yoshua llevó a la sesión del 3 de diciembre. Además, sus fechas (2010, 2014, 2018, 2022, 2026) no coinciden con los mapas del repo (2021-2025). Así que **no es una prueba directa** de que estos prompts produjeran ese resultado.

Según la presentación final (`FinalApp/Detección de Impactos del Cambio Climático mediante PDI.pdf`, diapositiva 4, «3. Adquisición de datos»):

| Decisión | Lo que se usó |
|---|---|
| Plataforma | Google Earth Engine |
| Producto | Sensor MODIS **MOD11A1** (temperatura superficial), 1 km/píxel |
| Región | Rectángulo [-98°, 18°] a [-80°, 31°]: todo el Golfo de México |
| Fechas | 2010, 2014, 2018, 2022 y 2026 (15 de marzo), ventana de 5 días con **mediana** para limpiar nubes |
| Conversión | Valor × 0.02 − 273.15 → °C; rango calibrado de 15 a 45 °C |
| Formato | **GeoTIFF** de ~4 MB por archivo, con paleta térmica de 8 colores |

En el repositorio están los mapas que usa la aplicación: `FinalApp/Temperatura_Golfo_2021.png` … `2025.png`. Son PNG RGBA de 900×1100 px en pseudocolor, con el mar en negro (sin dato). Son PNG sin pérdida, uno de los formatos que menciona el punto 2 del prompt.

![Mapa 2021 tal como se exportó](../evidencias/capturas/00_original_rgba.png)

## Feedback recibido y corrección

Del diario (sesión del 3 de diciembre de 2026):

- **La IA no pudo descargar los TIFF estatales desde Drive.** Carolina consiguió los TIFF de Tamaulipas, Chiapas, CDMX, Baja California Sur y Guerrero, pero no se usaron. *Corrección:* se trabajó solo con los mapas que sí se tenían. Quedó pendiente agregar los TIFF estatales.
- **El TIF de 2026 no coincidía con su vista previa.** El mapa de 2026 marcaba 0 % de estrés: «el TIF de 2026 es casi todo azul, aunque la vista previa en PNG se ve naranja». *Corrección:* las figuras comparativas se hicieron con 2018. Quedó pendiente «verificar las fechas del compuesto de 2026».
- **Aprendizaje (Dylan):** «La IA necesita contexto muy preciso y hay que comprobar lo que dice».
