# Prompt de planeación 3: Exploración de técnicas y diseño conceptual del flujo de trabajo

| | |
|---|---|
| **Fuente** | Diario de trabajo, sesión del **24 de noviembre de 2026** («prompts de planeación») |
| **Fase** | Planeación (antes de escribir código) |
| **Tipo** | Rol + preguntas numeradas |

## Prompt (texto literal del diario)

```text
Actúa como arquitecto de soluciones de visión por computadora y análisis geoespacial. Antes de escribir el código final de un sistema de análisis multitemporal de imágenes satelitales, necesito definir el flujo conceptual de procesamiento y evaluar qué técnicas encajan mejor en cada etapa.
Analiza y propón un diseño conceptual que aborde:
1. Preprocesamiento y limpieza de ruido: Cuándo usar filtro gaussiano, filtro de mediana o filtro bilateral, qué tipo de ruido corrige cada uno y cómo equilibrar la reducción de ruido con la preservación de bordes (como costas, márgenes de agua o fronteras de vegetación).
2. Segmentación y clasificación de regiones: Cómo comparar enfoques basados en umbrales/rangos de color (como HSV u Otsu) frente a clasificación por distancia en espacios como CIELAB o índices espectrales, incluyendo cómo manejar píxeles ambiguos, huecos o solapamientos entre clases.
3. Refinamiento morfológico y recuperación de detalles: Cómo combinar operaciones morfológicas, lógica booleana y análisis de componentes conexas para eliminar ruido fino sin borrar estructuras pequeñas reales (como cuerpos de agua o franjas de transición).
4. Comparación entre fechas y visualización: Cómo estructurar el contraste entre dos momentos temporales para distinguir pérdida, ganancia y estabilidad, y qué salidas visuales y tabulares ayudan a interpretar los resultados.
```

## Pipeline

```
Imagen t₁, t₂
   │
   ▼  1. Preprocesamiento: gaussiano / mediana / bilateral (¿qué ruido? ¿preserva bordes?)
   ▼  2. Segmentación: umbrales HSV/Otsu  vs  distancia en CIELAB / índices espectrales
   ▼  3. Refinamiento: morfología + lógica booleana + componentes conexas
   ▼  4. Comparación t₁ vs t₂: pérdida / ganancia / estabilidad + salidas visuales y tablas
   │
Diseño conceptual → visualizador_pdi.py (filtros, morfología) + niveles_color.py (segmentación)
```

## Cómo se refleja en la versión final

> **Nota de procedencia:** la respuesta de la IA a este prompt no se guardó en el diario. Lo que sigue compara el prompt con el material final del repositorio. Ojo: la presentación `FinalApp/Detección de Impactos del Cambio Climático mediante PDI.pdf` tiene en la portada «Cortés Áviles Yoshua · Montaño Sánchez Daniela · CDMX · Junio 2026», es decir, es **anterior** a estos prompts (24 nov 2026) y de otro equipo. Puede ser uno de los proyectos previos que Yoshua llevó a la sesión del 3 de diciembre. Además, sus fechas (2010, 2014, 2018, 2022, 2026) no coinciden con los mapas del repo (2021-2025). Así que **no es una prueba directa** de que estos prompts produjeran ese resultado.

En el código final:

1. **Preprocesamiento:** el editor PDI tiene gaussiano, mediana y bilateral. La diapositiva 5 dice: «El bilateral suaviza el ruido sin difuminar los bordes». La segmentación usa por defecto una **mediana 3×3** para quitar el ruido de borde entre colores sin cambiar el tono de las regiones.
2. **Segmentación:** se probaron los dos enfoques. En la sesión del 3 de diciembre se usó **distancia en CIELAB** (`segmentacion_lab.py`). La versión final del repositorio usa **niveles de tono en HSV**, porque en un mapa JET el valor está codificado en el tono.
3. **Refinamiento:** morfología (erosión, dilatación, apertura, cierre, gradiente, top-hat, black-hat) y componentes conexas V4/V8 en `visualizador_pdi.py`. Las máscaras booleanas de fondo y sin color están en `niveles_color.py`.
4. **Comparación:** la pestaña «Comparación» tiene tres vistas: evolución por clase, escala de colores (Δ en pp) y cambio de temperatura.

![Mediana 3×3 antes y después](../evidencias/capturas/02b_mediana_acercamiento.png)

## Feedback recibido y corrección

Del diario (3 de diciembre de 2026):

- **Sebastián, sobre el tamaño del kernel:** «filtrar más no siempre es mejor: sin morfología salieron 181 regiones, con un kernel de 5×5 salieron 81 y con uno de 9×9 solo 34. Un kernel grande puede borrar regiones pequeñas que sí son reales». *Acción:* guardar las comparativas para justificar los parámetros. La versión final usa un suavizado pequeño (3×3) por defecto, en la misma línea.
- **El cierre morfológico se extendía hacia el mar** y generaba valores NaN. *Corrección:* intersectar el resultado con la máscara de datos válidos.
- **Emiliano:** la diferencia entre el umbral fijo de 33 °C, que tiene significado térmico, y el de Otsu (27.8 °C), que «solo separa el histograma».
