# Detección de impactos del cambio climático mediante PDI

> **Nota sobre las fechas:** el proyecto se desarrolló del 21 de noviembre al 4 de diciembre de 2026 en esta [carpeta de Google Drive](https://drive.google.com/drive/folders/1xGUZl7JE4DUMli5XO5jQC2pwigY8-eMk?usp=sharing)
> y se migró a este repositorio el 15 de diciembre de 2026, por eso los commits tienen esa fecha.
> La versión final de la app es del 4 de diciembre (`Final.zip`, idéntica a `FinalApp/`); el trabajo por día está en `docs/Bitacora de trabajo.pdf`.

Proyecto final de **Procesamiento Digital de Imágenes** · IPN · ESCOM · grupo 4BM2 · Docente: María Elena Cruz Meza.

Es una aplicación en Python (Tkinter, OpenCV, NumPy, Pillow, Matplotlib) que convierte mapas térmicos satelitales en pseudocolor en medidas por año: píxeles, %, hectáreas y °C estimados. Con esas medidas compara cómo cambió la zona entre años. El método central es la **segmentación por niveles de color**: el tono (H en HSV) de cada píxel indica en qué parte de la escala azul → rojo está, y esa escala se divide en N niveles agrupados en tres clases: TWI (humedad), TVI (vegetación) e IST (zonas calientes).

**Equipo:** Cortes Áviles Yoshua (líder y coordinador) · Humanez Urrego Carolina (analista y crítica) · Jara Hernández Carlos Sebastián (diseñador y controlador) · Martínez Castillo Dylan (tester y secretario) · Sánchez Martínez Emiliano (programador y portavoz).

## Cómo ejecutar

```bash
pip install pillow numpy opencv-python matplotlib
cd FinalApp
python main.py
```

Se abre una sola ventana con tres pestañas conectadas: **PDI**, **Niveles de color** y **Comparación**.

## Estructura de carpetas

```
PDI-ProyectoFinal/
├── README.md                  ← este archivo
├── FinalApp/                  ← la aplicación y sus datos
│   ├── main.py                    ventana principal con 3 pestañas
│   ├── tema.py                    paleta, estilos y componentes de interfaz compartidos
│   ├── visualizador_pdi.py        editor PDI: luz, color, filtros, morfología, segmentación, frecuencia, geometría
│   ├── niveles_color.py           CÁLCULO (sin interfaz): segmentación por niveles, hectáreas, leyenda, temperatura
│   ├── visualizador_niveles.py    interfaz de la segmentación multitemporal
│   ├── visualizador_comparacion.py  comparación entre años (evolución, escala de colores, temperatura)
│   ├── Temperatura_Golfo_2021.png … 2025.png   mapas térmicos de entrada (pseudocolor)
│   ├── PROMPTS.md                 prompts usados para construir la aplicación con IA
│   ├── LEEME.md                   manual técnico del método
│   ├── Detección de Impactos … PDI.pdf  (+ versión «con imágenes»)  presentación final
│   └── imagenes_presentacion/     imágenes con resultados reales para la presentación y su script
├── docs/                      ← entregables del equipo
│   ├── AUDITORIA_Y_REORGANIZACION_2026-12-15.md   auditoría del código, pruebas y hallazgos
│   ├── Bitacora de trabajo.docx / .pdf            bitácora diaria (días 1 a 5)
│   ├── Comic.png / .pdf                           cómic del proyecto
│   ├── Diario de trabajo.docx / .pdf              diario reflexivo y de metacognición por sesión
│   ├── diagrama_flujo_pipeline.png / .pdf         diagrama de flujo del pipeline de la app
│   └── Informe de trabajo PDI.docx / .pdf         informe final
├── prompts/                   ← un .md por prompt: texto, pipeline, resultado y feedback
│   ├── README.md                  índice y flujo general
│   ├── 01-04_planeacion_*.md      prompts de planeación (diario, 24 nov)
│   ├── 05-16_construccion_*.md    prompts 0-11 de construcción (FinalApp/PROMPTS.md)
│   ├── 17-21_sesion_3dic_*.md     prompts de la sesión del 3 dic (CIELAB, GLCM, forma, depuración)
│   └── evidencias/                script que verifica los criterios de aceptación + su salida
└── evidencias/                ← la segmentación paso a paso, con capturas
    ├── README.md                  descripción y fórmula de cada paso
    ├── generar_evidencias.py      genera capturas/ con el código real del proyecto
    ├── capturar_interfaz.py       abre la app y toma capturas de cada vista (macOS)
    ├── capturas/                  imágenes de cada paso + tabla CSV + informe de temperatura
    └── capturas_interfaz/         capturas de la aplicación en funcionamiento
```

### Qué contiene cada carpeta y por qué

| Carpeta | Contenido | Por qué existe |
|---|---|---|
| `FinalApp/` | El código de la aplicación, los mapas de entrada, la presentación y la documentación técnica (`LEEME.md`, `PROMPTS.md`). | Junta todo lo necesario para **ejecutar** el proyecto. El código está separado en módulos de **cálculo** (`niveles_color.py`, sin Tkinter) y de **interfaz** (`visualizador_*.py`, `tema.py`). Así el método se puede probar y reutilizar sin abrir ventanas, y se puede agregar una pestaña nueva con una sola línea en `main.py`. |
| `FinalApp/imagenes_presentacion/` | Las imágenes `diapositiva_N.png` y `generar_imagenes.py`. | Las figuras de la presentación se generan con los resultados reales de `niveles_color.py`, no se dibujan a mano. |
| `docs/` | La auditoría y reorganización, la bitácora y el diario de trabajo, el cómic, el diagrama de flujo del pipeline y el informe de trabajo, en formato editable y en PDF. | Junta los **entregables** del curso en un solo lugar, separados del código. Las figuras y tablas del informe se calcularon con las funciones de `niveles_color.py` sobre los cinco mapas. |
| `prompts/` | Un archivo por prompt, con el texto literal, el pipeline, cómo se refleja en el proyecto y el feedback que corrigió el resultado de la IA. | Documenta **cómo se construyó** el proyecto con IA. Cada archivo registra qué se pidió, qué salió y qué hubo que corregir, según el diario de trabajo y la documentación del repo. |
| `prompts/evidencias/` | `verificar_criterios.py` y `salida_verificacion.txt`. | Comprueba con números, sobre el código final, los criterios de aceptación escritos en los prompts. Resultado: 11 de 15 se cumplen; las 4 fallas están explicadas en los archivos 10 y 15. |
| `evidencias/` | Las capturas paso a paso de la segmentación y de la aplicación funcionando. | Muestra **qué hace el método** en cada etapa: composición sobre negro → mediana → HSV → posición en la escala → niveles → máscaras → segmentación → medición → comparación entre años. Las imágenes se pueden regenerar con los scripts. |

## Reproducir las evidencias

Desde la raíz del repositorio:

```bash
python prompts/evidencias/verificar_criterios.py   # criterios de aceptación de los prompts
python evidencias/generar_evidencias.py            # segmentación paso a paso → evidencias/capturas/
python evidencias/capturar_interfaz.py             # capturas de la app (macOS, requiere permiso de grabación de pantalla)
```

## Notas

- Las temperaturas son **estimaciones** a partir de la escala de color (cada nivel vale la temperatura de su punto medio), no mediciones radiométricas.
- La interfaz usa por defecto **30 m/píxel** y **20–45 °C**. La presentación usa **1000 m/píxel** (MODIS) y **15–45 °C**. Para reproducir los números de la presentación hay que cambiar esos valores en la interfaz.
