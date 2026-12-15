# Prompt de construcción 7: Leyenda semántica de colores

| | |
|---|---|
| **Fuente** | `FinalApp/PROMPTS.md`, sección «Prompt 7» (fecha no registrada en el diario) |
| **Fase** | Construcción de la aplicación |
| **Produce** | `niveles_color.py`: `SIGNIFICADO_CLASES`, `CLASE_CALIENTE`, `intensidad`, `nombre_color`, `leyenda` |
| **Estructura** | rol → contexto → tarea → especificación matemática → restricciones → criterios de aceptación → formato de salida |

## Prompt (texto literal)

```text
# TAREA
Agrega a niveles_color.py la LEYENDA que explica qué significa cada color.

# ESPECIFICACIÓN
- SIGNIFICADO_CLASES = {
    "TWI": "Índice de humedad: agua y zonas húmedas (valores bajos, frío)",
    "TVI": "Índice de vegetación: cobertura vegetal (valores intermedios)",
    "IST": "Temperatura superficial: zonas calientes / suelo expuesto (valores altos)" }
  CLASE_CALIENTE = "IST"
- intensidad(i, n): etiqueta ordinal según pos = i/(n−1) proyectada sobre
  ["Muy bajo","Bajo","Medio-bajo","Medio","Medio-alto","Alto","Muy alto"]
  usando round(pos · 6).
- nombre_color(H): nombre del color por intervalos de tono
  (<15 Rojo, <45 Naranja, <70 Amarillo, <100 Verde-amarillo, <150 Verde, <190 Cian,
   <215 Azul claro, <260 Azul, <300 Violeta, <345 Magenta, resto Rojo).
- leyenda(res) → por nivel: número, clase, color RGB, nombre del color,
  rango "240°–206°", intensidad y significado (si la clase no está en el diccionario:
  "Clase definida por el usuario").

# EJEMPLO DE SALIDA ESPERADA (few-shot)
{'numero': 1, 'nombre': 'TWI', 'color': (0, 72, 255), 'color_nombre': 'Azul',
 'rango': '240°–206°', 'intensidad': 'Muy bajo',
 'significado': 'Índice de humedad: agua y zonas húmedas (valores bajos, frío)'}
```

## Pipeline

```
nivel i ─► centro de tono ─► nombre_color(H) (Rojo … Azul)
        ─► intensidad(i, n) = INTENSIDADES[round(i/(n−1)·6)]
        ─► SIGNIFICADO_CLASES[nombre] (TWI / TVI / IST, si no: «Clase definida por el usuario»)
```

## Resultado / evidencia

| Criterio | Resultado |
|---|---|
| La primera fila de `leyenda()` es igual al ejemplo few-shot | **Cumple**: `{'numero': 1, 'nombre': 'TWI', 'color': (0, 72, 255), 'color_nombre': 'Azul', 'rango': '240°–206°', 'intensidad': 'Muy bajo', ...}` |

![Leyenda generada por niveles_color.leyenda](../evidencias/capturas/11_leyenda.png)

## Feedback recibido y corrección

No se registró feedback específico de este prompt ni en el diario ni en el repositorio. La evidencia de que el resultado se aceptó es el código final y la verificación de abajo.
