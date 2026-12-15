# Prompt de planeación 2: Definición del problema, alcance y viabilidad técnica

| | |
|---|---|
| **Fuente** | Diario de trabajo, sesión del **24 de noviembre de 2026** («prompts de planeación») |
| **Fase** | Planeación (antes de escribir código) |
| **Tipo** | Rol + preguntas numeradas |

## Prompt (texto literal del diario)

```text
Actúa como consultor de proyectos de ingeniería y ciencias de datos ambientales. Quiero plantear desde cero un proyecto académico para detectar y cuantificar cambios en la cobertura terrestre o impactos asociados al cambio climático en una zona costera usando imágenes satelitales y técnicas de Procesamiento Digital de Imágenes (filtros de suavizado/ruido, segmentación, morfología matemática y comparación multitemporal).
Ayúdame a estructurar la fase previa al desarrollo respondiendo:
1. Planteamiento del problema: Cómo redactar de forma clara el problema ambiental, las limitaciones del monitoreo manual y el valor de usar imágenes satelitales abiertas y análisis multitemporal (t₁ vs. t₂).
2. Definición del alcance y categorías: Cómo acotar la región de estudio, el periodo temporal y las categorías de cobertura o estado (por ejemplo, cuerpos de agua/zona costera, vegetación/humedales, zonas de transición y suelos áridos o degradados) para que el análisis sea medible y realista.
3. Riesgos y supuestos iniciales: Qué factores externos pueden sesgar los resultados desde el inicio (nubes, sombras, diferencias de resolución espacial, errores de alineación/georreferenciación o pérdida de gradación al discretizar colores) y cómo prevenirlos en el diseño.
4. Objetivos y métricas base: Qué objetivos generales y particulares plantear y qué métricas cuantitativas conviene definir desde el principio (superficie en hectáreas, porcentaje de cobertura, cambio porcentual, tasa de cambio y fragmentación).
```

## Pipeline

```
Idea 1 (Yoshua): monitoreo de territorios con imágenes satelitales
   │
   ▼  PROMPT 2 (rol: consultor de proyectos ambientales)
   │   1. Planteamiento del problema (monitoreo manual vs. análisis multitemporal t₁ vs. t₂)
   │   2. Alcance: región, periodo, categorías de cobertura
   │   3. Riesgos: nubes, sombras, resolución, alineación, pérdida de gradación
   │   4. Objetivos y métricas: ha, %, cambio %, tasa de cambio, fragmentación
   ▼
Planteamiento → clases TWI / TVI / IST → métricas que calcula niveles_color.py
```

## Cómo se refleja en la versión final

> **Nota de procedencia:** la respuesta de la IA a este prompt no se guardó en el diario. Lo que sigue compara el prompt con el material final del repositorio. Ojo: la presentación `FinalApp/Detección de Impactos del Cambio Climático mediante PDI.pdf` tiene en la portada «Cortés Áviles Yoshua · Montaño Sánchez Daniela · CDMX · Junio 2026», es decir, es **anterior** a estos prompts (24 nov 2026) y de otro equipo. Puede ser uno de los proyectos previos que Yoshua llevó a la sesión del 3 de diciembre. Además, sus fechas (2010, 2014, 2018, 2022, 2026) no coinciden con los mapas del repo (2021-2025). Así que **no es una prueba directa** de que estos prompts produjeran ese resultado.

En la presentación y en el código final:

- **Problema** (diapositiva 2): «El cambio climático ocurre de forma gradual e imperceptible sin monitoreo sistemático». El monitoreo manual tiene «cobertura geográfica limitada, poca reproducibilidad y cambios de 0.1–0.5 °C por año difíciles de detectar». Como solución se usan imágenes MODIS en Google Earth Engine.
- **Categorías** (diapositiva 5): **TWI** (agua/humedad, temperaturas bajas), **TVI** (cobertura vegetal, intermedias) e **IST** (zonas calientes o suelo expuesto).
- **Métricas implementadas** en `FinalApp/niveles_color.py`: píxeles, % de la imagen, % del área con datos, hectáreas (`ha_por_pixel`) y cambio entre el primer y el último año en °C, °C/año, puntos porcentuales y ha (`analisis_temperatura`). La **fragmentación** se propuso en el prompt, pero no llegó a la versión final.

![Evolución por clase 2021-2025](../evidencias/capturas/14_evolucion_por_clase.png)

## Feedback recibido y corrección

Del diario (3 de diciembre de 2026), sobre los **riesgos** que pedía el punto 3:

- El riesgo de que el fondo o el mar se cuente como dato sí ocurrió. En 2018, la media era de **41.2 °C con el mar incluido y 27.9 °C con solo tierra**.
- **Carolina:** «un programa que corre sin fallar no necesariamente da resultados correctos… Para lo que sigue, propongo revisar qué píxeles entran en el denominador de cada índice».
- *Relacionado:* la versión final calcula dos porcentajes, **% de la imagen** y **% del área con datos**. El segundo no cuenta el fondo negro ni los grises (prompt 5 de construcción).
