# Prompt de construcción 10: Análisis final de cambio de temperatura

| | |
|---|---|
| **Fuente** | `FinalApp/PROMPTS.md`, sección «Prompt 10» (fecha no registrada en el diario) |
| **Fase** | Construcción de la aplicación |
| **Produce** | `niveles_color.py`: `analisis_temperatura`; `visualizador_comparacion.py`: vista 3 |
| **Estructura** | rol → contexto → tarea → especificación matemática → restricciones → criterios de aceptación → formato de salida |

## Prompt (texto literal)

```text
# TAREA
Agrega analisis_temperatura a niveles_color.py y la Vista 3 "Cambio de temperatura" a
visualizador_comparacion.py.

# MODELO (cuantización inversa de la escala de color)
El usuario indica la temperatura de los extremos de la barra de color del mapa:
T_min (azul) y T_max (rojo), con T_max > T_min. Cada nivel i ∈ {0..N−1} se representa por
su punto medio:
    T_i = T_min + (i + 0.5)/N · (T_max − T_min)
Temperatura media estimada del año t (promedio ponderado por área):
    T̄(t) = Σ_i (%datos_i(t) / 100) · T_i
Indicadores entre el primer (a) y el último (b) año:
    ΔT = T̄(b) − T̄(a)
    año = regex (19|20)\d{2} sobre el nombre;  ritmo = ΔT / (año_b − año_a)  [°C/año] y ×10 [°C/década]
    Zona caliente = niveles cuyo nombre coincide con la clase caliente (IST); si no existe,
    se usa el tercio superior de la escala (i ≥ N − max(1, ⌊N/3⌋))
    Δ%cal = %cal(b) − %cal(a)   [pp] ;   Δha_cal = ha_cal(b) − ha_cal(a)

Reglas de conclusión:
    |ΔT| < 0.25 °C → "se mantuvo prácticamente ESTABLE"; ΔT > 0 → "AUMENTÓ"; ΔT < 0 → "DISMINUYÓ"
    Δ%cal > 1 pp  → expansión de zonas calientes (posible pérdida de vegetación o urbanización)
    Δ%cal < −1 pp → enfriamiento relativo o recuperación de cobertura vegetal/húmeda
    en otro caso  → la proporción casi no cambió
Incluir siempre una nota de incertidumbre: es una estimación cuyo error depende de N
(error máximo por nivel ≈ ±(T_max − T_min)/(2N)) y de que T_min/T_max sean correctos.

Devuelve {"filas": [...por año...], "texto": informe, "dt", "dpct", "dha"}.

# VISTA 3 (interfaz)
- Barra con Entry: T mín (20), T máx (45), clase caliente (IST); se redibuja al escribir.
- Canvas: barra de T̄ por año, coloreada según su posición en la escala
  (tono = 240 − pos·240), etiqueta "xx.xx °C" y "IST: x.x%" debajo,
  y "Δ total = ±x.xx °C" arriba a la derecha (rojo si sube, azul si baja).
- Text de solo lectura con el informe. Visible solo en esta vista
  (pack/pack_forget al cambiar de vista).

# CASO DE PRUEBA (few-shot)
Tres mapas JET sintéticos (rampa horizontal desplazada +0, +0.08, +0.15) llamados
2015, 2020 y 2024, con N = 7, R = 30 m, T = 20–45 °C. Resultado esperado aproximado:
T̄: 30.0 → 34.0 °C (ΔT ≈ +4 °C, ≈ +0.44 °C/año); IST: 26.5 % → 45.3 %; conclusión "AUMENTÓ".
```

## Pipeline

```
T_i = T_min + (i + 0.5)/N · (T_max − T_min)
T̄(t) = Σ_i (%datos_i / 100) · T_i
ΔT = T̄(b) − T̄(a) ; ritmo = ΔT / (año_b − año_a) ; Δ%cal y Δha_cal de la clase IST
reglas: |ΔT| < 0.25 → ESTABLE ; > 0 → AUMENTÓ ; < 0 → DISMINUYÓ ; ±1 pp para la zona caliente
```

## Resultado / evidencia

**Caso de prueba sintético del prompt** (salida de `verificar_criterios.py`):

| Esperado en el prompt | Obtenido con el código final |
|---|---|
| T̄ 30.0 → 34.0 °C | T̄ = 32.45 → 34.17 → **35.67 °C** |
| ΔT ≈ +4 °C, ≈ +0.44 °C/año | ΔT = **+3.21 °C**, **+0.357 °C/año** |
| IST 26.5 % → 45.3 % | IST = **40.4 % → 55.4 %** |
| Conclusión «AUMENTÓ» | **«AUMENTÓ»** (cumple) |

Los números esperados **no se reproducen**. El prompt no dice cómo se construye la «rampa desplazada». Con una rampa JET recortada, una JET circular o una rampa lineal en tono tampoco salen 30 → 34 °C. Además, la no linealidad de JET (ver el prompt 5) sube los niveles extremos. La tendencia y la conclusión sí coinciden.

**Datos reales 2021-2025** (escala 15–45 °C de la presentación; [`../evidencias/capturas/16_informe_temperatura.txt`](../evidencias/capturas/16_informe_temperatura.txt)): T̄ 36.85 → 37.44 °C (Δ = **+0.60 °C**, +0.149 °C/año); IST 66.20 % → 72.54 %. Coincide con la gráfica «T media estimada» de `FinalApp/imagenes_presentacion/diapositiva_3.png`.

![T media estimada](../evidencias/capturas/15_temperatura_media.png)

En la interfaz, con su escala por defecto de **20–45 °C**, sale 38.21 → 38.70 °C (Δ = +0.50 °C):

![Vista Cambio de temperatura](../evidencias/capturas_interfaz/07_comparacion_temperatura.png)

## Feedback recibido y corrección

No se registró feedback específico de este prompt ni en el diario ni en el repositorio. La evidencia de que el resultado se aceptó es el código final y la verificación de abajo.

*Observación:* el rango 20–45 °C de la interfaz no coincide con el de 15–45 °C que usa la presentación (diapositiva 4, «rango calibrado de 15 a 45 °C»). Hay que escribir 15 en «T mín» para reproducir los números de la presentación.
