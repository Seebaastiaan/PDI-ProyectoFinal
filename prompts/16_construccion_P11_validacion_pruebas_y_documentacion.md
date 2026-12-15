# Prompt de construcción 11: Validación, pruebas y documentación

| | |
|---|---|
| **Fuente** | `FinalApp/PROMPTS.md`, sección «Prompt 11» (fecha no registrada en el diario) |
| **Fase** | Construcción de la aplicación |
| **Produce** | Pruebas pytest, prueba de humo de la interfaz, medición de tiempo y `LEEME.md` |
| **Estructura** | rol → contexto → tarea → especificación matemática → restricciones → criterios de aceptación → formato de salida |

## Prompt (texto literal)

```text
# TAREA
Actúa como revisor de QA del proyecto completo.

1. Escribe pruebas (pytest) para niveles_color.py:
   - Conservación del área: Σ A_i + fondo + sin_color = W·H.
   - Rampa JET con N = 4 → cada nivel 25 % ± 3 %.
   - Imagen negra → px_datos = 0 sin divisiones entre cero.
   - Hectáreas: R = 30 → 0.09 ha/px; modo área → Σ ha_i = A.
   - Temperatura: imagen 100 % del nivel 0 → T̄ = T_min + 0.5·(T_max − T_min)/N.
   - analisis_temperatura con un solo año → mensaje de error controlado.
2. Escribe un script de prueba de humo para la interfaz: crea Tk, carga 3 mapas sintéticos,
   recorre las 3 vistas y las 3 métricas con update() y destruye la ventana sin excepciones.
3. Mide el tiempo de analizar() en 2000×2000 y confirma que tarda < 300 ms.
4. Redacta LEEME.md: cómo ejecutar (pip install pillow numpy opencv-python matplotlib;
   python main.py), tabla de archivos, el método de segmentación paso a paso con sus
   ecuaciones, la conversión a hectáreas, la leyenda, las tres vistas de comparación,
   y las limitaciones:
   - el píxel es la unidad mínima (error en los bordes, sobre todo en JPEG);
   - la temperatura es una estimación por cuantización, no una medición radiométrica;
   - todos los años deben tener la misma escala, el mismo encuadre y la misma resolución.

# FORMATO
Primero la lista de defectos encontrados (archivo:línea, gravedad, corrección); después
el código de las pruebas y el LEEME.md completo.
```

## Pipeline

```
QA ─► pytest de niveles_color (área, rampa, imagen negra, hectáreas, temperatura, un año)
   ─► prueba de humo de la interfaz (Tk + 3 mapas + 3 vistas + 3 métricas)
   ─► tiempo de analizar() en 2000×2000
   ─► LEEME.md (ejecución, archivos, método, hectáreas, leyenda, vistas, limitaciones)
```

## Resultado / evidencia

- **`LEEME.md`** está en `FinalApp/LEEME.md`, con ejecución, tabla de archivos, método, hectáreas, leyenda y comparación.
- **Las pruebas pytest no están en el repositorio.** En su lugar, `prompts/evidencias/verificar_criterios.py` comprueba hoy los mismos casos:

| Caso del prompt 11 | Resultado |
|---|---|
| Conservación del área | **Cumple** |
| Rampa JET N = 4 → 25 % ± 3 % | **No cumple** (ver la explicación en el prompt 5) |
| Imagen negra → px_datos = 0 sin dividir entre cero | **Cumple** |
| R = 30 → 0.09 ha/px; modo área → Σ ha_i = A | **Cumple** |
| 100 % nivel 0 → T̄ = T_min + 0.5·(T_max − T_min)/N | **Cumple** (21.7857 °C con 20–45 °C y N = 7) |
| Un solo año → mensaje controlado | **Cumple** («Se necesitan al menos 2 imágenes…») |
| `analizar()` 2000×2000 < 300 ms | **Cumple** (~50 ms) |

- **Prueba de humo de la interfaz:** `evidencias/capturar_interfaz.py` abre la aplicación, carga 5 mapas, recorre las vistas y toma las capturas de `evidencias/capturas_interfaz/` sin excepciones.

## Feedback recibido y corrección

Feedback que dejó la propia verificación:

1. El caso «rampa JET → 25 %» del prompt está mal planteado (JET no es lineal en tono). Debería usar una rampa lineal en tono.
2. El caso sintético del prompt 10 no especifica cómo se desplaza la rampa, y sus números esperados no se reproducen.
3. El `LEEME.md` decía «Se abren dos ventanas conectadas», pero es una sola ventana con tres pestañas (ya corregido).
4. Las pruebas pytest que pedía el prompt no se guardaron en el repositorio.
