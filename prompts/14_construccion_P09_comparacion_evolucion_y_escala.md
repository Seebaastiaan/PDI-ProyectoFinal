# Prompt de construcción 9: Comparación: evolución y escala de colores

| | |
|---|---|
| **Fuente** | `FinalApp/PROMPTS.md`, sección «Prompt 9» (fecha no registrada en el diario) |
| **Fase** | Construcción de la aplicación |
| **Produce** | `visualizador_comparacion.py` (vistas 1 y 2) |
| **Estructura** | rol → contexto → tarea → especificación matemática → restricciones → criterios de aceptación → formato de salida |

## Prompt (texto literal)

```text
# TAREA
Implementa visualizador_comparacion.py (vistas 1 y 2; la 3 va en el siguiente prompt).

Entrada: lista cronológica L = [{"nombre": "2015", "res": ...}, ...] con |L| ≥ 2.
Métrica seleccionable m ∈ {pct_datos, pct_imagen, ha}.
Agrupación por clase c (suma de los niveles con el mismo nombre):
    V_c(t) = Σ_{i : nombre_i = c} m_i(t)

## Vista 1 — Evolución por clase (Canvas)
- Una polilínea por clase con el color de su primer nivel, puntos y etiqueta de valor.
- Eje Y: para % → y_max = min(100, max(20, ⌈max/10⌉·10)); para ha → "techo bonito":
  redondear max·1.1 hacia arriba a {1, 2, 2.5, 5, 10}·10^⌊log10 v⌋.
- Tabla: filas = clases, columnas = años + "Δ cambio" = V_c(t_final) − V_c(t_0)
  (en puntos porcentuales "pp" o en ha). En modo ha, añadir una fila con el área con datos.

## Vista 2 — Comparación de escala de colores (Canvas)
a) Escala de referencia: N rectángulos con el color de cada nivel, número, clase e intensidad.
b) Barra apilada por año: anchura del segmento i = W · %datos_i / 100 (suma = 100 %);
   escribir el % si el segmento mide > 34 px.
c) Cambio por color entre el primer y el último año:
       Δ_i = %datos_i(t_final) − %datos_i(t_0)     [puntos porcentuales]
   Barras divergentes desde una línea cero, escaladas por max|Δ_i|, con su color y
   etiqueta "+x.x".
Validación: si los años tienen distinto N, mostrar un mensaje en vez de dibujar.

# CRITERIOS DE ACEPTACIÓN
- Todo se redibuja en <Configure> (al redimensionar).
- Con menos de 2 años: mensaje "Abre al menos 2 imágenes en «Niveles de color» y envíalas aquí."
```

## Pipeline

```
L = [{"nombre", "res"}, ...] (≥ 2 años)
  ─► V_c(t) = Σ_{i: nombre_i = c} m_i(t)   (m ∈ {pct_datos, pct_imagen, ha})
  ─► Vista 1: una polilínea por clase + tabla con Δ = V_c(t_final) − V_c(t_0)
  ─► Vista 2: escala de referencia + barra apilada por año + Δ_i por color (barras divergentes)
```

## Resultado / evidencia

Capturas de la pestaña Comparación con 2021-2025:

![Evolución por clase](../evidencias/capturas_interfaz/05_comparacion_evolucion.png)

![Escala de colores](../evidencias/capturas_interfaz/06_comparacion_escala.png)

Valores (% del área con datos): IST pasa de **66.20 %** (2021) a **72.54 %** (2025), Δ = **+6.34 pp**. TVI pasa de 31.55 % a 22.54 % (Δ = −9.01 pp).

## Feedback recibido y corrección

No se registró feedback específico de este prompt ni en el diario ni en el repositorio. La evidencia de que el resultado se aceptó es el código final y la verificación de abajo.

*Observación:* en la interfaz los años aparecen como «Temperatura_Golfo_2021.png». El campo «Nombre para comparación (ej. 2019)» permite cambiarlos por el año.
