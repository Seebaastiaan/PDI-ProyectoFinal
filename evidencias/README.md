# Evidencias: segmentación por niveles de color, paso a paso

Todas las imágenes de `capturas/` las genera [`generar_evidencias.py`](generar_evidencias.py). El script importa el código real del proyecto (`FinalApp/niveles_color.py`) y comprueba que los pasos intermedios dan **exactamente** las mismas etiquetas que `niveles_color.analizar()` (`np.array_equal` → `True`). Las capturas de `capturas_interfaz/` se tomaron de la aplicación real con [`capturar_interfaz.py`](capturar_interfaz.py).

**Entrada:** `FinalApp/Temperatura_Golfo_2021.png` (900×1100 px, RGBA, mapa térmico MODIS en pseudocolor: azul = frío, rojo = caliente; el mar en negro = sin dato).
**Parámetros:** los valores por defecto de la interfaz: **7 niveles**, **brillo mínimo 40**, **saturación mínima 60**, **suavizado 3×3**, nombres `TWI, TWI, TVI, TVI, TVI, IST, IST`. Para hectáreas y temperatura se usan los valores de la presentación: **R = 1000 m** (MODIS 1 km/píxel) y escala **15–45 °C**.
**Números:** todos salen de [`capturas/resultados.txt`](capturas/resultados.txt).

```bash
python evidencias/generar_evidencias.py     # desde la raíz del repo
```

![Resumen del pipeline](capturas/00_resumen_pipeline.png)

---

## Paso 0: imagen original (RGBA)

![](capturas/00_original_rgba.png)

El PNG tiene canal alfa. El **1.03 %** de los píxeles no es totalmente opaco (en la captura se ven sobre un tablero gris). En el mapa, el color codifica la temperatura con una escala tipo JET: azul → cian → verde → amarillo → naranja → rojo.

## Paso 1: composición sobre negro

![](capturas/01_compuesta_sobre_negro.png)

Se hace igual que `visualizador_niveles.py` al abrir una imagen: `Image.alpha_composite(negro, imagen)`. La fórmula es **C = α·F + (1 − α)·0**. Lo transparente queda negro y después se interpretará como **fondo / sin dato**.

## Paso 2: filtro de mediana 3×3

![](capturas/02_mediana_3x3.png)
![](capturas/02b_mediana_acercamiento.png)

`cv2.medianBlur(rgb, 3)`: g(x,y) = mediana{ f(s,t) : (s,t) ∈ vecindad 3×3 }. Quita los píxeles sueltos de ruido, como los puntos azules del mar en el acercamiento, y los colores mezclados de los bordes. Conserva el borde de la costa. En este mapa cambia el color del **39.07 %** de los píxeles, casi siempre de forma mínima.

## Paso 3: conversión a HSV

![](capturas/03_canales_hsv.png)

`cv2.cvtColor(rgb.astype(float32)/255, COLOR_RGB2HSV)`. Con float32 OpenCV devuelve **H en [0°, 360°)**; con uint8 daría [0, 180). HSV separa los tres componentes que se necesitan:

- **H (tono):** *dónde* está el color en la escala, es decir, el valor de temperatura.
- **S (saturación):** qué tan puro es el color. Sirve para detectar grises, blancos y texto.
- **V (brillo) = max(R, G, B):** sirve para detectar el negro (fondo o mar).

En el canal H, el mar negro aparece como rojo (H = 0°). Es el origen del «error del mar» (ver el paso 11).

## Paso 4: posición normalizada en la escala

![](capturas/04_posicion_en_escala.png)

**pos = (240° − H) / (240° − 0°)**: 0 = azul (frío) y 1 = rojo (caliente). Los magentas (H > 300°) se asignan a 1 y después se recorta con `clip(pos, 0, 1)`. La imagen continua de `pos` ya es una «temperatura relativa» por píxel.

## Paso 5: cuantización en N = 7 niveles (todavía sin máscaras)

![](capturas/05_cuantizacion_sin_mascaras.png)

**etiqueta = min(⌊pos · N⌋, N − 1)**. Cada nivel abarca Δ = 240°/7 ≈ 34.3° de tono. Sin máscaras, **el 100 % de los píxeles oscuros (el mar) cae en el nivel 7 (rojo)**, porque el negro tiene H = 0°. Esto inflaría la temperatura.

## Paso 6: máscara de fondo (V < 40)

![](capturas/06_mascara_fondo.png)

Blanco = píxel de **fondo** (etiqueta −1): V = max(R,G,B) < 40. En 2021 es el **53.33 %** de la imagen (el mar y las zonas sin dato). Usa el mismo criterio que la corrección del «error del mar» que registra el diario el 3 de diciembre (máscara `max(R,G,B) ≥ 30`).

## Paso 7: máscara de sin color (S < 60)

![](capturas/07_mascara_sin_color.png)

Píxeles no negros con S < 60 (grises, blancos, nubes, texto) → etiqueta −2. En este mapa es el **0.000 %**: la imagen no tiene grises ni texto, así que la máscara sale vacía. Con otras capturas, por ejemplo con leyenda o etiquetas, sí actúa.

## Paso 8: imagen segmentada

![](capturas/08_segmentada.png)

`niveles_color.imagen_segmentada(res)`: cada nivel se pinta con un color plano (el centro de su rango de tono), usando una LUT de N + 2 colores indexada con la matriz de etiquetas, sin bucles. El fondo queda en (11,14,20) y lo sin color en gris (120,124,135). `analizar()` tardó **8.8 ms** en esta imagen.

## Paso 9: resaltar un nivel o una clase

| Nivel 6 (IST, «Alto») | Nivel 7 (IST, «Muy alto») | Clase IST completa |
|---|---|---|
| ![](capturas/09_resaltado_nivel_6_IST.png) | ![](capturas/09_resaltado_nivel_7_IST.png) | ![](capturas/09c_resaltado_clase_IST.png) |

`niveles_color.imagen_resaltada(img, res, i)` atenúa todo lo demás al 18 % y dibuja en blanco el contorno de la región (`cv2.findContours` + `drawContours`). Es lo que hace la vista «Resaltar nivel» de la interfaz.

## Paso 10: medición, área, porcentaje y hectáreas

![](capturas/10_distribucion_niveles.png)

`np.bincount` sobre las etiquetas válidas da **A_i** (píxeles del nivel i). Después:
**%imagen_i = 100·A_i/(W·H)**, **%datos_i = 100·A_i/P_datos** y **ha_i = A_i · R²/10 000** (R = 1000 m → 100 ha/px).

| Nivel | Clase | Píxeles | Hectáreas | % imagen | % con datos |
|---|---|---:|---:|---:|---:|
| 1 | TWI | 6 267 | 626 700 | 0.63 | 1.36 |
| 2 | TWI | 4 120 | 412 000 | 0.42 | 0.89 |
| 3 | TVI | 16 481 | 1 648 100 | 1.66 | 3.57 |
| 4 | TVI | 39 373 | 3 937 300 | 3.98 | 8.52 |
| 5 | TVI | 89 948 | 8 994 800 | 9.09 | 19.47 |
| 6 | IST | 225 915 | 22 591 500 | 22.82 | 48.89 |
| 7 | IST | 79 967 | 7 996 700 | 8.08 | 17.31 |
| | **Área con datos** | 462 071 | 46 207 100 | 46.67 | 100 |
| | Fondo | 527 929 | | 53.33 | |

**Comprobación de conservación del área:** Σ A_i + fondo + sin color = **990 000 = 900 × 1100** ✔.
Tabla completa (el mismo formato que «Exportar CSV»): [`capturas/10_tabla_niveles_2021.csv`](capturas/10_tabla_niveles_2021.csv).

## Paso 10b: leyenda

![](capturas/11_leyenda.png)

`niveles_color.leyenda(res)` da, por nivel, el nombre del color (según su tono), la clase, la intensidad (Muy bajo … Muy alto), el rango de tono y el significado de la clase (TWI = humedad, TVI = vegetación, IST = temperatura superficial alta).

## Paso 11: por qué hacen falta las máscaras (el «error del mar»)

![](capturas/12_error_fondo_negro.png)

Comparación con el mismo mapa: **sin máscaras** (brillo 0, saturación 0), el mar negro cuenta como el nivel más caliente. La T media sale **40.05 °C** con IST = 84.2 %. **Con máscaras** sale **36.85 °C** con IST = 66.2 %. Es el mismo fenómeno que registró el diario el 3 de diciembre con el mapa 2018 y CIELAB (41.2 °C → 27.9 °C).

## Paso 12: comparación multitemporal 2021-2025

![](capturas/13_segmentadas_2021_2025.png)
![](capturas/14_evolucion_por_clase.png)
![](capturas/15_temperatura_media.png)

Se segmenta cada año con los mismos parámetros. Para la temperatura, cada nivel vale **T_i = T_min + (i + 0.5)/N · (T_max − T_min)** y la media del año es **T̄ = Σ (%datos_i/100) · T_i**.

| Año | T media (°C) | IST (% con datos) | IST (ha) |
|---|---:|---:|---:|
| 2021 | 36.85 | 66.20 | 30 588 200 |
| 2022 | 36.74 | 65.27 | 31 360 700 |
| 2023 | 38.24 | 77.48 | 37 368 600 |
| 2024 | 38.05 | 76.21 | 36 824 200 |
| 2025 | 37.44 | 72.54 | 34 759 000 |

**ΔT = +0.60 °C** (+0.149 °C/año); la zona caliente crece **+6.34 pp**. Informe completo generado por `analisis_temperatura`: [`capturas/16_informe_temperatura.txt`](capturas/16_informe_temperatura.txt). Son valores **estimados** a partir de la escala de color: el error máximo por nivel es ≈ ±(45 − 15)/(2·7) ≈ ±2.1 °C.

---

## Capturas de la aplicación real (`capturas_interfaz/`)

| # | Captura | Qué muestra |
|---|---|---|
| 1 | [01_pestana_PDI.png](capturas_interfaz/01_pestana_PDI.png) | Editor PDI con el mapa 2021 (pestañas Luz, Color, Detalle, Geom., Morfo., Seg., Frec.) |
| 2 | [02_niveles_segmentada.png](capturas_interfaz/02_niveles_segmentada.png) | «Niveles de color» con los 5 mapas cargados, vista Segmentada y parámetros por defecto («5 imágenes analizadas en 72 ms») |
| 3 | [03_niveles_original.png](capturas_interfaz/03_niveles_original.png) | Vista Original |
| 4 | [04_niveles_resaltar.png](capturas_interfaz/04_niveles_resaltar.png) | Vista Resaltar nivel (nivel 6 · IST) |
| 5 | [05_comparacion_evolucion.png](capturas_interfaz/05_comparacion_evolucion.png) | Comparación → Evolución por clase (TWI, TVI, IST en % con datos) |
| 6 | [06_comparacion_escala.png](capturas_interfaz/06_comparacion_escala.png) | Comparación → Escala de colores (barra apilada por año y Δ por color) |
| 7 | [07_comparacion_temperatura.png](capturas_interfaz/07_comparacion_temperatura.png) | Comparación → Cambio de temperatura (escala por defecto de la interfaz 20–45 °C: 38.21 → 38.70 °C) |

> La interfaz usa por defecto **30 m/píxel** y **20–45 °C**, mientras que la presentación usa **1000 m** y **15–45 °C**. Por eso las hectáreas y temperaturas de las capturas de la interfaz son distintas de las de los pasos 10-12.
