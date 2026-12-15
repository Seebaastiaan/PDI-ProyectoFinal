# Prompt de construcción 8: Interfaz de niveles de color (multitemporal)

| | |
|---|---|
| **Fuente** | `FinalApp/PROMPTS.md`, sección «Prompt 8» (fecha no registrada en el diario) |
| **Fase** | Construcción de la aplicación |
| **Produce** | `visualizador_niveles.py` |
| **Estructura** | rol → contexto → tarea → especificación matemática → restricciones → criterios de aceptación → formato de salida |

## Prompt (texto literal)

```text
# TAREA
Implementa visualizador_niveles.py usando SOLO las funciones de niveles_color.py y tema.py.

# ESTADO
estado["imagenes"] = [{"nombre", "original"(PIL RGBA), "rgb"(np uint8), "res", "seg"}]
estado["actual"], estado["sel"] (nivel resaltado), caché de resaltados
(clave "imagen_nivel"), id del after para el debounce.

# INTERFAZ
Izquierda: selector [Original | Segmentada | Resaltar nivel] + lienzo.
Panel derecho con scroll, en este orden:
1. IMÁGENES CARGADAS: Listbox + Entry "Nombre para comparación (ej. 2019)" que renombra
   en vivo.
2. PARÁMETROS: niveles 2–12 (7), brillo mínimo 0–120 (40), saturación mínima 0–150 (60),
   suavizado (3×3), nombres de niveles separados por coma
   (por defecto "TWI, TWI, TVI, TVI, TVI, IST, IST").
3. CONVERSIÓN PÍXELES → HECTÁREAS: selector [Por resolución (m/px) | Por área conocida (ha)],
   Entry del valor (30 por defecto) y un texto que muestre el cálculo:
   "1 píxel = X m² = Y ha · 1 ha = Z píxeles" y "Área con datos: P px × Y = H ha".
4. RESUMEN: tres tarjetas: área con datos (px, ha, %), fondo, nivel dominante
   (argmax A_i, escrito en su color).
5. RESULTADOS POR NIVEL: Treeview con una muestra de color (PhotoImage 14×14) y las columnas
   ÁREA (px) | HECTÁREAS | % IMAGEN | % CON DATOS, más filas de sin color, fondo y TOTAL.
6. LEYENDA: barra de escala azul→rojo numerada (Canvas redimensionable) con
   "◀ BAJO (frío / húmedo)" y "ALTO (caliente) ▶", una fila por nivel (muestra de color,
   "n. Color · Clase · Intensidad (rango)" y significado), y filas para gris y negro.
7. DISTRIBUCIÓN: barras horizontales en Canvas (% con datos); clic en una barra →
   resaltar ese nivel.

# COMPORTAMIENTO
- Cualquier cambio de parámetro recalcula TODAS las imágenes (debounce 150 ms) y muestra
  "N imágenes analizadas en X ms" en la barra de estado.
- Clic en una fila de la tabla o en una barra → vista "Resaltar nivel".
- Exportar CSV de todas las imágenes (utf-8-sig para que Excel muestre bien los acentos).
- Enviar → Comparación: manda [{"nombre", "res"}] con set_resultados. Comprueba que la API
  tenga esa clave con `"set_resultados" in api` (es un dict: no uses hasattr).
- Enviar a otro módulo: manda la imagen segmentada con set_image.
```

## Pipeline

```
Añadir imagen (RGBA → compuesta sobre negro) ─► estado["imagenes"]
cambio de parámetro ─► debounce 150 ms ─► recalcular TODAS: analizar + agregar_hectareas + imagen_segmentada
   ─► vistas Original | Segmentada | Resaltar nivel
   ─► tarjetas resumen, tabla por nivel, leyenda, distribución
   ─► Exportar CSV (utf-8-sig) · Enviar → Comparación (set_resultados) · Enviar → PDI (set_image)
```

## Resultado / evidencia

Capturas de la aplicación real con los 5 mapas cargados (barra de estado: «5 imágenes analizadas en 72 ms»):

| Vista | Captura |
|---|---|
| Segmentada | ![](../evidencias/capturas_interfaz/02_niveles_segmentada.png) |
| Original | ![](../evidencias/capturas_interfaz/03_niveles_original.png) |
| Resaltar nivel (nivel 6 · IST) | ![](../evidencias/capturas_interfaz/04_niveles_resaltar.png) |

## Feedback recibido y corrección

Error corregido, documentado en el propio código (`FinalApp/visualizador_niveles.py`, función `enviar`):

```python
# AQUI ESTABA EL ERROR: hasattr busca atributos de objeto, no llaves de diccionario
if "set_resultados" in destino["api"]:
```

La IA había usado `hasattr(api, "set_resultados")` sobre un `dict`. Siempre daba `False`, así que «Enviar → Comparación» no funcionaba. La restricción del prompt lo dice ahora de forma explícita: «Comprueba que la API tenga esa clave con `"set_resultados" in api` (es un dict: no uses hasattr)».
