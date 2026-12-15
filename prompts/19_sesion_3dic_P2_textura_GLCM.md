# Prompt 2 de la sesión del 3 dic: textura GLCM dentro de la máscara

| | |
|---|---|
| **Fuente** | Diario de trabajo, sesión del **3 de diciembre de 2026**, sección «Uso de IA y depuración» |
| **Fase** | Desarrollo y depuración del pipeline de características |

> **El texto de este prompt no se transcribió en el diario**, y el código y las salidas de esa sesión no están en este repositorio. Aquí solo se documenta lo que registró el diario. Resumen de la sesión: [17](17_sesion_3dic_depuracion_pipeline_caracteristicas.md).

## Objetivo del prompt

Calcular la matriz de co-ocurrencia de niveles de gris (GLCM) solo con los píxeles válidos (tierra), y de ella las características de textura.

Restricciones que el diario indica para los cuatro prompts: «solo usara OpenCV y NumPy (nada de deep learning ni scikit-image)» y «que justificara las fórmulas antes de escribir código».

## Pipeline

```
niveles (8 colores de la paleta) + máscara válida
  ─► contar pares (p, q) VÁLIDOS a distancia 1 en 0°, 45°, 90°, 135°
  ─► matriz simétrica  ─► NORMALIZAR (Σ = 1)  ─► promedio de las 4 direcciones
  ─► contraste, homogeneidad, energía, entropía
```

## Resultado y feedback recibido

Resultado (diario): **2014** tuvo la mayor entropía (**1.40**) y la menor energía (**0.52**).

| Problema (feedback) | Corrección |
|---|---|
| La fórmula de **entropía** no coincidía con la de las notas de clase: **faltaba normalizar la matriz** (Carolina) | Matriz simétrica y normalizada antes de calcular las características |
| Pares de píxeles con un vecino en el mar | Dylan: «entendí por qué solo hay que contar pares de píxeles válidos y promediar las cuatro direcciones» |
