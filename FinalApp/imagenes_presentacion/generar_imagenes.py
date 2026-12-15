"""Genera capas de imágenes (una por diapositiva) con resultados reales del proyecto
y las superpone a la presentación PDF."""
import os, sys
import numpy as np
import cv2
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from pypdf import PdfReader, PdfWriter

PROY = "/Users/sebastian/Desktop/Practicas Uni/Pdi/Final_v2/Final"
sys.path.insert(0, PROY)
import niveles_color as N

PDF_IN = os.path.join(PROY, "Detección de Impactos del Cambio Climático mediante PDI.pdf")
PDF_OUT = os.path.join(PROY, "Detección de Impactos del Cambio Climático mediante PDI (con imágenes).pdf")
OUT_IMG = os.path.join(PROY, "imagenes_presentacion")
TMP = "/private/tmp/claude-501/s/937587748905/scratchpad/pres/capas"
os.makedirs(OUT_IMG, exist_ok=True); os.makedirs(TMP, exist_ok=True)

# ── Estilo de la presentación ────────────────────────────────────────────────
OSCURO, CARD_OSC, BORDE_OSC = "#0e3b30", "#14503f", "#196251"
CLARO, BORDE_CLARO = "#f3f7f5", "#e1eae6"
ACENTO = "#00c49a"
TXT_CLARO, SUB_CLARO = "#0d3a2f", "#4d6e64"
TXT_OSC, SUB_OSC = "#ffffff", "#a8d5c7"
plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
W, H = 960, 540

# ── Datos reales ─────────────────────────────────────────────────────────────
ANIOS = list(range(2021, 2026))
NOMBRES = "TWI, TWI, TVI, TVI, TVI, IST, IST".split(", ")
CLASES = {"TWI": [0, 1], "TVI": [2, 3, 4], "IST": [5, 6]}
T_MIN, T_MAX, RES_M = 15, 45, 1000          # MODIS: 1 km/píxel, escala 15–45 °C

rgb, res = {}, {}
for a in ANIOS:
    im = Image.open(os.path.join(PROY, f"Temperatura_Golfo_{a}.png")).convert("RGBA")
    rgb[a] = np.asarray(Image.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, 255)), im).convert("RGB"))
    r = N.analizar(rgb[a], 7, 40, 60, "3×3", NOMBRES)
    N.agregar_hectareas(r, "resolucion", RES_M)
    res[a] = r
lista = [{"nombre": str(a), "res": res[a]} for a in ANIOS]
analisis = N.analisis_temperatura(lista, T_MIN, T_MAX)
seg = {a: N.imagen_segmentada(res[a]) for a in ANIOS}
COL_CLASE = {c: "#%02x%02x%02x" % res[2025]["niveles"][ix[len(ix) // 2]]["color"] for c, ix in CLASES.items()}


def temp_continua(img):
    """Temperatura por píxel a partir del tono (misma escala que niveles_color)."""
    img = cv2.medianBlur(img, 3)
    hsv = cv2.cvtColor(img.astype(np.float32) / 255, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1] * 255, hsv[..., 2] * 255
    pos = np.clip(np.where(h > 300, 1.0, (240 - h) / 240), 0, 1)
    t = T_MIN + pos * (T_MAX - T_MIN)
    t[(v < 40) | (s < 60)] = np.nan
    return t


def resaltar_clase(img, r, idxs, atenuar=0.28):
    m = np.isin(r["etiquetas"], idxs)
    out = (img.astype(np.float32) * atenuar).astype(np.uint8)
    out[m] = img[m]
    cont, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cont = [c for c in cont if cv2.contourArea(c) > 30]
    cv2.drawContours(out, cont, -1, (255, 255, 255), 2)
    return out, 100 * m.sum() / r["px_datos"]


def recorte(arr, aspecto, cy=0.5, cx=0.5, zoom=1.0):
    """Recorta arr a la relación ancho/alto 'aspecto' centrado en (cy, cx)."""
    h, w = arr.shape[:2]
    if w / h > aspecto:
        ch, cw = h, int(h * aspecto)
    else:
        cw, ch = w, int(w / aspecto)
    ch, cw = int(ch / zoom), int(cw / zoom)
    y0 = int(np.clip(cy * h - ch / 2, 0, h - ch)); x0 = int(np.clip(cx * w - cw / 2, 0, w - cw))
    return arr[y0:y0 + ch, x0:x0 + cw]


# ── Utilidades de dibujo (coordenadas en puntos, origen arriba-izquierda) ───
def lienzo():
    fig = plt.figure(figsize=(W / 72, H / 72), dpi=72)
    fig.patch.set_alpha(0)
    return fig


def ejes(fig, x, y, w, h):
    ax = fig.add_axes([x / W, 1 - (y + h) / H, w / W, h / H])
    ax.set_axis_off()
    return ax


def imagen(fig, x, y, w, h, arr, borde=None, radio=0.035, cmap=None, vmin=None, vmax=None, **kw):
    ax = ejes(fig, x, y, w, h)
    im = ax.imshow(arr, aspect="auto", interpolation=kw.get("interp", "antialiased"),
                   cmap=cmap, vmin=vmin, vmax=vmax, extent=(0, 1, 0, 1))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    caja = FancyBboxPatch((0, 0), 1, 1, boxstyle=f"round,pad=0,rounding_size={radio}",
                          transform=ax.transAxes, facecolor="none",
                          edgecolor=borde or "none", linewidth=1.2 if borde else 0)
    ax.add_patch(caja)
    im.set_clip_path(caja)
    return ax


def texto(fig, x, y, s, color, size=8.5, peso="normal", ha="left", va="top", **kw):
    fig.text(x / W, 1 - y / H, s, color=color, fontsize=size, fontweight=peso, ha=ha, va=va, **kw)


def etiqueta(fig, x, y, s, oscuro=False):
    """Pastilla de etiqueta sobre una imagen."""
    fig.text(x / W, 1 - y / H, s, fontsize=7.5, fontweight="bold", color="white", ha="left", va="top",
             bbox=dict(boxstyle="round,pad=0.28,rounding_size=0.5", fc="#0e3b30cc", ec="none"))


def guardar(fig, n):
    fig.savefig(f"{TMP}/capa{n}.pdf", transparent=True)
    fig.savefig(f"{OUT_IMG}/diapositiva_{n}.png", dpi=200, transparent=True)
    plt.close(fig)


def barra_escala(ax, vertical=True, n=None):
    pos = np.linspace(0, 1, 256)
    cols = np.array([N.color_de_tono(240 - p * 240) for p in pos]) / 255
    if n:
        cols = np.array([N.color_de_tono(240 - ((np.minimum((p * n).astype(int), n - 1) + 0.5) / n) * 240) for p in pos]) / 255
    arr = cols[::-1, None, :] if vertical else cols[None, :, :]
    ax.imshow(arr, aspect="auto", extent=(0, 1, 0, 1))


# ═════════════════════════════════════════════════════════════════════════════
# 1 · Portada: autores + tira de los cinco mapas
AUTORES = ["Cortés Áviles Yoshua · Humánez Urrego Carolina",
           "Jara Hernández Carlos Sebastián · Martínez Castillo Dylan",
           "Sánchez Martínez Emiliano"]
PROFESORA = "Dra. María Elena Cruz Meza · CDMX · Junio 2026"
BASE_AUTORES = [383, 404, 425]      # línea base (pt desde arriba)
BASE_PROFESORA = 458
fig = lienzo()
# Tapar los nombres originales (están dentro de la imagen de la diapositiva)
fig.add_artist(Rectangle((60 / W, 1 - 434 / H), 420 / W, 70 / H, transform=fig.transFigure,
                         facecolor=OSCURO, edgecolor="none"))
for linea, yb in zip(AUTORES, BASE_AUTORES):
    texto(fig, 64, yb, linea, "#f3f7f5", 15, va="baseline")
texto(fig, 64, BASE_PROFESORA, PROFESORA, "#9fc9bc", 14, va="baseline")
x0, y0, w, h, g = 488, 362, 76, 93, 9.5
for i, a in enumerate(ANIOS):
    x = x0 + i * (w + g)
    imagen(fig, x, y0, w, h, rgb[a], borde="#2a7a64", radio=0.06)
    texto(fig, x + w / 2, y0 + h + 6, str(a), SUB_OSC, 8, "bold", ha="center")
texto(fig, x0, y0 - 16, "Temperatura superficial MODIS · 2021 – 2025", SUB_OSC, 8, "bold")
guardar(fig, 1)

# 2 · Problema: 2021 vs 2025 y diferencia calculada
fig = lienzo()
y0, h = 362, 150
w = int(h * 900 / 1100)
t21, t25 = temp_continua(rgb[2021]), temp_continua(rgb[2025])
dif = cv2.GaussianBlur(np.nan_to_num(t25 - t21, nan=0), (0, 0), 2)
dif[np.isnan(t21) | np.isnan(t25)] = np.nan
cmap = plt.get_cmap("RdBu_r").copy(); cmap.set_bad("#1b2a26")
cols = [(64, 331), (347, 615), (630, 897)]
cx1 = (cols[0][0] + cols[1][1]) / 2
imagen(fig, cx1 - w - 30, y0, w, h, rgb[2021], radio=0.04)
imagen(fig, cx1 + 30, y0, w, h, rgb[2025], radio=0.04)
etiqueta(fig, cx1 - w - 25, y0 + 5, "2021"); etiqueta(fig, cx1 + 35, y0 + 5, "2025")
texto(fig, cx1, y0 + h / 2, "→", TXT_CLARO, 22, "bold", ha="center", va="center")
texto(fig, cx1, y0 + h / 2 + 22, "a simple vista\ncasi iguales", SUB_CLARO, 7.5, ha="center", va="center",
      style="italic")
xc = cols[2][0] + 10
ax = imagen(fig, xc, y0, w, h, dif, cmap=cmap, vmin=-8, vmax=8, radio=0.04)
etiqueta(fig, xc + 5, y0 + 5, "Diferencia PDI")
cb = ejes(fig, xc + w + 10, y0 + 8, 8, h - 16)
cb.imshow(plt.get_cmap("RdBu_r")(np.linspace(1, 0, 256))[:, None, :3], aspect="auto", extent=(0, 1, 0, 1))
for v, yy in ((8, 0), (0, 0.5), (-8, 1)):
    texto(fig, xc + w + 22, y0 + 8 + yy * (h - 16), f"{v:+d} °C" if v else "0 °C", SUB_CLARO, 7, va="center")
texto(fig, xc + w + 10, y0 + h + 2, "", SUB_CLARO)
guardar(fig, 2)

# 3 · Solución: un resultado por paso
fig = lienzo()
cols4 = [(64, 261), (276, 473), (488, 685), (700, 897)]
y0, h = 404, 106
asp = 197 / h
gris = cv2.cvtColor(rgb[2025], cv2.COLOR_RGB2GRAY)
sx = cv2.Sobel(gris, cv2.CV_64F, 1, 0, ksize=3); sy = cv2.Sobel(gris, cv2.CV_64F, 0, 1, ksize=3)
mag = np.hypot(sx, sy); sobel = np.clip(mag / np.percentile(mag, 99) * 255, 0, 255).astype(np.uint8)
paneles = [(recorte(rgb[2025], asp, 0.3, 0.6), None, "Mapa MODIS"),
           (recorte(sobel, asp, 0.3, 0.6), "gray", "Bordes Sobel"),
           (recorte(seg[2025], asp, 0.3, 0.6), None, "7 niveles")]
for (x1, x2), (arr, cm, lab) in zip(cols4[:3], paneles):
    imagen(fig, x1, y0, x2 - x1, h, arr, cmap=cm, borde=BORDE_CLARO)
    etiqueta(fig, x1 + 6, y0 + 6, lab)
ax = ejes(fig, cols4[3][0] + 30, y0 + 14, 197 - 32, h - 26)
ax.set_axis_on()
tm = [f["t_media"] for f in analisis["filas"]]
ax.plot(ANIOS, tm, color="#e8590c", lw=2.2, marker="o", ms=4.5, mfc="white", mew=1.5)
ax.fill_between(ANIOS, min(tm) - 0.3, tm, color="#e8590c", alpha=0.12)
for s in ("top", "right"): ax.spines[s].set_visible(False)
for s in ("left", "bottom"): ax.spines[s].set_color(BORDE_CLARO)
ax.set_facecolor("white"); ax.tick_params(labelsize=6.5, colors=SUB_CLARO, length=0)
ax.set_xticks(ANIOS); ax.set_xticklabels([f"{a % 100:02d}" for a in ANIOS]); ax.set_ylim(min(tm) - 0.3, max(tm) + 0.5)
texto(fig, cols4[3][0] + 4, y0, "T media estimada (°C)", TXT_CLARO, 7.5, "bold")
ax.grid(axis="y", color=BORDE_CLARO, lw=0.6)
guardar(fig, 3)

# 4 · Adquisición: serie 2021–2025 + barra de escala
fig = lienzo()
y0, h = 362, 140
w = int(h * 900 / 1100); g = 14
x0 = 64
for i, a in enumerate(ANIOS):
    x = x0 + i * (w + g)
    imagen(fig, x, y0, w, h, rgb[a], borde=BORDE_OSC, radio=0.04)
    texto(fig, x + w / 2, y0 + h + 6, str(a), SUB_OSC, 8.5, "bold", ha="center")
xb = x0 + 5 * (w + g) + 14
cb = ejes(fig, xb, y0 + 4, 12, h - 8); barra_escala(cb)
for k in range(7):
    t = T_MIN + k * 5
    texto(fig, xb + 18, y0 + 4 + (1 - k / 6) * (h - 8), f"{t} °C", SUB_OSC, 7.5, va="center")
texto(fig, xb + 70, y0 + 6, "Mapas exportados de\nGoogle Earth Engine\n(MOD11A1)\n\n"
      "Negro = mar / sin dato\nAzul → rojo = 15 → 45 °C", SUB_OSC, 8, linespacing=1.45)
guardar(fig, 4)

# 5 · Marco teórico: cada clase resaltada + comparación de filtros
fig = lienzo()
y0, h = 336, 176
w = 197
for (x1, _), (clase, idxs) in zip(cols4[:3], CLASES.items()):
    arr, pct = resaltar_clase(rgb[2025], res[2025], idxs)
    imagen(fig, x1, y0, w, h, recorte(arr, w / h, 0.42, 0.5), borde=BORDE_CLARO)
    etiqueta(fig, x1 + 6, y0 + 6, f"{clase} · {pct:.1f} % (2025)")
zoom = recorte(rgb[2025], 1.0, 0.18, 0.72, zoom=7)
ruido = np.clip(zoom.astype(np.int16) + np.random.default_rng(1).normal(0, 40, zoom.shape), 0, 255).astype(np.uint8)
sp = np.random.default_rng(2).random(ruido.shape[:2]); ruido[sp < 0.04] = 0; ruido[sp > 0.96] = 255
ruido = cv2.resize(ruido, None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
filtros = [("Con ruido", ruido), ("Gaussiano", cv2.GaussianBlur(ruido, (0, 0), 4)),
           ("Mediana", cv2.medianBlur(ruido, 11)), ("Bilateral", cv2.bilateralFilter(ruido, 15, 90, 90))]
x1 = cols4[3][0]; gw, gh = (w - 6) / 2, (h - 6) / 2
for k, (lab, arr) in enumerate(filtros):
    xx, yy = x1 + (k % 2) * (gw + 6), y0 + (k // 2) * (gh + 6)
    imagen(fig, xx, yy, gw, gh, arr, radio=0.06)
    etiqueta(fig, xx + 4, yy + 4, lab)
guardar(fig, 5)

# 6 · El programa: salida de cada pestaña
fig = lienzo()
cols3 = [(64, 331), (347, 615), (630, 897)]
y0, h = 318, 196
# PDI: cuatro operaciones del visualizador
x1, x2 = cols3[0]; gw, gh = (x2 - x1 - 6) / 2, (h - 6) / 2
otsu = cv2.threshold(gris, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
morf = cv2.morphologyEx(otsu, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
esp = cv2.normalize(20 * np.log(np.abs(np.fft.fftshift(np.fft.fft2(gris))) + 1), None, 0, 255, cv2.NORM_MINMAX)
pdi = [("Sobel", sobel, "gray"), ("Otsu + apertura", morf, "gray"), ("Espectro FFT", esp, "gray"),
       ("Pseudocolor HOT", cv2.cvtColor(cv2.applyColorMap(gris, cv2.COLORMAP_HOT), cv2.COLOR_BGR2RGB), None)]
for k, (lab, arr, cm) in enumerate(pdi):
    xx, yy = x1 + (k % 2) * (gw + 6), y0 + (k // 2) * (gh + 6)
    imagen(fig, xx, yy, gw, gh, recorte(arr, gw / gh, 0.35, 0.55), cmap=cm, radio=0.05)
    etiqueta(fig, xx + 4, yy + 4, lab)
# Niveles: imagen segmentada + distribución
x1, x2 = cols3[1]
wi = 118
imagen(fig, x1, y0, wi, h, recorte(seg[2025], wi / h, 0.45, 0.5), radio=0.05)
etiqueta(fig, x1 + 4, y0 + 4, "Segmentada")
ax = ejes(fig, x1 + wi + 8, y0 + 14, x2 - x1 - wi - 8, h - 14)
nv = res[2025]["niveles"]
ax.barh(range(7)[::-1], [n["pct_datos"] for n in nv], color=["#%02x%02x%02x" % n["color"] for n in nv], height=0.72)
for k, n in enumerate(nv):
    ax.text(n["pct_datos"] + 1, 6 - k, f"{n['pct_datos']:.0f}%", va="center", fontsize=6.5, color=TXT_OSC)
    ax.text(-1, 6 - k, f"{n['numero']}·{n['nombre']}", va="center", ha="right", fontsize=6, color=SUB_OSC)
ax.set_xlim(-16, 55)
texto(fig, x1 + wi + 8, y0, "% del área con datos · 2025", SUB_OSC, 7, "bold")
# Comparación: evolución por clase
x1, x2 = cols3[2]
ax = ejes(fig, x1 + 26, y0 + 18, x2 - x1 - 34, h - 36); ax.set_axis_on()
for c, idxs in CLASES.items():
    v = [sum(res[a]["niveles"][i]["pct_datos"] for i in idxs) for a in ANIOS]
    ax.plot(ANIOS, v, color=COL_CLASE[c], lw=2.2, marker="o", ms=4, mec="white", mew=0.8, label=c)
    ax.text(2025.15, v[-1], f"{v[-1]:.0f}%", color=COL_CLASE[c], fontsize=7, va="center", fontweight="bold")
ax.set_facecolor(CARD_OSC); ax.set_xticks(ANIOS); ax.set_xlim(2020.7, 2025.6); ax.set_ylim(0, 85)
ax.tick_params(labelsize=6.5, colors=SUB_OSC, length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.grid(axis="y", color=BORDE_OSC, lw=0.6)
ax.legend(loc="upper left", bbox_to_anchor=(0, 1.16), ncol=3, frameon=False, fontsize=7, labelcolor=TXT_OSC,
          handlelength=1.2, columnspacing=1)
guardar(fig, 6)

# 7 · Segmentación paso a paso
fig = lienzo()
y0, h = 384, 128
w = 197; asp = w / h
# 1 escala térmica
imagen(fig, cols4[0][0], y0, w - 18, h, recorte(rgb[2025], (w - 18) / h, 0.3, 0.6), borde=BORDE_CLARO)
cb = ejes(fig, cols4[0][0] + w - 12, y0, 10, h); barra_escala(cb)
texto(fig, cols4[0][1] + 1, y0 - 2, "45°", SUB_CLARO, 6.5, ha="left"); texto(fig, cols4[0][1] + 1, y0 + h - 8, "15°", SUB_CLARO, 6.5)
# 2 clases
clase_img = np.zeros_like(seg[2025]); et = res[2025]["etiquetas"]
clase_img[:] = N.COLOR_FONDO
for c, idxs in CLASES.items():
    clase_img[np.isin(et, idxs)] = tuple(int(COL_CLASE[c][i:i + 2], 16) for i in (1, 3, 5))
clase_img[et == N.SIN_COLOR] = N.COLOR_SIN_COLOR
imagen(fig, cols4[1][0], y0, w, h, recorte(clase_img, asp, 0.3, 0.6), borde=BORDE_CLARO)
for k, c in enumerate(CLASES):
    etiqueta(fig, cols4[1][0] + 6 + k * 40, y0 + 6, c)
# 3 fondo y sin dato
mask = np.full(seg[2025].shape, (24, 30, 38), np.uint8)
mask[et >= 0] = (0, 196, 154); mask[et == N.SIN_COLOR] = (200, 205, 210)
imagen(fig, cols4[2][0], y0, w, h, recorte(mask, asp, 0.45, 0.5), borde=BORDE_CLARO)
r = res[2025]
etiqueta(fig, cols4[2][0] + 6, y0 + 6, f"Datos {100 * r['px_datos'] / r['total']:.0f}%")
etiqueta(fig, cols4[2][0] + 6, y0 + h - 20, f"Fondo {100 * r['px_fondo'] / r['total']:.0f}%")
# 4 área y %
ax = ejes(fig, cols4[3][0] + 30, y0 + 4, w - 30, h - 8)
vals = [sum(r["niveles"][i]["pct_datos"] for i in ix) for ix in CLASES.values()]
has = [sum(r["niveles"][i]["ha"] for i in ix) for ix in CLASES.values()]
ax.barh([2, 1, 0], vals, color=[COL_CLASE[c] for c in CLASES], height=0.62)
for k, (c, v, hh) in enumerate(zip(CLASES, vals, has)):
    ax.text(-2, 2 - k, c, ha="right", va="center", fontsize=8, fontweight="bold", color=TXT_CLARO)
    ax.text(v + 2, 2 - k, f"{v:.1f} %\n{hh / 1e6:.1f} M ha", va="center", fontsize=7.5, color=SUB_CLARO)
ax.set_xlim(0, 110)
guardar(fig, 7)

# 8 · Hectáreas y temperatura
fig = lienzo()
y0, h = 322, 190
# píxeles → hectáreas: zoom a la cuadrícula de píxeles
x1, x2 = cols3[0]
pix = recorte(rgb[2025], 1.0, 0.2, 0.62, zoom=60)
ax = imagen(fig, x1, y0, 160, h - 20, pix, interp="nearest", radio=0.03)
n = pix.shape[0]
for k in range(1, n):
    ax.axhline(k / n, color="#0e3b30", lw=0.5); ax.axvline(k / pix.shape[1], color="#0e3b30", lw=0.5)
c = n // 2
ax.add_patch(Rectangle((c / pix.shape[1], c / n), 1 / pix.shape[1], 1 / n, fill=False, ec="white", lw=2))
texto(fig, x1 + 170, y0 + 30, "1 píxel", TXT_OSC, 11, "bold")
texto(fig, x1 + 170, y0 + 48, "1 km × 1 km\n= 1 000 000 m²\n= 100 ha", SUB_OSC, 8.5, linespacing=1.5)
texto(fig, x1 + 170, y0 + 112, f"Área con datos\n2025:", SUB_OSC, 8, linespacing=1.4)
texto(fig, x1 + 170, y0 + 138, f"{res[2025]['ha_datos'] / 1e6:.1f} M ha", ACENTO, 11, "bold")
# temperatura por nivel
x1, x2 = cols3[1]
ax = ejes(fig, x1 + 6, y0 + 40, x2 - x1 - 12, 34); barra_escala(ax, vertical=False, n=7)
for i in range(7):
    t = N.temperatura_nivel(i, 7, T_MIN, T_MAX)
    xx = x1 + 6 + (i + 0.5) / 7 * (x2 - x1 - 12)
    texto(fig, xx, y0 + 57, str(i + 1), "#0e3b30", 8, "bold", ha="center", va="center")
    texto(fig, xx, y0 + 82, f"{t:.1f}°", TXT_OSC, 7.5, "bold", ha="center")
    texto(fig, xx, y0 + 96, NOMBRES[i], SUB_OSC, 6.5, ha="center")
texto(fig, x1 + 6, y0 + 22, "Temperatura del punto medio de cada nivel", SUB_OSC, 7.5, "bold")
texto(fig, x1 + 6, y0 + 118, "T media 2025 =", SUB_OSC, 8)
texto(fig, x1 + 6, y0 + 134, f"{analisis['filas'][-1]['t_media']:.2f} °C", ACENTO, 13, "bold")
texto(fig, x1 + 130, y0 + 118, "T media 2021 =", SUB_OSC, 8)
texto(fig, x1 + 130, y0 + 134, f"{analisis['filas'][0]['t_media']:.2f} °C", TXT_OSC, 13, "bold")
# comparación por año
x1, x2 = cols3[2]
ax = ejes(fig, x1 + 30, y0 + 30, x2 - x1 - 36, h - 50); ax.set_axis_on()
filas = analisis["filas"]
colores = ["#%02x%02x%02x" % N.color_de_tono(240 - (f["t_media"] - T_MIN) / (T_MAX - T_MIN) * 240) for f in filas]
ax.bar(ANIOS, [f["t_media"] for f in filas], color=colores, width=0.6)
for a, f in zip(ANIOS, filas):
    ax.text(a, f["t_media"] + 0.05, f"{f['t_media']:.2f}", ha="center", va="bottom", fontsize=6.5, color=TXT_OSC)
ax.set_ylim(36, max(f['t_media'] for f in filas) + 0.45); ax.set_facecolor("none"); ax.set_xticks(ANIOS)
ax.tick_params(labelsize=6.5, colors=SUB_OSC, length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.grid(axis="y", color=BORDE_OSC, lw=0.6); ax.set_axisbelow(True)
texto(fig, x1 + 6, y0 + 2, f"Δ {analisis['dt']:+.2f} °C", "#ff8a65", 12, "bold")
texto(fig, x1 + 90, y0 + 5, f"IST {analisis['filas'][0]['pct_caliente']:.0f}% → {analisis['filas'][-1]['pct_caliente']:.0f}%",
      SUB_OSC, 8, "bold")
guardar(fig, 8)

# ── Superponer en el PDF ─────────────────────────────────────────────────────
lector = PdfReader(PDF_IN)
escritor = PdfWriter()


def hex_utf16(t):
    return "<" + t.encode("utf-16-be").hex() + ">"


def actualizar_texto_oculto(pagina):
    """La portada lleva una capa de texto invisible (para buscar/copiar): se actualiza
    con los nuevos autores en las mismas posiciones donde se dibujan."""
    import re
    from pypdf.generic import DecodedStreamObject, NameObject
    raw = pagina.get_contents().get_data().decode("latin-1")
    viejo = hex_utf16("Cortés Áviles Yoshua · Montaño Sánchez Daniela")
    assert viejo in raw, "no se encontró el texto de autores"
    # Los nombres nuevos ya van como texto real en la capa; se quita el texto oculto viejo
    raw = raw.replace(viejo + " Tj", "")
    raw = raw.replace(hex_utf16(PROFESORA) + " Tj", "")
    from pypdf.generic import ContentStream
    cs = ContentStream(None, None)
    cs.set_data(raw.encode("latin-1"))
    pagina.replace_contents(cs)


for i, pagina in enumerate(lector.pages, start=1):
    pagina = escritor.add_page(pagina)
    if i == 1:
        actualizar_texto_oculto(pagina)
    capa = f"{TMP}/capa{i}.pdf"
    if os.path.exists(capa):
        pagina.merge_page(PdfReader(capa).pages[0])
escritor.add_metadata(lector.metadata or {})
with open(PDF_OUT, "wb") as f:
    escritor.write(f)
print("OK", PDF_OUT)
