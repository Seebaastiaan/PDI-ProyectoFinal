# Visualizador PDI + Niveles de color

## Cómo ejecutar

```
pip install pillow numpy opencv-python matplotlib
python main.py
```

Se abre una ventana con tres pestañas conectadas (PDI, Niveles de color y Comparación). Desde cualquiera se puede mandar el resultado a otra con **Enviar**.

## Archivos

| Archivo | Qué contiene |
|---|---|
| `main.py` | Arranca las ventanas y las conecta |
| `tema.py` | Paleta de colores, estilos y piezas de interfaz compartidas |
| `visualizador_pdi.py` | Luz, color, filtros, geometría, morfología, segmentación y frecuencia |
| `visualizador_niveles.py` | Interfaz de la segmentación por niveles de color |
| `niveles_color.py` | Cálculo de niveles, área, hectáreas, leyenda y análisis de temperatura (sin interfaz) |
| `visualizador_comparacion.py` | Comparación entre años: evolución, escala de colores y cambio de temperatura |

## Segmentación por niveles de color

Está pensada para mapas en pseudocolor tipo arcoíris/JET, donde el color representa un valor:
azul = bajo, luego cian, verde y amarillo, hasta naranja/rojo = alto. El negro se toma como fondo o sin dato.

1. Cada píxel se pasa a HSV. Su **tono** (0°–360°) indica en qué parte de la escala está: 240° = azul, 0° = rojo.
2. La escala azul→rojo se divide en **N niveles iguales** (ajustable de 2 a 12) y cada píxel se asigna a uno.
3. Se separan los píxeles muy oscuros (**fondo**) y los grises o blancos (**sin color**).
4. **Área aproximada** = número de píxeles de cada nivel.
5. **% de la imagen** = píxeles del nivel ÷ píxeles totales.
   **% del área con datos** = píxeles del nivel ÷ píxeles con color, sin contar el fondo ni los grises.

El área es aproximada porque el píxel es la unidad mínima: en los bordes entre regiones los colores se mezclan, sobre todo en imágenes JPEG.

Vistas disponibles: **Original**, **Segmentada** (cada nivel en un color plano) y **Resaltar nivel** (clic en la tabla o en la gráfica).
Los resultados se pueden exportar a **CSV**, que se abre en Excel.

Tip: una imagen en escala de grises se puede pasar a pseudocolor en PDI (Color → Mapa de color → JET) y enviarse a «Niveles de color» para medirla.

## Conversión de píxeles a hectáreas

1 ha = 10 000 m². Hay dos formas de calcular cuántas hectáreas vale un píxel:

- **Por resolución**: si cada píxel mide R × R metros en el terreno, `ha/píxel = R² / 10 000`.
  Ejemplo Landsat (30 m): 30 × 30 = 900 m² = **0.09 ha por píxel**.
- **Por área conocida**: si se sabe que la zona con datos mide A hectáreas, `ha/píxel = A / píxeles con datos`.

Después, `hectáreas del nivel = píxeles del nivel × ha/píxel`. Aparece en la tabla, el resumen, el CSV y en Comparación (métrica «Hectáreas»).

## Leyenda

Cada nivel muestra su color, nombre del color, rango de tono, intensidad (Muy bajo … Muy alto), clase (TWI, TVI, IST) y su significado.
Los significados están en `SIGNIFICADO_CLASES` dentro de `niveles_color.py`.

## Comparación entre años

- **Evolución por clase**: línea por clase en % o hectáreas, con columna Δ (último − primero).
- **Escala de colores**: escala de referencia, barra apilada por año con lo que ocupa cada color y el cambio de cada color en puntos porcentuales.
- **Cambio de temperatura**: con la T mín (azul) y T máx (rojo) de la barra del mapa, cada nivel i de n vale
  `T_i = T_min + (i + 0.5)/n · (T_max − T_min)` y la temperatura media del año es `Σ (%datos_i / 100) · T_i`.
  Se compara el primer y el último año (Δ °C, °C por año, % y ha de la clase caliente) y se redacta una conclusión.

## Cambios respecto a la versión anterior

- Interfaz nueva y unificada: navegación lateral por categorías, comparación Resultado/Original y barra de estado.
- Nuevo visualizador **Niveles de color**, con área y porcentaje por nivel.
- Se quitaron `bus.py` (no se usaba) y los visualizadores de ejemplo B y C (eran plantillas; el detector Canny de C ya existía en PDI).
- Corregido: las imágenes a color salían en gris al abrirlas, porque el filtro bilateral venía activado por defecto.
- Corregido: rotar o escalar provocaba un error (`size mismatch`).
- Corregido: Reset y Abrir tardaban unos 15 s con fotos grandes; ahora tardan menos de 1 s.
- Corregido: Componentes conexas pasó de unos 5 s a 0.07 s.
- Corregido: la DCT dejaba franjas negras en los bordes.
- La opacidad se conserva al guardar en PNG.
