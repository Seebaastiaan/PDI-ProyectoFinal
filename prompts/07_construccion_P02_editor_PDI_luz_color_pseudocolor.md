# Prompt de construcción 2: Editor PDI: luz, color y pseudocolor

| | |
|---|---|
| **Fuente** | `FinalApp/PROMPTS.md`, sección «Prompt 2» (fecha no registrada en el diario) |
| **Fase** | Construcción de la aplicación |
| **Produce** | `visualizador_pdi.py` (luz, color, pseudocolor, composición alfa) |
| **Estructura** | rol → contexto → tarea → especificación matemática → restricciones → criterios de aceptación → formato de salida |

## Prompt (texto literal)

```text
# TAREA
Implementa visualizador_pdi.py: un editor no destructivo. Se guarda la imagen ORIGINAL y
cada cambio de parámetro re-ejecuta procesar(original) completo. El recálculo se retrasa
150 ms con root.after (debounce) para que mover un slider no lo dispare en cada paso.
Vista "Resultado | Original" para comparar.

Pipeline en este ORDEN exacto (f = imagen de entrada, r ∈ [0,255]):

## 1. Luz
- Brillo (k ∈ [0,3], 1 = sin cambio):         g = k · f
- Contraste (k ∈ [0,3]):                       g = μ + k (f − μ),  μ = media de la luminancia
- Gamma (γ ∈ [0.1,3]), con LUT de 256 valores: s = 255 · (r / 255)^(1/γ)
- Exposición (EV ∈ [−2,2]):                    g = clip(f · 2^EV, 0, 255)

## 2. Color
- Saturación (k ∈ [0,3]): interpolar con la versión en gris
      L = 0.299 R + 0.587 G + 0.114 B ;   g = L + k (f − L)
- Temperatura de color (t ∈ [−100,100]):  R' = R + 0.5 t ,  B' = B − 0.5 t  (con clip)
- Pseudocolor: convertir a gris I y aplicar una LUT de colormap
  (cv2.applyColorMap: JET, HOT, OCEAN, BONE, COOL) más un colormap propio "Chochua"
  creado con matplotlib LinearSegmentedColormap.
  Es la operación clave del proyecto: transforma intensidad → color para que el módulo
  de niveles pueda medirla.

## 3. Composición alfa
Al abrir PNG con transparencia, componer sobre negro:  C = α F + (1 − α) · 0.
El negro se interpretará después como "fondo / sin dato".

# RESTRICCIONES
- Ningún filtro activo por defecto (en una versión anterior el bilateral venía activado
  y las imágenes a color salían grises: evítalo).
- Reset y Abrir deben tardar < 1 s con fotos de 12 MP. Reconstruye la vista previa una
  sola vez, no por cada slider.
- Guardar en PNG conserva la opacidad.

# SALIDA
Código completo del archivo con las secciones de Prompt 3 y Prompt 4 marcadas como
"# TODO" para completarlas en los siguientes turnos.
```

## Pipeline

```
original (PIL RGBA, se guarda intacta)
  │  cada cambio de slider → debounce 150 ms → procesar(original) completo
  ▼
LUZ: brillo k·f → contraste μ + k(f−μ) → gamma (LUT) → exposición f·2^EV
  ▼
COLOR: saturación L + k(f−L) → temperatura de color R±0.5t → pseudocolor (applyColorMap / «Chochua»)
  ▼
alfa: C = αF + (1−α)·0  (el negro = sin dato)
  ▼
[TODO P3: detalle y morfología] [TODO P4: segmentación, frecuencia, geometría]
```

## Resultado / evidencia

Editor con la vista «Resultado | Original» y las pestañas Luz, Color, Detalle, Geom., Morfo., Seg. y Frec. La captura muestra el mapa de 2021 cargado sin ningún filtro activo, que es lo que exige el prompt:

![Editor PDI](../evidencias/capturas_interfaz/01_pestana_PDI.png)

## Feedback recibido y corrección

Errores de una versión anterior, documentados en `FinalApp/LEEME.md` y que el prompt ya incluye como restricciones:

| Problema observado | Corrección |
|---|---|
| Las imágenes a color salían **grises** al abrirlas porque el filtro bilateral venía activado por defecto | Ningún filtro activo por defecto |
| **Reset y Abrir tardaban ~15 s** con fotos grandes | La vista previa se reconstruye una sola vez: ahora tarda **< 1 s** |
| Se perdía la transparencia | «La opacidad se conserva al guardar en PNG» |
