# Prompt de construcción 5: Núcleo matemático: segmentación por niveles de color

| | |
|---|---|
| **Fuente** | `FinalApp/PROMPTS.md`, sección «Prompt 5» (fecha no registrada en el diario) |
| **Fase** | Construcción de la aplicación |
| **Produce** | `niveles_color.py`: `analizar`, `imagen_segmentada`, `imagen_resaltada`, `filas_csv` |
| **Estructura** | rol → contexto → tarea → especificación matemática → restricciones → criterios de aceptación → formato de salida |

## Prompt (texto literal)

```text
# TAREA
Implementa niveles_color.py (SIN tkinter): la segmentación de mapas en pseudocolor por
niveles de la escala de tono.

# FUNDAMENTO
En un mapa JET el valor físico está codificado en el TONO. Se usa el espacio HSV porque
separa el tono (H) de la intensidad (V) y la pureza (S).

Conversión RGB → HSV (r,g,b ∈ [0,1]):
    V = max(r,g,b) ,   m = min(r,g,b) ,   S = (V − m)/V   (S = 0 si V = 0)
    H = 60° · { (g − b)/(V − m)        si V = r
              { 2 + (b − r)/(V − m)    si V = g
              { 4 + (r − g)/(V − m)    si V = b        (mod 360°)
Usa cv2.cvtColor sobre float32 en [0,1] para obtener H en [0,360) (con uint8 OpenCV
daría H en [0,180): acláralo en un comentario).

# ALGORITMO analizar(img_rgb, n_niveles=7, brillo_min=40, saturacion_min=60,
#                    suavizado="Ninguno", nombres=None)
1. Pre-filtrado opcional con mediana k ∈ {1,3,5,7} para reducir los artefactos JPEG
   en los bordes entre colores.
2. Posición normalizada en la escala (0 = azul, 1 = rojo):
       H_ini = 240° (azul),  H_fin = 0° (rojo)
       pos = (H_ini − H) / (H_ini − H_fin)
       si H > 300° (magentas) → pos = 1 ;   pos = clip(pos, 0, 1)
3. Cuantización uniforme en N niveles:
       etiqueta = min( ⌊pos · N⌋ , N − 1 )
4. Máscaras de exclusión (S y V escalados a [0,255]):
       FONDO     (−1): V < brillo_min           (negro / sin dato)
       SIN_COLOR (−2): ¬FONDO ∧ S < sat_min     (grises, blancos, nubes, texto)
5. Medición, con np.bincount sobre las etiquetas válidas:
       A_i (área aproximada) = nº de píxeles del nivel i
       P_datos = Σ A_i
       %imagen_i = 100 · A_i / (W·H)
       %datos_i  = 100 · A_i / P_datos
6. Metadatos por nivel: índice, número, nombre (de la lista `nombres`, o "Nivel i"),
   rango de tono [H_ini − i·Δ, H_ini − (i+1)·Δ] con Δ = 240/N,
   color representativo = HSV(H_centro, 1, 1) → RGB.

Devuelve un dict: etiquetas (matriz int32), niveles (lista), total, px_fondo,
px_sin_color, px_datos, ancho, alto.

# FUNCIONES AUXILIARES
- imagen_segmentada(res): imagen en colores planos usando una LUT de (N+2) colores
  indexada con la matriz de etiquetas (sin bucles). Sin color → (120,124,135),
  fondo → (11,14,20).
- imagen_resaltada(img, res, i, atenuar=0.18): oscurece todo menos el nivel i y dibuja
  su contorno con cv2.findContours + drawContours en blanco.
- filas_csv(res): tabla exportable con las filas de cada nivel más sin color, fondo,
  área con datos y total.

# CRITERIOS DE ACEPTACIÓN
- Prueba: una rampa horizontal en gris → COLORMAP_JET con N = 4 debe dar ≈ 25 % por nivel.
- Σ A_i + px_fondo + px_sin_color = W·H exactamente.
- Una imagen de 2000×2000 se procesa en < 300 ms.
- Explica por qué el área es aproximada: el píxel es la unidad mínima y los bordes
  mezclan colores.
```

## Pipeline

```
RGB ─► mediana k ─► HSV (float32: H ∈ [0,360)) ─► pos = (240 − H)/240 (H>300 → 1, clip)
    ─► etiqueta = min(⌊pos·N⌋, N−1)
    ─► FONDO (V < brillo_min) = −1 ; SIN_COLOR (S < sat_min) = −2
    ─► bincount → A_i, %imagen, %datos ─► metadatos (rango de tono, color representativo)
```
El paso a paso con imágenes está en [`../evidencias/README.md`](../evidencias/README.md).

## Resultado / evidencia

Verificación de los criterios de aceptación contra el código final, con `python prompts/evidencias/verificar_criterios.py` (salida en [`evidencias/salida_verificacion.txt`](evidencias/salida_verificacion.txt)):

| Criterio del prompt | Resultado |
|---|---|
| Σ A_i + fondo + sin color = W·H | **Cumple** (140 000 = 140 000; en el mapa 2021: 990 000 = 990 000) |
| 2000×2000 en < 300 ms | **Cumple** (~50 ms) |
| Rampa gris → `COLORMAP_JET` con N = 4 ≈ 25 % por nivel | **No cumple tal como está escrito:** sale [37.7, 12.4, 12.6, 37.3] % |
| (diagnóstico) Rampa lineal **en tono** 240°→0° con N = 4 | **Cumple**: [25.0, 24.1, 25.0, 25.9] % |

**Por qué falla el caso JET:** el error está en el caso de prueba, no en el código. `COLORMAP_JET` de OpenCV no es lineal en tono: con gris 0–32 se queda en 240° (azul) y con gris 224–255 se queda en 0° (rojo). Por eso los niveles de los extremos reciben un 12.5 % extra cada uno. El código cuantiza bien el tono, como muestra la rampa lineal en tono.

![Segmentación del mapa 2021](../evidencias/capturas/08_segmentada.png)

## Feedback recibido y corrección

No se registró feedback específico de este prompt ni en el diario ni en el repositorio. La evidencia de que el resultado se aceptó es el código final y la verificación de abajo.

Relacionado con el feedback del 3 de diciembre (**el fondo negro no debe contarse como dato**): la máscara `FONDO = V < brillo_min`, con V = max(R,G,B), usa el mismo criterio que la máscara «max(R,G,B) ≥ 30» del diario. Ver [`17_sesion_3dic_depuracion_pipeline_caracteristicas.md`](17_sesion_3dic_depuracion_pipeline_caracteristicas.md) y la reproducción en `../evidencias/capturas/12_error_fondo_negro.png`.
