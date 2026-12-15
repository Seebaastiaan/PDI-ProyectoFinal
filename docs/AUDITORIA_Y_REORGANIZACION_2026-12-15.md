# Auditoría, reorganización y verificación — 15 de diciembre de 2026

Proyecto: **Detección de impactos del cambio climático mediante PDI** (carpeta `FinalApp/`).

Esta auditoría revisa el código, separa las versiones del proyecto por fecha, verifica con números lo que la aplicación promete y deja la documentación ordenada en `docs/`. **No se modificó el código de la aplicación**: los errores encontrados quedan en la sección 7 como pendientes.

## 1. Resumen

| Aspecto | Versión anterior (antes del 3 dic) | Versión final (4 dic) |
|---|---|---|
| Estructura | Visualizadores sueltos de la plantilla de clase, `bus.py` y ejemplos B y C | Una ventana con 3 pestañas: PDI, Niveles de color y Comparación; cálculo (`niveles_color.py`) separado de la interfaz |
| Análisis | Solo operaciones PDI sobre una imagen | Segmentación por niveles, hectáreas, leyenda, comparación entre años y estimación de temperatura |
| Tiempos | Reset y Abrir ≈ 15 s; componentes conexas ≈ 5 s (según el LEEME) | 5 mapas analizados en ≈ 0.13 s en la interfaz; componentes conexas 53 ms en un mapa |
| Pruebas | Ninguna | Ninguna dentro del proyecto; en esta auditoría se corrieron 11 verificaciones (sección 3) |
| Documentación | LEEME | LEEME, PROMPTS, presentación y ahora la carpeta `docs/` |

## 2. Separación de versiones (por fecha de los archivos)

- **Antes del 3 dic, v1:** visualizadores independientes basados en la plantilla de clase, con `bus.py` y los visualizadores de ejemplo B y C. No se conserva el código; se conoce por la sección «Cambios respecto a la versión anterior» del `LEEME.md`.
- **3 dic, v2** (`Final_v2.zip`, 19:22): `main.py`, `tema.py` y `visualizador_pdi.py` ya son idénticos a la versión final. `niveles_color.py` solo segmentaba y calculaba porcentajes, y `visualizador_comparacion.py` tenía una sola gráfica. Ese mismo día se exportaron los cinco mapas `Temperatura_Golfo_2021…2025.png` (18:12–18:50).
- **4 dic, versión final** (`Final.zip`, 11:18, idéntica byte a byte a `FinalApp/`): se agregan hectáreas, leyenda, análisis de temperatura y las tres vistas de comparación. Por la tarde se escribió `PROMPTS.md` (19:20) y por la noche la presentación con imágenes (23:04–23:18).

## 3. Cómo se verificó

1. **Flujo completo en la interfaz real.** Se abrió `main.py` con Tk 9 y se manejó por código, sin tocar el programa: se cargaron los 5 mapas en «Niveles de color», se cambió la resolución a 1000 m, se enviaron a «Comparación» y se recorrieron las 3 vistas. Terminó sin excepciones ni cuadros de error y la barra de estado reportó «5 imágenes analizadas en 130 ms».
2. **Mismos números en la interfaz y fuera de ella.** El informe que escribe la pestaña Comparación coincide con el cálculo directo de `niveles_color.py`: 36.85 → 37.44 °C, IST 66.20 → 72.54 %.
3. **Verificaciones numéricas de `niveles_color.py`** (las del Prompt 11 de `PROMPTS.md`):

| Verificación | Resultado |
|---|---|
| Σ píxeles por nivel + fondo + sin color = total | PASS |
| Imagen negra: 0 píxeles con datos, sin división entre cero | PASS |
| R = 30 m → 0.09 ha/píxel | PASS |
| Modo «área conocida»: la suma de hectáreas da el área indicada | PASS |
| Valor de hectáreas inválido o negativo → 0 sin excepción | PASS |
| Imagen 100 % azul → T = T mín + ΔT/(2N) | PASS |
| Un solo año → mensaje controlado | PASS |
| Rampas JET desplazadas (+0, +0.08, +0.15) → «AUMENTÓ» | PASS |
| Imagen de 2000 × 2000 con mediana 3×3 en < 300 ms | PASS (90 ms) |
| Rampa gris → JET con N = 4 da ≈ 25 % por nivel | **FAIL**: 37.7 / 12.5 / 12.5 / 37.3 % (ver sección 6) |

4. **Tiempos.** Componentes conexas con paleta indexada: 53 ms en un mapa de 900 × 1100 px y 114 ms en 12 MP, por debajo de los 0.07 s del LEEME en el tamaño real. Reset y Abrir no se volvieron a medir.

## 4. Resultados vigentes (5 mapas, parámetros por defecto, R = 1 km, escala 15–45 °C)

| Año | Área con datos (% imagen) | TWI | TVI | IST | T media estimada |
|---|---:|---:|---:|---:|---:|
| 2021 | 46.67 % | 2.25 % | 31.55 % | 66.20 % | 36.85 °C |
| 2022 | 48.53 % | 4.14 % | 30.59 % | 65.27 % | 36.74 °C |
| 2023 | 48.72 % | 3.06 % | 19.47 % | 77.48 % | 38.24 °C |
| 2024 | 48.81 % | 4.45 % | 19.34 % | 76.21 % | 38.05 °C |
| 2025 | 48.40 % | 4.92 % | 22.54 % | 72.54 % | 37.44 °C |

Los porcentajes de clase son sobre el área con datos. La clase «sin color» quedó en 0 píxeles en los cinco mapas. Entre 2021 y 2025: ΔT = +0.60 °C (+0.149 °C por año comparando solo los extremos; +0.249 °C por año con una recta ajustada a los cinco años) e IST +6.34 puntos porcentuales (+4.17 M ha).

## 5. Errores corregidos antes de la versión final (según el LEEME y el código)

| # | Error | Corrección |
|---|---|---|
| 1 | Las imágenes a color se abrían en gris | El filtro bilateral venía activado por defecto; ahora arranca en 0 |
| 2 | Rotar o escalar lanzaba `size mismatch` | El alfa se une después de recalcular el tamaño |
| 3 | Reset y Abrir tardaban ≈ 15 s con fotos grandes | La vista previa se reconstruye una sola vez; < 1 s |
| 4 | Componentes conexas ≈ 5 s | Paleta indexada con NumPy (`colores[etiquetas]`); 0.05–0.07 s |
| 5 | La DCT dejaba franjas negras en los bordes | Los bloques incompletos se copian del original |
| 6 | Se perdía la opacidad al guardar | PNG conserva el canal alfa |

## 6. Hallazgos de esta auditoría

| # | Gravedad | Hallazgo | Evidencia |
|---|---|---|---|
| 1 | Media | **El tono no avanza en línea recta con el valor del mapa.** Los niveles son iguales en tono, no en temperatura. En JET el primer y el último octavo de la escala tienen el mismo tono (azul y rojo), por eso la rampa da 37.7/12.5/12.5/37.3 % en vez de 25 %. La fórmula T_i supone que el tono es proporcional a la temperatura. | Verificación «rampa JET» de la sección 3 |
| 2 | Media | **La documentación no coincide con los datos.** La presentación habla del Golfo de México, del rectángulo [-98°, 18°]–[-80°, 31°] y de los años 2010–2026; los cinco PNG muestran la península de Baja California y el Golfo de California, de 2021 a 2025. | `Temperatura_Golfo_2025.png` y diapositiva 3 |
| 3 | Media | **La resolución por defecto es 30 m (Landsat)**, pero los mapas son MODIS de 1 km. Si no se cambia, las hectáreas salen 1 111 veces menores. | `visualizador_niveles.py:46` |
| 4 | Baja | **Columna del CSV mal nombrada:** el encabezado dice `significado` y guarda la intensidad («Muy bajo»…«Muy alto»). | `niveles_color.py`, `filas_csv()` |
| 5 | Baja | ~~**El LEEME dice «Se abren dos ventanas conectadas»**; la versión final es una sola ventana con tres pestañas.~~ **Resuelto** en la rama `docs/prompts-y-evidencias`. | `LEEME.md`, «Cómo ejecutar» |
| 6 | Baja | **El ritmo de cambio usa solo el primer y el último año.** 2023 fue el año más cálido (38.24 °C); una recta ajustada da +0.249 °C/año contra +0.149 °C/año. | Sección 4 |
| 7 | Baja | **No hay pruebas automáticas dentro del proyecto.** Las de esta auditoría viven fuera del repositorio. | — |

## 7. Reorganización

- Se creó `docs/` con todos los entregables del equipo:
  - `AUDITORIA_Y_REORGANIZACION_2026-12-15.md` (este archivo).
  - `Bitacora de trabajo.docx` y `.pdf`: exportadas de Google Docs con los días 3 (24 nov), 4 (27 nov) y 5 (3 dic) agregados; los días 3 y 5 siguen lo que registra `Diario de trabajo`.
  - `Comic.png` y `Comic.pdf`.
  - `diagrama_flujo_pipeline.png` y `.pdf`.
  - `Informe de trabajo PDI.docx` y `.pdf`.
- `FinalApp/` no se movió ni se modificó desde esta auditoría (la rama `docs/prompts-y-evidencias` solo corrigió una línea del LEEME).
- La rama `docs/prompts-y-evidencias` agregó `README.md`, `prompts/`, `evidencias/` y un `.gitignore` que excluye `__pycache__/`, `*.pyc` y `.DS_Store`. Ambas ramas se unieron en `main`.

## 8. Pendiente

1. **Calibrar la escala de color.** Leer la paleta exacta usada en Google Earth Engine y convertir cada color a temperatura con esa paleta (tabla de búsqueda), en lugar de suponer que el tono es lineal. Corrige el hallazgo 1.
2. **Corregir la descripción de la zona y los años** en la presentación, o exportar los mapas del Golfo de México que esa presentación describe (hallazgo 2).
3. Poner 1000 m como resolución por defecto, renombrar la columna del CSV a `intensidad` (hallazgos 3 y 4; el 5 ya está resuelto).
4. Agregar `tests/` con las verificaciones de la sección 3 y calcular la tendencia con regresión sobre todos los años (hallazgos 6 y 7).
