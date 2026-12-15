# Prompt 1 de la sesión del 3 dic: convertir color a temperatura con CIELAB

| | |
|---|---|
| **Fuente** | Diario de trabajo, sesión del **3 de diciembre de 2026**, sección «Uso de IA y depuración» |
| **Fase** | Desarrollo y depuración del pipeline de características |

> **El texto de este prompt no se transcribió en el diario**, y el código y las salidas de esa sesión no están en este repositorio. Aquí solo se documenta lo que registró el diario. Resumen de la sesión: [17](17_sesion_3dic_depuracion_pipeline_caracteristicas.md).

## Objetivo del prompt

Convertir cada píxel del mapa LST en pseudocolor a temperatura, asignándolo al color de la paleta más cercano por distancia en CIELAB. Se reutilizó la segmentación de `segmentacion_lab.py`.

Restricciones que el diario indica para los cuatro prompts: «solo usara OpenCV y NumPy (nada de deep learning ni scikit-image)» y «que justificara las fórmulas antes de escribir código».

## Pipeline

```
mapa LST (RGB) ─► máscara válida max(R,G,B) ≥ 30 ─► apertura 3×3
               ─► RGB → CIELAB ─► distancia a los 8 colores de la paleta ─► nivel → °C
               ─► umbral fijo 33 °C  /  Otsu (NumPy, solo tierra) = 27.8 °C
```

## Resultado y feedback recibido

| Problema (feedback) | Corrección |
|---|---|
| En CIELAB, el **negro del mar quedaba más cerca del rojo oscuro de 45 °C** y se contaba como muy caliente. En 2018: **41.2 °C con mar → 27.9 °C solo tierra** | Máscara de datos válidos **max(R,G,B) ≥ 30** + **apertura 3×3** |
| La IA **clasificó mal el mar en su explicación** (reflexión de Dylan) | Comparar los valores con la imagen y el histograma (reflexión de Carolina) |
| Un **`import` de scikit-image** en la función de Otsu (Carolina) | Otsu implementado con NumPy sobre los píxeles de tierra |
| Umbral de 33 °C vs Otsu de 27.8 °C | Emiliano: el de 33 °C «tiene un significado térmico» y el de Otsu «solo separa el histograma» |

Reproducción del mismo fenómeno con la aplicación final (HSV) y el mapa 2021 del repo: [`../evidencias/capturas/12_error_fondo_negro.png`](../evidencias/capturas/12_error_fondo_negro.png) (40.05 °C sin máscaras → 36.85 °C con máscaras).
