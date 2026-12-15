# =============================================================================
#  visualizador_pdi.py  ·  Cortes Aviles Yoshua | ESCOM IPN | 4BM2
#  Interfaz con sub-pestañas por categoría.
# =============================================================================
import os
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import numpy as np
import cv2
from PIL import Image, ImageEnhance, ImageFilter
from matplotlib.colors import LinearSegmentedColormap

import tema as T

NOMBRE = "PDI"
ACENTO = "#6366F1"
ACENTO_HOVER = "#818CF8"
PREFIJO = "PDI"

DEFAULTS = {
    "brillo": 1.0, "contraste": 1.0, "exposicion": 0.0, "gamma": 1.0,
    "saturacion": 1.0, "temperatura": 0.0,
    "nitidez": 1.0, "gauss_blur": 0.0, "mediana": 1,
    "bilateral_d": 0, "bilateral_sc": 75,
    "rotacion": 0.0, "escala": 1.0, "traslado_x": 0, "traslado_y": 0,
    "opacidad": 1.0, "vineta": 0.0,
    "morfo_kernel": 3, "morfo_iters": 1,
    "umbral": 127, "diff_umbral": 20,
    "fft_cutoff": 0.30, "dct_q": 0.5,
}

MAPAS_CV = {
    "JET": cv2.COLORMAP_JET, "HOT": cv2.COLORMAP_HOT, "OCEAN": cv2.COLORMAP_OCEAN,
    "BONE": cv2.COLORMAP_BONE, "COOL": cv2.COLORMAP_COOL,
}
CHOCHUA = LinearSegmentedColormap.from_list(
    "Chochua", [(0.1, 0.0, 0.2), (0.2, 0.0, 0.5), (0.6, 0.2, 0.7),
                (1.0, 0.6, 0.8), (1.0, 0.9, 1.0)])


def pil_a_bgr(img):
    return cv2.cvtColor(np.array(img.convert("RGB")), cv2.COLOR_RGB2BGR)


def gris_a_pil(gray):
    return Image.fromarray(gray, "L").convert("RGB")


def bgr_a_pil(bgr):
    return Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), "RGB")


def crear_ventana(master, conectores=None):
    conectores = conectores or []
    T.configurar_estilos(ACENTO)
    T.estilo_botones(PREFIJO, ACENTO, ACENTO_HOVER)

    estado = {"original": None, "actual": None, "after": None, "nombre": ""}

    V = {
        "brillo": tk.DoubleVar(), "contraste": tk.DoubleVar(), "exposicion": tk.DoubleVar(),
        "gamma": tk.DoubleVar(), "saturacion": tk.DoubleVar(), "temperatura": tk.DoubleVar(),
        "nitidez": tk.DoubleVar(), "gauss_blur": tk.DoubleVar(), "mediana": tk.IntVar(),
        "bilateral_d": tk.IntVar(), "bilateral_sc": tk.IntVar(),
        "rotacion": tk.DoubleVar(), "escala": tk.DoubleVar(),
        "traslado_x": tk.IntVar(), "traslado_y": tk.IntVar(),
        "opacidad": tk.DoubleVar(), "vineta": tk.DoubleVar(),
        "morfo_kernel": tk.IntVar(), "morfo_iters": tk.IntVar(),
        "umbral": tk.IntVar(), "diff_umbral": tk.IntVar(),
        "fft_cutoff": tk.DoubleVar(), "dct_q": tk.DoubleVar(),
    }
    OPC = {
        "pseudocolor": tk.StringVar(value="Ninguno"),
        "morfo_op": tk.StringVar(value="Ninguna"), "morfo_forma": tk.StringVar(value="Rect"),
        "seg_op": tk.StringVar(value="Ninguna"), "cc_conn": tk.StringVar(value="V8"),
        "freq_op": tk.StringVar(value="Ninguna"), "fft_tipo": tk.StringVar(value="Pasa bajas"),
    }
    OPC_INICIAL = {k: v.get() for k, v in OPC.items()}
    v_vista = tk.StringVar(value="resultado")

    root_frame = tk.Frame(master, bg=T.BG)

    # ── Pipeline ─────────────────────────────────────────────────────────────
    def procesar(img_rgba):
        g = lambda k: V[k].get()
        rgb = img_rgba.convert("RGB")
        alfa = img_rgba.split()[3]

        rgb = ImageEnhance.Brightness(rgb).enhance(g("brillo"))
        rgb = ImageEnhance.Contrast(rgb).enhance(g("contraste"))
        gamma = g("gamma")
        if gamma != 1.0:
            inv = 1.0 / gamma
            rgb = rgb.point([int((i / 255.0) ** inv * 255) for i in range(256)] * 3)
        exp = g("exposicion")
        if exp != 0:
            arr = np.clip(np.asarray(rgb, np.float32) * (2 ** exp), 0, 255)
            rgb = Image.fromarray(arr.astype(np.uint8), "RGB")

        rgb = ImageEnhance.Color(rgb).enhance(g("saturacion"))
        temp = g("temperatura")
        if temp != 0:
            arr = np.asarray(rgb, np.float32).copy()
            arr[..., 0] = np.clip(arr[..., 0] + temp * 0.5, 0, 255)
            arr[..., 2] = np.clip(arr[..., 2] - temp * 0.5, 0, 255)
            rgb = Image.fromarray(arr.astype(np.uint8), "RGB")
        pc = OPC["pseudocolor"].get()
        if pc != "Ninguno":
            gray = cv2.cvtColor(pil_a_bgr(rgb), cv2.COLOR_BGR2GRAY)
            if pc in MAPAS_CV:
                rgb = bgr_a_pil(cv2.applyColorMap(gray, MAPAS_CV[pc]))
            elif pc == "Chochua":
                rgb = Image.fromarray((CHOCHUA(gray / 255.0)[..., :3] * 255).astype(np.uint8), "RGB")

        rgb = ImageEnhance.Sharpness(rgb).enhance(g("nitidez"))
        if g("gauss_blur") > 0:
            rgb = rgb.filter(ImageFilter.GaussianBlur(radius=g("gauss_blur")))
        med = int(g("mediana"))
        if med > 1:
            rgb = bgr_a_pil(cv2.medianBlur(pil_a_bgr(rgb), med if med % 2 else med + 1))
        bd, bsc = int(g("bilateral_d")), int(g("bilateral_sc"))
        if bd > 0 and bsc > 0:
            rgb = bgr_a_pil(cv2.bilateralFilter(pil_a_bgr(rgb), bd, bsc, bsc))

        op = OPC["morfo_op"].get()
        if op != "Ninguna":
            k = max(1, int(g("morfo_kernel")))
            forma = {"Rect": cv2.MORPH_RECT, "Elipse": cv2.MORPH_ELLIPSE,
                     "Cruz": cv2.MORPH_CROSS}[OPC["morfo_forma"].get()]
            kernel = cv2.getStructuringElement(forma, (k, k))
            gray = cv2.cvtColor(pil_a_bgr(rgb), cv2.COLOR_BGR2GRAY)
            iters = max(1, int(g("morfo_iters")))
            ops = {"Erosión": cv2.MORPH_ERODE, "Dilatación": cv2.MORPH_DILATE,
                   "Apertura": cv2.MORPH_OPEN, "Cierre": cv2.MORPH_CLOSE,
                   "Gradiente": cv2.MORPH_GRADIENT, "Top Hat": cv2.MORPH_TOPHAT,
                   "Bot Hat": cv2.MORPH_BLACKHAT}
            rgb = gris_a_pil(cv2.morphologyEx(gray, ops[op], kernel, iterations=iters))

        op = OPC["seg_op"].get()
        if op != "Ninguna":
            bgr = pil_a_bgr(rgb)
            gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
            thr = int(g("umbral"))
            if op == "Umbral simple":
                rgb = gris_a_pil(cv2.threshold(gray, thr, 255, cv2.THRESH_BINARY)[1])
            elif op == "Umbral Otsu":
                rgb = gris_a_pil(cv2.threshold(gray, 0, 255,
                                               cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1])
            elif op == "Componentes conexas":
                binaria = cv2.threshold(gray, thr, 255, cv2.THRESH_BINARY)[1]
                conn = 8 if OPC["cc_conn"].get() == "V8" else 4
                n, etiquetas = cv2.connectedComponents(binaria, connectivity=conn)
                rng = np.random.default_rng(42)
                colores = rng.integers(60, 255, size=(n, 3), dtype=np.uint8)
                colores[0] = 0
                salida = np.ascontiguousarray(colores[etiquetas])
                cv2.putText(salida, f"Componentes: {n - 1}  ({OPC['cc_conn'].get()})",
                            (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
                rgb = Image.fromarray(salida, "RGB")
            elif op == "Diferencial G-R":
                arr = np.asarray(rgb, np.int16)
                diff = np.clip(arr[..., 1] - arr[..., 0] + 128, 0, 255).astype(np.uint8)
                d = cv2.medianBlur(diff, 5).astype(np.int16) - 128
                t = int(g("diff_umbral"))
                multi = np.zeros(d.shape, np.uint8)
                multi[d < 0] = 255
                multi[(d >= 0) & (d < t // 2)] = 200
                multi[(d >= t // 2) & (d < t)] = 100
                rgb = gris_a_pil(multi)
            elif op == "Bordes Sobel":
                sx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
                sy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
                mag = cv2.normalize(np.hypot(sx, sy), None, 0, 255, cv2.NORM_MINMAX)
                rgb = gris_a_pil(mag.astype(np.uint8))
            elif op == "Bordes Canny":
                rgb = gris_a_pil(cv2.Canny(gray, thr // 2, thr))

        op = OPC["freq_op"].get()
        if op != "Ninguna":
            gray = cv2.cvtColor(pil_a_bgr(rgb), cv2.COLOR_BGR2GRAY)
            if op == "FFT (filtro ideal)":
                filas, cols = gray.shape
                dft = np.fft.fftshift(np.fft.fft2(gray))
                Y, X = np.ogrid[:filas, :cols]
                dist = np.hypot(X - cols // 2, Y - filas // 2)
                radio = g("fft_cutoff") * min(filas, cols) / 2
                mascara = ((dist <= radio) if OPC["fft_tipo"].get() == "Pasa bajas"
                           else (dist > radio))
                filtrado = np.abs(np.fft.ifft2(np.fft.ifftshift(dft * mascara)))
                rgb = gris_a_pil(np.clip(filtrado, 0, 255).astype(np.uint8))
            elif op == "Espectro FFT":
                dft = np.fft.fftshift(np.fft.fft2(gray))
                esp = cv2.normalize(20 * np.log(np.abs(dft) + 1), None, 0, 255,
                                    cv2.NORM_MINMAX)
                rgb = gris_a_pil(esp.astype(np.uint8))
            elif op == "DCT (bloques 8×8)":
                q = g("dct_q")
                img_f = gray.astype(np.float32)
                h, w = img_f.shape
                resultado = img_f.copy()
                for i in range(0, h - 7, 8):
                    for j in range(0, w - 7, 8):
                        bloque = cv2.dct(img_f[i:i + 8, j:j + 8])
                        resultado[i:i + 8, j:j + 8] = cv2.idct(np.round(bloque / q) * q)
                resultado = np.clip(resultado, 0, 255).astype(np.uint8)
                mse = np.mean((gray.astype(np.float64) - resultado) ** 2)
                psnr = 20 * np.log10(255.0 / np.sqrt(mse)) if mse > 0 else float("inf")
                salida = cv2.cvtColor(resultado, cv2.COLOR_GRAY2RGB)
                cv2.putText(salida, f"PSNR: {psnr:.1f} dB", (8, 22),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
                rgb = Image.fromarray(salida, "RGB")

        rgba = Image.merge("RGBA", (*rgb.split(), alfa))
        ang = g("rotacion")
        if ang != 0:
            rgba = rgba.rotate(ang, expand=True, resample=Image.BICUBIC)
        esc = g("escala")
        if esc != 1.0:
            w, h = rgba.size
            rgba = rgba.resize((max(1, int(w * esc)), max(1, int(h * esc))), Image.LANCZOS)
        tx, ty = int(g("traslado_x")), int(g("traslado_y"))
        if tx or ty:
            arr = np.asarray(rgba)
            M = np.float32([[1, 0, tx], [0, 1, ty]])
            arr = cv2.warpAffine(arr, M, (arr.shape[1], arr.shape[0]),
                                 borderValue=(0, 0, 0, 0))
            rgba = Image.fromarray(arr, "RGBA")

        arr = np.asarray(rgba, np.float32).copy()
        vin = g("vineta")
        if vin > 0:
            h, w = arr.shape[:2]
            Y, X = np.ogrid[:h, :w]
            dist = np.sqrt(((X - w / 2) / (w / 2)) ** 2 + ((Y - h / 2) / (h / 2)) ** 2)
            arr[..., :3] *= np.clip(1 - dist * vin, 0, 1)[..., None]
        arr[..., 3] *= g("opacidad")
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

    def aplicar():
        estado["after"] = None
        if estado["original"] is None:
            return
        t0 = time.perf_counter()
        try:
            estado["actual"] = procesar(estado["original"])
        except Exception as e:
            set_estado(f"Error al procesar: {e}", T.WARN)
            return
        ms = (time.perf_counter() - t0) * 1000
        redibujar()
        w, h = estado["actual"].size
        set_estado(f"{estado['nombre']}  ·  {w}×{h} px  ·  procesado en {ms:.0f} ms")

    def programar(*_):
        if estado["after"]:
            root_frame.after_cancel(estado["after"])
        estado["after"] = root_frame.after(60, aplicar)

    def resultado_al_dia():
        if estado["after"]:
            root_frame.after_cancel(estado["after"])
            aplicar()
        return estado["actual"]

    def redibujar(*_):
        img = estado["original"] if v_vista.get() == "original" else estado["actual"]
        if img is not None:
            T.dibujar_en_lienzo(lienzo, img)

    def get_image():
        return resultado_al_dia()

    def set_image(pil_img):
        cargar(pil_img, "(recibida de otro visualizador)", reiniciar=False)

    def cargar(pil_img, nombre, reiniciar=True):
        estado["original"] = pil_img.convert("RGBA")
        estado["nombre"] = nombre
        archivo_lbl.configure(text=nombre)
        if reiniciar:
            reset_all()
        if estado["after"]:
            root_frame.after_cancel(estado["after"])
        aplicar()

    def open_image():
        ruta = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp *.webp *.tif *.tiff"),
                       ("Todos", "*.*")])
        if not ruta:
            return
        try:
            cargar(Image.open(ruta), os.path.basename(ruta))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la imagen:\n{e}")

    def save_image():
        img = resultado_al_dia()
        if img is None:
            messagebox.showinfo("Sin imagen", "Primero carga una imagen.")
            return
        ruta = filedialog.asksaveasfilename(
            defaultextension=".png", initialfile="resultado.png",
            filetypes=[("PNG (conserva transparencia)", "*.png"),
                       ("JPEG", "*.jpg"), ("BMP", "*.bmp")])
        if not ruta:
            return
        if ruta.lower().endswith(".png"):
            img.save(ruta)
        else:
            fondo = Image.new("RGBA", img.size, (0, 0, 0, 255))
            Image.alpha_composite(fondo, img).convert("RGB").save(ruta)
        set_estado(f"Imagen guardada en {ruta}", T.OK)

    def enviar(nombre_destino):
        img = resultado_al_dia()
        if img is None:
            messagebox.showinfo("Sin resultado", "Carga una imagen primero.")
            return
        destino = next((c for c in conectores if c["nombre"] == nombre_destino), None)
        if destino:
            destino["api"]["set_image"](img.copy())
            mostrar = destino.get("mostrar")
            if callable(mostrar):
                mostrar()
            set_estado(f"Resultado enviado a «{nombre_destino}»", T.OK)

    def reset_all():
        for k, var in V.items():
            var.set(DEFAULTS[k])
        for k, var in OPC.items():
            var.set(OPC_INICIAL[k])
        programar()

    # ── Interfaz ─────────────────────────────────────────────────────────────
    der = T.encabezado(root_frame, "PDI Visualizador",
                       "Luz · color · filtros · geometría · morfología · segmentación · frecuencia"
                       "   ·   ESCOM IPN", ACENTO)
    ttk.Button(der, text="⊕  Abrir imagen", style=f"{PREFIJO}.Primario.TButton",
               command=open_image).pack(side="right", padx=4)
    ttk.Button(der, text="↓  Guardar", style=f"{PREFIJO}.Secundario.TButton",
               command=save_image).pack(side="right", padx=4)
    ttk.Button(der, text="↺  Reset", style=f"{PREFIJO}.Secundario.TButton",
               command=reset_all).pack(side="right", padx=4)
    archivo_lbl = tk.Label(der, text="Sin imagen", bg=T.SURFACE, fg=T.MUTED,
                           font=(T.FUENTE, 8, "italic"))
    archivo_lbl.pack(side="right", padx=10)

    T.barra_conexion(root_frame, conectores, ACENTO, PREFIJO, enviar)
    set_estado = T.barra_estado(root_frame)

    body = tk.Frame(root_frame, bg=T.BG)
    body.pack(fill="both", expand=True)

    # Columna derecha: sub-pestañas con categorías
    controles_frame = tk.Frame(body, bg=T.PANEL, width=460)
    controles_frame.pack(side="right", fill="y")
    controles_frame.pack_propagate(False)
    controles = ttk.Notebook(controles_frame, style="App.TNotebook")
    controles.pack(fill="both", expand=True)
    tk.Frame(body, bg=T.BORDER, width=1).pack(side="right", fill="y")

    # Zona de imagen
    izquierda = tk.Frame(body, bg=T.BG)
    izquierda.pack(side="left", fill="both", expand=True, padx=14, pady=12)
    barra_vista = tk.Frame(izquierda, bg=T.BG)
    barra_vista.pack(fill="x")
    T.selector_segmentado(barra_vista, [("resultado", "Resultado"), ("original", "Original")],
                          v_vista, ACENTO, redibujar).pack(side="left")
    tk.Label(barra_vista, text="Compara el resultado con la imagen original",
             bg=T.BG, fg=T.MUTED, font=(T.FUENTE, 8)).pack(side="left", padx=12)
    lienzo = T.lienzo_imagen(izquierda)
    lienzo.pack(fill="both", expand=True, pady=(10, 0))
    lienzo.bind("<Configure>", redibujar, add="+")

    paneles = {}
    def nuevo_panel(clave, titulo):
        exterior, interior = T.panel_con_scroll(controles)
        controles.add(exterior, text=f" {titulo} ")
        paneles[clave] = exterior
        return interior

    S = lambda p, txt, k, lo, hi, fmt=".2f": T.tarjeta_slider(p, txt, V[k], lo, hi, ACENTO, programar, fmt)
    Sd = lambda p, txt, k, lo, hi: S(p, txt, k, lo, hi, "d")
    C = lambda p, txt, k, ops: T.tarjeta_combo(p, txt, OPC[k], ops, programar)
    R = lambda p, txt, k, ops: T.tarjeta_radio(p, txt, OPC[k], ops, programar, ACENTO)
    H = lambda p, txt: T.seccion(p, txt, ACENTO)

    p = nuevo_panel("luz", "Luz")
    H(p, "ILUMINACIÓN")
    S(p, "Brillo", "brillo", 0.0, 3.0); S(p, "Contraste", "contraste", 0.0, 3.0)
    S(p, "Exposición (EV)", "exposicion", -2.0, 2.0); S(p, "Gamma", "gamma", 0.1, 3.0)

    p = nuevo_panel("color", "Color")
    H(p, "COLOR")
    S(p, "Saturación", "saturacion", 0.0, 3.0); S(p, "Temperatura", "temperatura", -100, 100, ".0f")
    H(p, "PSEUDOCOLOR")
    C(p, "Mapa de color", "pseudocolor",
      ["Ninguno", "JET", "HOT", "OCEAN", "BONE", "COOL", "Chochua"])
    tk.Label(p, text="Tip: aplica JET y envía el resultado a «Niveles de color» "
                     "para medir el área y el porcentaje de cada clase.",
             bg=T.PANEL, fg=T.MUTED, font=(T.FUENTE, 8), wraplength=300,
             justify="left").pack(anchor="w", padx=14, pady=6)

    p = nuevo_panel("detalle", "Detalle")
    H(p, "NITIDEZ"); S(p, "Nitidez", "nitidez", 0.0, 5.0)
    H(p, "FILTROS PASO BAJO")
    S(p, "Gaussiano (radio)", "gauss_blur", 0.0, 15.0); Sd(p, "Mediana (kernel)", "mediana", 1, 21)
    H(p, "FILTRO BILATERAL  (0 = apagado)")
    Sd(p, "Diámetro", "bilateral_d", 0, 25); Sd(p, "Sigma de color", "bilateral_sc", 0, 200)

    p = nuevo_panel("geo", "Geom.")
    H(p, "TRANSFORMACIONES")
    S(p, "Rotación (°)", "rotacion", -180, 180, ".1f"); S(p, "Escala", "escala", 0.1, 3.0)
    Sd(p, "Traslación X (px)", "traslado_x", -400, 400)
    Sd(p, "Traslación Y (px)", "traslado_y", -400, 400)
    H(p, "EFECTOS")
    S(p, "Viñeta", "vineta", 0.0, 1.5); S(p, "Opacidad", "opacidad", 0.0, 1.0)

    p = nuevo_panel("morfo", "Morfo.")
    H(p, "OPERACIÓN")
    C(p, "Operación morfológica", "morfo_op",
      ["Ninguna", "Erosión", "Dilatación", "Apertura", "Cierre",
       "Gradiente", "Top Hat", "Bot Hat"])
    H(p, "ELEMENTO ESTRUCTURANTE")
    R(p, "Forma del kernel", "morfo_forma", ["Rect", "Elipse", "Cruz"])
    Sd(p, "Tamaño del kernel", "morfo_kernel", 1, 31)
    Sd(p, "Iteraciones", "morfo_iters", 1, 10)

    p = nuevo_panel("seg", "Seg.")
    H(p, "MÉTODO")
    C(p, "Segmentación", "seg_op",
      ["Ninguna", "Umbral simple", "Umbral Otsu", "Componentes conexas",
       "Diferencial G-R", "Bordes Sobel", "Bordes Canny"])
    H(p, "PARÁMETROS")
    Sd(p, "Umbral (0–255)", "umbral", 0, 255)
    R(p, "Conectividad (componentes)", "cc_conn", ["V4", "V8"])
    Sd(p, "Umbral diferencial G-R", "diff_umbral", 0, 80)

    p = nuevo_panel("freq", "Frec.")
    H(p, "OPERACIÓN")
    C(p, "Dominio de la frecuencia", "freq_op",
      ["Ninguna", "FFT (filtro ideal)", "Espectro FFT", "DCT (bloques 8×8)"])
    H(p, "FFT · FILTRO IDEAL")
    R(p, "Tipo", "fft_tipo", ["Pasa bajas", "Pasa altas"])
    S(p, "Radio de corte (normalizado)", "fft_cutoff", 0.01, 0.99)
    H(p, "DCT · COMPRESIÓN")
    S(p, "Cuantización (q)", "dct_q", 0.05, 5.0)

    for var in OPC.values():
        var.trace_add("write", programar)

    for k, var in V.items():
        var.set(DEFAULTS[k])
    if estado["after"]:
        root_frame.after_cancel(estado["after"])
        estado["after"] = None

    return {
        "nombre": NOMBRE,
        "frame": root_frame,
        "get_image": get_image,
        "set_image": set_image,
    }