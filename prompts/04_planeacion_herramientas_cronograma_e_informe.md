# Prompt de planeación 4: Planificación, herramientas y estructura documental previa

| | |
|---|---|
| **Fuente** | Diario de trabajo, sesión del **24 de noviembre de 2026** («prompts de planeación») |
| **Fase** | Planeación (antes de escribir código) |
| **Tipo** | Rol + preguntas numeradas |

## Prompt (texto literal del diario)

```text
Actúa como líder técnico de un equipo pequeño de desarrollo académico. Vamos a iniciar desde cero un proyecto de procesamiento digital de imágenes aplicado a datos satelitales con un calendario corto (por ejemplo, tres semanas divididas en sprints) y entrega de informe técnico.
Ayúdame a organizar el arranque del proyecto con:
1. Selección del stack tecnológico: Qué librerías y herramientas convienen para adquisición/exploración de datos, procesamiento de arreglos e imágenes, visualización y redacción técnica (por ejemplo, Python, OpenCV, NumPy, SciPy, Matplotlib, Google Earth Engine/Drive y herramientas de documentación como LaTeX o editores de texto).
2. Reparto de tareas y cronograma: Cómo dividir responsabilidades y actividades en sprints cortos (levantamiento de datos y entorno, núcleo de procesamiento y segmentación, validación de resultados y redacción final).
3. Esquema del informe técnico: Qué capítulos y secciones incluir desde el inicio para ir documentando el progreso sin dejarlo todo para el final (introducción, marco teórico, desarrollo metodológico, resultados/discusión y conclusiones).
```

## Pipeline

```
Equipo de 5 · calendario corto · informe técnico
   │
   ▼  PROMPT 4 (rol: líder técnico)
   │   1. Stack: Python, OpenCV, NumPy, SciPy, Matplotlib, GEE/Drive, LaTeX
   │   2. Sprints: datos y entorno → núcleo de segmentación → validación → redacción
   │   3. Esquema del informe: introducción, marco teórico, metodología, resultados, conclusiones
   ▼
Stack final: Python + Tkinter + OpenCV + NumPy + Pillow + Matplotlib (sin deep learning)
```

## Cómo se refleja en la versión final

> **Nota de procedencia:** la respuesta de la IA a este prompt no se guardó en el diario. Lo que sigue compara el prompt con el material final del repositorio. Ojo: la presentación `FinalApp/Detección de Impactos del Cambio Climático mediante PDI.pdf` tiene en la portada «Cortés Áviles Yoshua · Montaño Sánchez Daniela · CDMX · Junio 2026», es decir, es **anterior** a estos prompts (24 nov 2026) y de otro equipo. Puede ser uno de los proyectos previos que Yoshua llevó a la sesión del 3 de diciembre. Además, sus fechas (2010, 2014, 2018, 2022, 2026) no coinciden con los mapas del repo (2021-2025). Así que **no es una prueba directa** de que estos prompts produjeran ese resultado.

- **Stack final** (diapositiva 6): «Python, Tkinter, OpenCV, NumPy y Matplotlib». En `FinalApp/PROMPTS.md` (prompt 0) quedó escrito como restricción global: código vectorizado con NumPy/OpenCV, sin bucles por píxel, y módulos de cálculo separados de la interfaz.
- **Roles del equipo** (diario): líder y coordinador (Yoshua), analista y crítica (Carolina), diseñador y controlador (Sebastián), tester y secretario (Dylan), programador y portavoz (Emiliano).
- **Estructura documental:** la presentación sigue el esquema que pedía el punto 3: problema → solución → adquisición de datos → marco teórico → programa → segmentación → hectáreas y temperatura → conclusiones.

## Feedback recibido y corrección

Del diario:

- **11 de noviembre (Yoshua):** «nos faltó definir tiempos y responsables antes de empezar». El balance del equipo dice: «hay que repartir tareas desde el principio, tener un espacio común y guardar evidencias».
- **3 de diciembre (Sebastián):** la sesión se dividió en **15 minutos para preparar, 60 para desarrollar y 15 para cerrar**. El problema del mar se dejó para el final para no gastar todo el tiempo en él.
- **3 de diciembre (Yoshua):** «tener un solo repositorio con una versión principal para no duplicar trabajo».
- **3 de diciembre (Carolina):** revisó el código línea por línea para confirmar que solo se usaran OpenCV y NumPy, y encontró un `import` de scikit-image en la función de Otsu. *Corrección:* Otsu se implementó con NumPy.
