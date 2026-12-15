# Prompt de construcción 4: Editor PDI: segmentación, frecuencia y geometría

| | |
|---|---|
| **Fuente** | `FinalApp/PROMPTS.md`, sección «Prompt 4» (fecha no registrada en el diario) |
| **Fase** | Construcción de la aplicación |
| **Produce** | `visualizador_pdi.py` (SEGMENTACIÓN, FRECUENCIA y GEOMETRÍA) |
| **Estructura** | rol → contexto → tarea → especificación matemática → restricciones → criterios de aceptación → formato de salida |

## Prompt (texto literal)

```text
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

## Pipeline

```
gris f ─► umbral simple / Otsu (max σ_B²) ─► componentes conexas V4/V8 (paleta[etiquetas])
       ─► diferencial G−R ─► Sobel |∇f| ─► Canny (T/2, T)
       ─► DFT centrada → filtro ideal pasa-bajas/altas → |IDFT| ; espectro 20·log(1+|F|)
       ─► DCT 8×8 + cuantización q → IDCT ; MSE y PSNR
RGBA  ─► rotación (expand) → escala (Lanczos) → traslación (warpAffine) → viñeta → opacidad
```

## Resultado / evidencia

Las pestañas «Seg.», «Frec.» y «Geom.» del editor PDI. La imagen de la presentación `diapositiva_3.png` usa los **bordes Sobel** de esta etapa (`FinalApp/imagenes_presentacion/diapositiva_3.png`):

![Diapositiva con Sobel y 7 niveles](../FinalApp/imagenes_presentacion/diapositiva_3.png)

## Feedback recibido y corrección

Errores de una versión anterior, documentados en `FinalApp/LEEME.md`:

| Problema observado | Corrección escrita en el prompt |
|---|---|
| Rotar o escalar lanzaba **`size mismatch`** | «recalcula el tamaño antes de unir canales» |
| Las **componentes conexas tardaban ~5 s** | Indexar la paleta con NumPy (`colores[etiquetas]`): ahora **0.07 s** |
| La **DCT dejaba franjas negras** en los bordes | «Los bordes que no completan un bloque se copian del original» |
