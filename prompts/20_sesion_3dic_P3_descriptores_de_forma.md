# Prompt 3 de la sesión del 3 dic: descriptores geométricos de componentes conexas

| | |
|---|---|
| **Fuente** | Diario de trabajo, sesión del **3 de diciembre de 2026**, sección «Uso de IA y depuración» |
| **Fase** | Desarrollo y depuración del pipeline de características |

> **El texto de este prompt no se transcribió en el diario**, y el código y las salidas de esa sesión no están en este repositorio. Aquí solo se documenta lo que registró el diario. Resumen de la sesión: [17](17_sesion_3dic_depuracion_pipeline_caracteristicas.md).

## Objetivo del prompt

Medir la forma de cada región segmentada (componentes conexas) para distinguir regiones compactas de franjas alargadas.

Restricciones que el diario indica para los cuatro prompts: «solo usara OpenCV y NumPy (nada de deep learning ni scikit-image)» y «que justificara las fórmulas antes de escribir código».

## Pipeline

```
máscara de la clase ─► (morfología) ─► componentes conexas
  ─► por región: área A, perímetro P, envolvente convexa
  ─► circularidad 4πA/P² · relación de aspecto · solidez A / A_convexa
  ─► caracteristicas_equipo4.csv (23 características por imagen, junto con la GLCM)
```

## Resultado y feedback recibido

Resultado (diario): «junto con la textura, dan información que el área y el perímetro solos no dan. Eso sí, por sí mismos no confirman que una región sea un verdadero positivo».

| Problema (feedback) | Corrección |
|---|---|
| El kernel cambia mucho el número de regiones: **181 sin morfología, 81 con 5×5, 34 con 9×9** (Sebastián) | «Un kernel grande puede borrar regiones pequeñas que sí son reales». Guardar las comparativas para justificar los parámetros |
| El **cierre morfológico se extendía al mar** y generaba **NaN** | Intersectar el resultado con la máscara válida |
| Casi 20 min atorados con el mar (Sebastián) | Se dejó para el final y se avanzó con los descriptores de forma |
