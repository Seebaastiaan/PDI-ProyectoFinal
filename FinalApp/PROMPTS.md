# Prompts para construir el proyecto desde cero

Proyecto: **Análisis multitemporal del cambio climático mediante segmentación de mapas en pseudocolor (PDI)**

**Cómo usarlos:** el **Prompt 0** fija el contexto y las reglas para toda la conversación. Después se manda **un prompt por turno**, en orden, y se revisa cada resultado antes de seguir. Cada prompt tiene la misma estructura: *rol → contexto → tarea → especificación matemática → restricciones → criterios de aceptación → formato de salida*.

---

## Prompt 0 — Contexto del sistema (se manda una sola vez)

```
# ROL
Eres un ingeniero de software senior especializado en Procesamiento Digital de Imágenes (PDI),
percepción remota y Python científico (NumPy, OpenCV, Pillow) con interfaces en Tkinter.

# CONTEXTO DEL PROYECTO
Proyecto final universitario de la materia Procesamiento Digital de Imágenes.
Tema: "Análisis multitemporal del cambio climático mediante segmentación de mapas en pseudocolor".
Se parte de mapas satelitales en pseudocolor (escala tipo JET/arcoíris: azul = valor bajo,
cian, verde, amarillo, naranja, rojo = valor alto) de la MISMA zona en distintos años.
El objetivo es convertir colores en magnitudes medibles (píxeles, %, hectáreas, °C estimados)
y concluir cuantitativamente cómo cambió la zona.

Clases temáticas agrupadas sobre la escala de color (de azul a rojo):
- TWI: índice de humedad (agua / zonas húmedas, valores bajos)
- TVI: índice de vegetación (cobertura vegetal, valores intermedios)
- IST: temperatura superficial (zonas calientes / suelo expuesto, valores altos)

# STACK Y RESTRICCIONES GLOBALES
- Python 3.11+, numpy, opencv-python, pillow, matplotlib (solo para colormaps), tkinter/ttk.
- Todo el procesamiento debe ser VECTORIZADO con NumPy/OpenCV: prohibido recorrer píxeles
  con bucles for de Python (excepción: bloques 8×8 de la DCT).
- Separación estricta: módulos de CÁLCULO sin importar tkinter; módulos de INTERFAZ que solo
  llaman a funciones de cálculo.
- Identificadores, comentarios e interfaz en español.
- Las imágenes viajan internamente como PIL RGBA; para OpenCV se convierten a BGR/gris y
  se regresan. Conservar el canal alfa.
- Rendimiento objetivo: < 1 s para recalcular una imagen de 2000×2000.

# ARQUITECTURA FINAL (no la implementes todavía, solo tenla presente)
main.py                     → una ventana con 3 pestañas (ttk.Notebook) conectadas
tema.py                     → paleta oscura, estilos ttk y componentes reutilizables
visualizador_pdi.py         → editor PDI (luz, color, filtros, morfología, segmentación,
                              frecuencia, geometría)
niveles_color.py            → cálculo: segmentación HSV por niveles, áreas, hectáreas,
                              leyenda, análisis de temperatura (SIN interfaz)
visualizador_niveles.py     → interfaz de la segmentación multitemporal
visualizador_comparacion.py → comparación entre años (evolución, escala de colores,
                              cambio de temperatura)

# FORMATO DE RESPUESTA (para todos los turnos)
1. Explicación breve (≤ 10 líneas) de las decisiones técnicas.
2. Código COMPLETO de cada archivo pedido, en bloques separados, listo para ejecutar.
3. Lista de cómo verificar que funciona.
No inventes funciones de librerías; si una API tiene matices (BGR vs RGB, rango de H en
OpenCV según el dtype), acláralo en un comentario.

Responde solo "Entendido" y espera el primer prompt de tarea.
```

---

## Prompt 1 — Base: tema visual y ventana principal

```
# TAREA
Implementa tema.py y main.py.

## tema.py
Paleta oscura (constantes):
BG #0B0E14, SURFACE #11151F, PANEL #161B27, CARD #1C2230, CARD_HI #232A3B,
BORDER #2A3142, TEXT #E6EAF2, SUBTEXT #8A93A6, MUTED #5B6478, OK #3DDC97, WARN #F5A524.
FUENTE = "Segoe UI", MONO = "Consolas".

Funciones (cada una devuelve el widget creado):
- configurar_estilos(acento): registra UNA sola vez los estilos ttk (Notebook, Treeview,
  Combobox, Scale, Radiobutton) usando un flag global.
- estilo_botones(prefijo, acento, hover): estilos "<prefijo>.Primario.TButton" y
  "<prefijo>.Secundario.TButton".
- encabezado(parent, titulo, subtitulo, acento) → devuelve el frame derecho para poner botones.
- barra_conexion(parent, conectores, acento, prefijo, al_enviar): un botón "Enviar → <nombre>"
  por cada visualizador conectado.
- barra_estado(parent) → devuelve set_estado(texto, color=SUBTEXT).
- selector_segmentado(parent, opciones[(valor, texto)], variable, acento, al_cambiar, bg):
  control tipo pestañas pequeñas; expone .repintar().
- panel_con_scroll(parent) → (exterior, interior) con Canvas + Scrollbar + rueda del ratón.
- seccion(parent, texto, acento), tarjeta_slider(parent, etiqueta, var, lo, hi, acento,
  al_cambiar, fmt), tarjeta_combo(...), tarjeta_radio(...).
- lienzo_imagen(parent, mensaje) y dibujar_en_lienzo(canvas, pil_img): escala la imagen
  manteniendo la relación de aspecto: s = min(W_c / W_i, H_c / H_i), la centra y guarda
  la referencia PhotoImage para que el recolector de basura no la borre.

## main.py
- Tk 1450×880 (mínimo 1200×700), título "Análisis de Cambio Climático · PDI".
- MODULOS = [(visualizador_pdi,"PDI"), (visualizador_niveles,"Niveles de color"),
  (visualizador_comparacion,"Comparación")].
- Contrato de cada módulo: crear_ventana(master, conectores) → dict API con las claves
  {"nombre", "frame", "get_image", "set_image"} y, opcionalmente,
  {"set_resultados", "get_resultados"}.
- Cada módulo recibe la lista de los OTROS conectores
  {"nombre", "api", "tab", "mostrar"}; "mostrar" selecciona su pestaña (nb.select).

# CRITERIOS DE ACEPTACIÓN
- Los estilos no se registran dos veces.
- Se puede añadir un módulo nuevo agregando una sola tupla a MODULOS.
- Mientras no existan los visualizadores, entrega módulos stub que cumplan el contrato
  para poder ejecutar main.py.
```

---

## Prompt 2 — Editor PDI: luz, color y pseudocolor

```
# TAREA
Implementa visualizador_pdi.py: un editor no destructivo. Se guarda la imagen ORIGINAL y
cada cambio de parámetro re-ejecuta procesar(original) completo. El recálculo se retrasa
150 ms con root.after (debounce) para que mover un slider no lo dispare en cada paso.
Vista "Resultado | Original" para comparar.

Pipeline en este ORDEN exacto (f = imagen de entrada, r ∈ [0,255]):

## 1. Luz
- Brillo (k ∈ [0,3], 1 = sin cambio):         g = k · f
- Contraste (k ∈ [0,3]):                       g = μ + k (f − μ),  μ = media de la luminancia
- Gamma (γ ∈ [0.1,3]), con LUT de 256 valores: s = 255 · (r / 255)^(1/γ)
- Exposición (EV ∈ [−2,2]):                    g = clip(f · 2^EV, 0, 255)

## 2. Color
- Saturación (k ∈ [0,3]): interpolar con la versión en gris
      L = 0.299 R + 0.587 G + 0.114 B ;   g = L + k (f − L)
- Temperatura de color (t ∈ [−100,100]):  R' = R + 0.5 t ,  B' = B − 0.5 t  (con clip)
- Pseudocolor: convertir a gris I y aplicar una LUT de colormap
  (cv2.applyColorMap: JET, HOT, OCEAN, BONE, COOL) más un colormap propio "Chochua"
  creado con matplotlib LinearSegmentedColormap.
  Es la operación clave del proyecto: transforma intensidad → color para que el módulo
  de niveles pueda medirla.

## 3. Composición alfa
Al abrir PNG con transparencia, componer sobre negro:  C = α F + (1 − α) · 0.
El negro se interpretará después como "fondo / sin dato".

# RESTRICCIONES
- Ningún filtro activo por defecto (en una versión anterior el bilateral venía activado
  y las imágenes a color salían grises: evítalo).
- Reset y Abrir deben tardar < 1 s con fotos de 12 MP. Reconstruye la vista previa una
  sola vez, no por cada slider.
- Guardar en PNG conserva la opacidad.

# SALIDA
Código completo del archivo con las secciones de Prompt 3 y Prompt 4 marcadas como
"# TODO" para completarlas en los siguientes turnos.
```

---

## Prompt 3 — Editor PDI: filtrado espacial y morfología

```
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

---

## Prompt 4 — Editor PDI: segmentación, frecuencia y geometría

```
# TAREA
Completa las etapas de SEGMENTACIÓN, FRECUENCIA y GEOMETRÍA en visualizador_pdi.py.

## Segmentación (sobre gris f, umbral T ∈ [0,255])
- Umbral simple:   g(x,y) = 255 si f(x,y) > T ; 0 en otro caso
- Umbral de Otsu: elegir T* que maximiza la varianza entre clases
      σ_B²(T) = ω₀(T) · ω₁(T) · [μ₀(T) − μ₁(T)]²
      ω₀ = Σ_{i≤T} p_i ,  ω₁ = 1 − ω₀ ,  p_i = histograma normalizado
- Componentes conexas sobre la imagen binarizada con conectividad V4 o V8
  (cv2.connectedComponents). Colorear cada etiqueta con una paleta aleatoria de semilla
  fija (42), fondo negro, y escribir "Componentes: n−1 (V8)". Debe tardar < 0.1 s:
  indexar la paleta con NumPy (colores[etiquetas]), sin bucles.
- Diferencial G−R (realce de vegetación):
      d = (G − R) suavizado con mediana 5×5
      salida = 255 si d < 0 ;  200 si 0 ≤ d < T_d/2 ;  100 si T_d/2 ≤ d < T_d ;  0 si d ≥ T_d
- Bordes Sobel:
      Gx = [[−1,0,1],[−2,0,2],[−1,0,1]] * f ,   Gy = Gxᵀ * f
      |∇f| = √(Gx² + Gy²)   normalizado a [0,255]
- Bordes Canny con histéresis: umbral bajo T/2, umbral alto T.

## Dominio de la frecuencia (sobre gris M×N)
- Transformada discreta de Fourier 2D centrada (fftshift):
      F(u,v) = Σ_{x=0}^{M−1} Σ_{y=0}^{N−1} f(x,y) · e^{−j2π(ux/M + vy/N)}
- Filtro ideal con D(u,v) = distancia al centro y D₀ = c · min(M,N)/2, c ∈ (0,1]:
      Pasa bajas: H = 1 si D ≤ D₀, 0 si no ;   Pasa altas: H = 1 si D > D₀, 0 si no
      g = | IDFT( ifftshift( F · H ) ) |
- Espectro de magnitud para visualizar: S = 20 · log(1 + |F|), normalizado a [0,255].
- DCT por bloques 8×8 (compresión tipo JPEG) con factor de cuantización q:
      F(u,v) = ¼ C(u)C(v) Σ_x Σ_y f(x,y) cos[(2x+1)uπ/16] cos[(2y+1)vπ/16]
      C(0) = 1/√2, C(k) = 1 en otro caso
      F_q = round(F / q) · q ,   reconstrucción con la IDCT
  Mostrar la calidad: MSE = (1/MN) Σ (f − ĝ)² ,   PSNR = 20 · log10(255 / √MSE) dB.
  Los bordes que no completan un bloque se copian del original, sin dejar franjas negras.

## Geometría (sobre RGBA, conservando el alfa)
- Rotación θ (con expand=True, interpolación bicúbica):
      [x', y']ᵀ = [[cos θ, −sin θ],[sin θ, cos θ]] · [x, y]ᵀ
- Escala s (Lanczos): W' = s·W, H' = s·H
- Traslación con matriz afín M = [[1,0,tx],[0,1,ty]] (cv2.warpAffine, borde transparente).
- Viñeta v:  d = √(((x − w/2)/(w/2))² + ((y − h/2)/(h/2))²),  RGB · clip(1 − v·d, 0, 1)
- Opacidad: α' = α · o.

# CRITERIOS DE ACEPTACIÓN
- Rotar o escalar no debe lanzar "size mismatch": recalcula el tamaño antes de unir canales.
- La API set_image/get_image intercambia PIL RGBA con los demás módulos.
```

---

## Prompt 5 — Núcleo matemático: segmentación por niveles de color

```
# TAREA
Implementa niveles_color.py (SIN tkinter): la segmentación de mapas en pseudocolor por
niveles de la escala de tono.

# FUNDAMENTO
En un mapa JET el valor físico está codificado en el TONO. Se usa el espacio HSV porque
separa el tono (H) de la intensidad (V) y la pureza (S).

Conversión RGB → HSV (r,g,b ∈ [0,1]):
    V = max(r,g,b) ,   m = min(r,g,b) ,   S = (V − m)/V   (S = 0 si V = 0)
    H = 60° · { (g − b)/(V − m)        si V = r
              { 2 + (b − r)/(V − m)    si V = g
              { 4 + (r − g)/(V − m)    si V = b        (mod 360°)
Usa cv2.cvtColor sobre float32 en [0,1] para obtener H en [0,360) (con uint8 OpenCV
daría H en [0,180): acláralo en un comentario).

# ALGORITMO analizar(img_rgb, n_niveles=7, brillo_min=40, saturacion_min=60,
#                    suavizado="Ninguno", nombres=None)
1. Pre-filtrado opcional con mediana k ∈ {1,3,5,7} para reducir los artefactos JPEG
   en los bordes entre colores.
2. Posición normalizada en la escala (0 = azul, 1 = rojo):
       H_ini = 240° (azul),  H_fin = 0° (rojo)
       pos = (H_ini − H) / (H_ini − H_fin)
       si H > 300° (magentas) → pos = 1 ;   pos = clip(pos, 0, 1)
3. Cuantización uniforme en N niveles:
       etiqueta = min( ⌊pos · N⌋ , N − 1 )
4. Máscaras de exclusión (S y V escalados a [0,255]):
       FONDO     (−1): V < brillo_min           (negro / sin dato)
       SIN_COLOR (−2): ¬FONDO ∧ S < sat_min     (grises, blancos, nubes, texto)
5. Medición, con np.bincount sobre las etiquetas válidas:
       A_i (área aproximada) = nº de píxeles del nivel i
       P_datos = Σ A_i
       %imagen_i = 100 · A_i / (W·H)
       %datos_i  = 100 · A_i / P_datos
6. Metadatos por nivel: índice, número, nombre (de la lista `nombres`, o "Nivel i"),
   rango de tono [H_ini − i·Δ, H_ini − (i+1)·Δ] con Δ = 240/N,
   color representativo = HSV(H_centro, 1, 1) → RGB.

Devuelve un dict: etiquetas (matriz int32), niveles (lista), total, px_fondo,
px_sin_color, px_datos, ancho, alto.

# FUNCIONES AUXILIARES
- imagen_segmentada(res): imagen en colores planos usando una LUT de (N+2) colores
  indexada con la matriz de etiquetas (sin bucles). Sin color → (120,124,135),
  fondo → (11,14,20).
- imagen_resaltada(img, res, i, atenuar=0.18): oscurece todo menos el nivel i y dibuja
  su contorno con cv2.findContours + drawContours en blanco.
- filas_csv(res): tabla exportable con las filas de cada nivel más sin color, fondo,
  área con datos y total.

# CRITERIOS DE ACEPTACIÓN
- Prueba: una rampa horizontal en gris → COLORMAP_JET con N = 4 debe dar ≈ 25 % por nivel.
- Σ A_i + px_fondo + px_sin_color = W·H exactamente.
- Una imagen de 2000×2000 se procesa en < 300 ms.
- Explica por qué el área es aproximada: el píxel es la unidad mínima y los bordes
  mezclan colores.
```

---

## Prompt 6 — Conversión de píxeles a hectáreas

```
# TAREA
Agrega a niveles_color.py la conversión de área en píxeles → hectáreas.

# MODELO
1 ha = 10 000 m². Cada píxel cubre un área fija en el terreno (GSD, Ground Sample Distance).
Dos modos:
- "resolucion": el usuario da R (metros por lado del píxel)
       ha/px = R² / 10 000          Ej.: Landsat R = 30 m → 900 m² = 0.09 ha/px
- "area": el usuario conoce el área real A (ha) de la zona con datos
       ha/px = A / P_datos
  (útil cuando las imágenes son capturas de pantalla y la resolución no es la del satélite;
  además normaliza todos los años a la misma área total)

Después:  ha_i = A_i · ha/px ;   ha_datos = P_datos · ha/px ;   ha_total = W·H · ha/px

# FUNCIONES
- ha_por_pixel(modo, valor, px_datos) → float. Si el valor es inválido o ≤ 0, devuelve 0
  sin lanzar excepción.
- agregar_hectareas(res, modo, valor): añade res["ha_px"], res["ha_datos"],
  res["ha_total"] y a cada nivel nv["ha"] y nv["intensidad"].
- Amplía filas_csv con la columna area_hectareas y una fila final
  "Hectáreas por píxel = X ha (Y m²)".

# CRITERIOS DE ACEPTACIÓN
- 100 px con R = 30 → 9.0 ha.
- Modo área con A = 1000 → Σ ha_i = 1000 (± error de redondeo).
```

---

## Prompt 7 — Leyenda semántica de colores

```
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

---

## Prompt 8 — Interfaz de niveles de color (multitemporal)

```
# TAREA
Implementa visualizador_niveles.py usando SOLO las funciones de niveles_color.py y tema.py.

# ESTADO
estado["imagenes"] = [{"nombre", "original"(PIL RGBA), "rgb"(np uint8), "res", "seg"}]
estado["actual"], estado["sel"] (nivel resaltado), caché de resaltados
(clave "imagen_nivel"), id del after para el debounce.

# INTERFAZ
Izquierda: selector [Original | Segmentada | Resaltar nivel] + lienzo.
Panel derecho con scroll, en este orden:
1. IMÁGENES CARGADAS: Listbox + Entry "Nombre para comparación (ej. 2019)" que renombra
   en vivo.
2. PARÁMETROS: niveles 2–12 (7), brillo mínimo 0–120 (40), saturación mínima 0–150 (60),
   suavizado (3×3), nombres de niveles separados por coma
   (por defecto "TWI, TWI, TVI, TVI, TVI, IST, IST").
3. CONVERSIÓN PÍXELES → HECTÁREAS: selector [Por resolución (m/px) | Por área conocida (ha)],
   Entry del valor (30 por defecto) y un texto que muestre el cálculo:
   "1 píxel = X m² = Y ha · 1 ha = Z píxeles" y "Área con datos: P px × Y = H ha".
4. RESUMEN: tres tarjetas: área con datos (px, ha, %), fondo, nivel dominante
   (argmax A_i, escrito en su color).
5. RESULTADOS POR NIVEL: Treeview con una muestra de color (PhotoImage 14×14) y las columnas
   ÁREA (px) | HECTÁREAS | % IMAGEN | % CON DATOS, más filas de sin color, fondo y TOTAL.
6. LEYENDA: barra de escala azul→rojo numerada (Canvas redimensionable) con
   "◀ BAJO (frío / húmedo)" y "ALTO (caliente) ▶", una fila por nivel (muestra de color,
   "n. Color · Clase · Intensidad (rango)" y significado), y filas para gris y negro.
7. DISTRIBUCIÓN: barras horizontales en Canvas (% con datos); clic en una barra →
   resaltar ese nivel.

# COMPORTAMIENTO
- Cualquier cambio de parámetro recalcula TODAS las imágenes (debounce 150 ms) y muestra
  "N imágenes analizadas en X ms" en la barra de estado.
- Clic en una fila de la tabla o en una barra → vista "Resaltar nivel".
- Exportar CSV de todas las imágenes (utf-8-sig para que Excel muestre bien los acentos).
- Enviar → Comparación: manda [{"nombre", "res"}] con set_resultados. Comprueba que la API
  tenga esa clave con `"set_resultados" in api` (es un dict: no uses hasattr).
- Enviar a otro módulo: manda la imagen segmentada con set_image.
```

---

## Prompt 9 — Comparación: evolución y escala de colores

```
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

---

## Prompt 10 — Análisis final de cambio de temperatura

```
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

---

## Prompt 11 — Validación, pruebas y documentación

```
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

---

## Por qué los prompts están armados así

- **Prompt 0 de sistema:** fija el rol, el tema y las restricciones una sola vez. Así no hay que repetirlos y la IA no cambia de stack a mitad del proyecto.
- **Descomposición en pasos:** un módulo por prompt, en orden de dependencias. Pedir todo junto produce código incompleto.
- **Ecuaciones explícitas:** evitan que la IA elija otra fórmula. Por ejemplo, que divida el tono en otro rango o que calcule el porcentaje sobre la imagen total en vez de sobre el área con datos.
- **Valores por defecto concretos:** 7 niveles, brillo 40, saturación 60, 30 m, 20–45 °C. Con ellos el resultado es reproducible y comparable con la versión original.
- **Criterios de aceptación y casos de prueba con resultado esperado:** permiten comprobar cada entrega con números en lugar de "se ve bien".
- **Errores conocidos escritos como restricciones:** el bilateral activado por defecto, el `size mismatch` y el `hasattr` sobre un diccionario. Así la IA no los repite.
