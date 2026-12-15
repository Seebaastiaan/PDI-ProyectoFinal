# Prompt de construcción 3: Editor PDI: filtrado espacial y morfología

| | |
|---|---|
| **Fuente** | `FinalApp/PROMPTS.md`, sección «Prompt 3» (fecha no registrada en el diario) |
| **Fase** | Construcción de la aplicación |
| **Produce** | `visualizador_pdi.py` (etapas DETALLE y MORFOLOGÍA) |
| **Estructura** | rol → contexto → tarea → especificación matemática → restricciones → criterios de aceptación → formato de salida |

## Prompt (texto literal)

```text
# TAREA
Completa en visualizador_pdi.py las etapas de DETALLE y MORFOLOGÍA (después de color).

## Filtrado espacial
- Nitidez (máscara de enfoque / unsharp masking), k ∈ [0,5]:
      g = f + k · (f − f * h_suave)
- Suavizado gaussiano (σ = radio):
      G(x,y) = 1/(2πσ²) · exp(−(x² + y²) / (2σ²)),   g = f * G
- Filtro de mediana (k impar; si es par usar k+1): g(x,y) = mediana{ f(s,t) : (s,t) ∈ S_xy }.
  Elimina el ruido sal y pimienta conservando los bordes.
- Filtro bilateral (diámetro d, σ_r = σ_s = sc):
      BF[I]_p = (1/W_p) Σ_{q∈S} G_σs(‖p − q‖) · G_σr(|I_p − I_q|) · I_q
      W_p = Σ_{q∈S} G_σs(‖p − q‖) · G_σr(|I_p − I_q|)
  Suaviza las zonas homogéneas y preserva los bordes. Desactivado si d = 0 o sc = 0.

## Morfología matemática (sobre gris)
Elemento estructurante B: Rect | Elipse | Cruz, tamaño k ∈ [1,31], iteraciones ∈ [1,10]
(cv2.getStructuringElement + cv2.morphologyEx).
- Erosión:      A ⊖ B = { z | (B)_z ⊆ A }
- Dilatación:   A ⊕ B = { z | (B̂)_z ∩ A ≠ ∅ }
- Apertura:     A ∘ B = (A ⊖ B) ⊕ B          (elimina objetos pequeños claros)
- Cierre:       A • B = (A ⊕ B) ⊖ B          (rellena huecos pequeños oscuros)
- Gradiente:    (A ⊕ B) − (A ⊖ B)            (contornos)
- Top-Hat:      A − (A ∘ B)                  (detalles claros pequeños)
- Black-Hat:    (A • B) − A                  (detalles oscuros pequeños)

# CRITERIOS DE ACEPTACIÓN
- Usa solo implementaciones de OpenCV/PIL: ninguna convolución manual en Python.
- Cada operación se puede desactivar ("Ninguna") y no altera la imagen en ese estado.
```

## Pipeline

```
... color ─► DETALLE: unsharp g = f + k(f − f*h) → gaussiano → mediana (k impar) → bilateral (d, σ)
         ─► MORFOLOGÍA (gris): B ∈ {Rect, Elipse, Cruz}, k ∈ [1,31], iteraciones ∈ [1,10]
              erosión / dilatación / apertura / cierre / gradiente / top-hat / black-hat
         ─► (cada operación en «Ninguna» = identidad)
```

## Resultado / evidencia

Las operaciones están en las pestañas «Detalle» y «Morfo.» del editor PDI (ver la captura de la pestaña PDI). En la segmentación por niveles se usa la mediana del mismo tipo: con la ventana 3×3 cambia el color del **39.07 %** de los píxeles del mapa de 2021, sobre todo en los bordes y el ruido aislado (`evidencias/capturas/resultados.txt`).

![Mediana 3×3](../evidencias/capturas/02b_mediana_acercamiento.png)

## Feedback recibido y corrección

No se registró feedback específico de este prompt ni en el diario ni en el repositorio. La evidencia de que el resultado se aceptó es el código final y la verificación de abajo.

Feedback relacionado en el diario (3 de diciembre de 2026): más morfología no siempre es mejor. Las regiones fueron 181 sin morfología, 81 con un kernel de 5×5 y 34 con uno de 9×9.
