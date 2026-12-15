# Sesión del 3 de diciembre: prompts del pipeline de características y depuración del «error del mar»

| | |
|---|---|
| **Fuente** | Diario de trabajo, sesión del **3 de diciembre de 2026** («pipeline de características y el error del mar») |
| **Fase** | Desarrollo y depuración |
| **Produjo** | `pipeline_caracteristicas.py`, `caracteristicas_equipo4.csv`, `PDI-Proyecto-Equipo4.zip` y las figuras `golfo_lst_celsius_2018_*` |

> **Importante:** el diario describe estos prompts pero **no transcribe su texto**. El código y las salidas de esa sesión **tampoco están en este repositorio**: `pipeline_caracteristicas.py`, `segmentacion_lab.py`, el CSV, el ZIP, los mapas LST 2010-2026 y las figuras comparativas de 2018. Por eso aquí se documentan el objetivo, el pipeline, los resultados y el feedback **tal como los registró el diario**, sin inventar el texto de los prompts.

## Los cuatro prompts (según el diario)

Cada uno tiene su propio archivo: [18](18_sesion_3dic_P1_color_a_temperatura_CIELAB.md) · [19](19_sesion_3dic_P2_textura_GLCM.md) · [20](20_sesion_3dic_P3_descriptores_de_forma.md) · [21](21_sesion_3dic_P4_depuracion_resultados_raros.md).

«Dividimos los prompts en cuatro partes»:

| # | Objetivo del prompt | Restricciones comunes |
|---|---|---|
| 1 | Convertir color a temperatura con **CIELAB** | Solo OpenCV y NumPy («nada de deep learning ni scikit-image») |
| 2 | Calcular la **GLCM** dentro de la máscara | La IA debe justificar las fórmulas antes de escribir código |
| 3 | Sacar **descriptores geométricos** de las componentes conexas | ″ |
| 4 | **Diagnosticar resultados raros** (prompt de depuración) | Llevar un síntoma medible, algo visible en la imagen y una hipótesis (Emiliano) |

## Pipeline

```
5 mapas LST del Golfo de México (GEE: 2010, 2014, 2018, 2022, 2026)
   │
   ▼  PREPROCESAMIENTO
   │   máscara de datos válidos: max(R,G,B) ≥ 30  →  apertura 3×3
   ▼  SEGMENTACIÓN (segmentacion_lab.py, reutilizada)
   │   distancia en CIELAB a los 8 colores de la paleta → nivel → temperatura
   │   umbral fijo 33 °C (significado térmico)  vs  Otsu en NumPy sobre tierra (27.8 °C)
   │   limpieza por estabilidad: XOR entre máscaras
   │   cierre morfológico ∩ máscara válida (evita NaN en el mar)
   ▼  CARACTERÍSTICAS
   │   textura GLCM: pares válidos a distancia 1, 4 direcciones (0°, 45°, 90°, 135°),
   │                 8 niveles, matriz simétrica y NORMALIZADA → contraste, homogeneidad,
   │                 energía, entropía
   │   forma: circularidad 4πA/P², relación de aspecto, solidez A / A_convexa
   ▼
caracteristicas_equipo4.csv  (23 características por imagen)
salidas: <imagen>_<NN>_<etapa>.png
```

## Resultados registrados en el diario

- CSV con **23 características por imagen** para los 5 mapas.
- **GLCM:** 2014 tuvo la mayor entropía (**1.40**) y la menor energía (**0.52**).
- **Morfología:** 181 regiones sin morfología, 81 con un kernel de 5×5 y 34 con uno de 9×9.
- **Umbral:** fijo de 33 °C contra Otsu de 27.8 °C.
- **Figuras:** `golfo_lst_celsius_2018_cmp_mascara_mar.png` y `golfo_lst_celsius_2018_00_resumen.png`, que presentó Emiliano (no están en el repo).

## Feedback recibido y corrección

| # | Problema (feedback) | Quién lo detectó | Corrección |
|---|---|---|---|
| 1 | La IA **confundió nuestro reto con el de calles oscuras** | Equipo (Dylan lo anota en su reflexión) | Se le aclaró el contexto del proyecto |
| 2 | La IA **no pudo descargar los TIFF estatales** desde Drive | Carolina | Se trabajó con los 5 mapas disponibles. Agregar los TIFF quedó pendiente |
| 3 | **2026 marcaba 0 % de estrés:** el TIF era casi todo azul, pero la vista previa PNG se veía naranja | Emiliano | Las figuras comparativas se cambiaron de 2026 a **2018**. Verificar las fechas del compuesto de 2026 quedó pendiente |
| 4 | **Error del mar:** en CIELAB, el negro del mar quedaba más cerca del rojo oscuro de 45 °C y se contaba como muy caliente. En 2018 la media era **41.2 °C** con el mar y **27.9 °C** sin él | Equipo; Carolina lo cuantificó | Máscara de datos válidos **max(R,G,B) ≥ 30** + **apertura 3×3** |
| 5 | El **cierre morfológico se extendía al mar** y generaba **NaN** | Equipo | Intersección del resultado con la máscara válida |
| 6 | Quedaba un **`import` de scikit-image** en la función de Otsu | Carolina (revisión línea por línea) | Otsu se implementó con NumPy sobre los píxeles de tierra |
| 7 | La **entropía de la GLCM** no coincidía con la de las notas de clase porque **faltaba normalizar la matriz** | Carolina | Matriz simétrica y normalizada |
| 8 | La IA **clasificó mal el mar en su explicación** | Dylan | Revisar las respuestas contra la imagen y el histograma |
| 9 | Casi 20 min atorados con el «mar negro» | Sebastián (controlador del tiempo) | Se dejó para el final y se avanzó con los descriptores de forma |

## Relación con la versión final (evidencia reproducible)

El repositorio no muestra en qué orden se hicieron las cosas: tiene un solo commit. La aplicación final (`FinalApp/niveles_color.py`) segmenta por tono en HSV en lugar de por distancia en CIELAB, y usa el mismo criterio que la corrección del error del mar: la máscara **`FONDO = V < brillo_min`** usa **V = max(R,G,B)**, el mismo criterio que la máscara «max(R,G,B) ≥ 30» del diario, con un umbral de 40 por defecto.

Reproducción con el mapa del repositorio (`Temperatura_Golfo_2021.png`, escala 15–45 °C), generada por `evidencias/generar_evidencias.py`:

| | T media estimada | % IST (caliente) |
|---|---|---|
| Sin máscaras (brillo 0, saturación 0): el negro tiene H = 0° y cae en el nivel rojo | **40.05 °C** | 84.2 % |
| Con máscaras (brillo 40, saturación 60) | **36.85 °C** | 66.2 % |

![Error del fondo negro reproducido](../evidencias/capturas/12_error_fondo_negro.png)

*Estos números son de la reproducción en el mapa 2021 del repo, **no** los de 2018 del diario (41.2 → 27.9 °C), cuyas imágenes no están en el repositorio.*
