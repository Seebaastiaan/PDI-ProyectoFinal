# Prompts del proyecto

Proyecto final de **Procesamiento Digital de Imágenes** (IPN · ESCOM · grupo 4BM2): análisis multitemporal del cambio climático mediante la segmentación de mapas térmicos en pseudocolor.

Hay **un archivo por prompt**. Cada uno tiene:

1. **Fuente**: de dónde sale el prompt (diario de trabajo o `FinalApp/PROMPTS.md`).
2. **Prompt**: el texto literal.
3. **Pipeline**: qué entra, qué hace y qué produce.
4. **Resultado / evidencia**: lo que quedó en el código, capturas y verificaciones ejecutadas.
5. **Feedback recibido y corrección**: los problemas detectados en el resultado de la IA y cómo se corrigieron. Solo se incluye feedback registrado en el diario, en `LEEME.md`/`PROMPTS.md` o en el código. Si no hay nada registrado, el archivo lo dice.

## Flujo general

```
PLANEACIÓN (diario, 24 nov)          CONSTRUCCIÓN (FinalApp/PROMPTS.md)               DEPURACIÓN (diario, 3 dic)
01 Fuentes e imágenes  ─┐            05 P0  contexto del sistema                      17 resumen · 18 CIELAB · 19 GLCM
02 Problema y alcance   ├─► diseño ─► 06 P1  tema.py + main.py                    ◄──  «error del mar»
03 Técnicas y flujo     │            07-09 P2-P4 visualizador_pdi.py                       20 forma · 21 depuración
04 Herramientas y plan ─┘            10-12 P5-P7 niveles_color.py
                                     13    P8  visualizador_niveles.py
                                     14-15 P9-P10 visualizador_comparacion.py
                                     16    P11 validación y LEEME.md
```

## Índice

| # | Archivo | Fuente | Qué pide |
|---|---|---|---|
| 01 | [01_planeacion_fuentes_y_preparacion_de_imagenes.md](01_planeacion_fuentes_y_preparacion_de_imagenes.md) | Diario 24 nov | Dónde obtener, en qué formato guardar y en qué espacio de color trabajar las imágenes |
| 02 | [02_planeacion_problema_alcance_y_viabilidad.md](02_planeacion_problema_alcance_y_viabilidad.md) | Diario 24 nov | Planteamiento, alcance, riesgos, objetivos y métricas |
| 03 | [03_planeacion_tecnicas_y_flujo_conceptual.md](03_planeacion_tecnicas_y_flujo_conceptual.md) | Diario 24 nov | Filtros, segmentación, morfología y comparación t₁/t₂ |
| 04 | [04_planeacion_herramientas_cronograma_e_informe.md](04_planeacion_herramientas_cronograma_e_informe.md) | Diario 24 nov | Stack, sprints y esquema del informe |
| 05 | [05_construccion_P00_contexto_del_sistema.md](05_construccion_P00_contexto_del_sistema.md) | PROMPTS.md | Rol, reglas y arquitectura |
| 06 | [06_construccion_P01_tema_visual_y_ventana_principal.md](06_construccion_P01_tema_visual_y_ventana_principal.md) | PROMPTS.md | `tema.py`, `main.py` |
| 07 | [07_construccion_P02_editor_PDI_luz_color_pseudocolor.md](07_construccion_P02_editor_PDI_luz_color_pseudocolor.md) | PROMPTS.md | Luz, color y pseudocolor |
| 08 | [08_construccion_P03_editor_PDI_filtrado_y_morfologia.md](08_construccion_P03_editor_PDI_filtrado_y_morfologia.md) | PROMPTS.md | Filtros espaciales y morfología |
| 09 | [09_construccion_P04_editor_PDI_segmentacion_frecuencia_geometria.md](09_construccion_P04_editor_PDI_segmentacion_frecuencia_geometria.md) | PROMPTS.md | Umbrales, Otsu, componentes, Sobel, Canny, DFT, DCT y geometría |
| 10 | [10_construccion_P05_segmentacion_por_niveles_de_color.md](10_construccion_P05_segmentacion_por_niveles_de_color.md) | PROMPTS.md | Núcleo de la segmentación por niveles (HSV) |
| 11 | [11_construccion_P06_conversion_pixeles_a_hectareas.md](11_construccion_P06_conversion_pixeles_a_hectareas.md) | PROMPTS.md | Píxeles → hectáreas |
| 12 | [12_construccion_P07_leyenda_semantica.md](12_construccion_P07_leyenda_semantica.md) | PROMPTS.md | Leyenda TWI / TVI / IST |
| 13 | [13_construccion_P08_interfaz_niveles_multitemporal.md](13_construccion_P08_interfaz_niveles_multitemporal.md) | PROMPTS.md | Interfaz «Niveles de color» |
| 14 | [14_construccion_P09_comparacion_evolucion_y_escala.md](14_construccion_P09_comparacion_evolucion_y_escala.md) | PROMPTS.md | Comparación: evolución y escala |
| 15 | [15_construccion_P10_analisis_cambio_de_temperatura.md](15_construccion_P10_analisis_cambio_de_temperatura.md) | PROMPTS.md | Cambio de temperatura |
| 16 | [16_construccion_P11_validacion_pruebas_y_documentacion.md](16_construccion_P11_validacion_pruebas_y_documentacion.md) | PROMPTS.md | QA, pruebas y LEEME |
| 17 | [17_sesion_3dic_depuracion_pipeline_caracteristicas.md](17_sesion_3dic_depuracion_pipeline_caracteristicas.md) | Diario 3 dic | Resumen de la sesión: pipeline completo y tabla de todo el feedback |
| 18 | [18_sesion_3dic_P1_color_a_temperatura_CIELAB.md](18_sesion_3dic_P1_color_a_temperatura_CIELAB.md) | Diario 3 dic | Convertir color a temperatura con CIELAB (texto no transcrito) |
| 19 | [19_sesion_3dic_P2_textura_GLCM.md](19_sesion_3dic_P2_textura_GLCM.md) | Diario 3 dic | GLCM dentro de la máscara (texto no transcrito) |
| 20 | [20_sesion_3dic_P3_descriptores_de_forma.md](20_sesion_3dic_P3_descriptores_de_forma.md) | Diario 3 dic | Descriptores geométricos de componentes conexas (texto no transcrito) |
| 21 | [21_sesion_3dic_P4_depuracion_resultados_raros.md](21_sesion_3dic_P4_depuracion_resultados_raros.md) | Diario 3 dic | Prompt de depuración: diagnosticar resultados raros (texto no transcrito) |

## Evidencias

- [`evidencias/verificar_criterios.py`](evidencias/verificar_criterios.py) ejecuta, sobre el código final, los criterios de aceptación y los casos de prueba de los prompts 5, 6, 7, 10 y 11. La salida está en [`evidencias/salida_verificacion.txt`](evidencias/salida_verificacion.txt): **11 de 15 comprobaciones pasan**. De las 4 que fallan, 1 es un caso mal planteado (la rampa JET no es lineal en tono; ver el archivo 10). Las otras 3 son los números esperados del caso sintético del prompt 10, que no se reproducen porque el prompt no dice cómo se construye la rampa (ver el archivo 15).
- [`../evidencias/`](../evidencias/README.md) tiene la segmentación paso a paso y las capturas de la interfaz real.

Para reproducir todo desde la raíz del repo (requiere `pip install pillow numpy opencv-python matplotlib`):

```bash
python prompts/evidencias/verificar_criterios.py
python evidencias/generar_evidencias.py
python evidencias/capturar_interfaz.py      # macOS, abre la app y toma capturas
```

## Por qué los prompts de construcción están armados así

Resumen de `FinalApp/PROMPTS.md`:

- **Prompt 0 de sistema:** fija el rol, el tema y las restricciones una sola vez. Relacionado: en la sesión del 3 dic la IA confundió el proyecto con otro reto (diario).
- **Un módulo por prompt**, en orden de dependencias. Pedir todo junto produce código incompleto.
- **Ecuaciones explícitas**, para que la IA no elija otra fórmula. Por ejemplo, que no calcule el % sobre la imagen total en vez de sobre el área con datos.
- **Valores por defecto concretos:** 7 niveles, brillo 40, saturación 60, 30 m y 20–45 °C.
- **Criterios de aceptación con resultado esperado**, para comprobar con números en lugar de «se ve bien».
- **Errores conocidos escritos como restricciones:** el bilateral activado por defecto, el `size mismatch` y el `hasattr` sobre un dict. Así la IA no los repite.
