"""Genera, paso a paso, las capturas del proceso de segmentación por niveles de color.

Usa el código real del proyecto (FinalApp/niveles_color.py) con los mismos valores
por defecto que la interfaz (visualizador_niveles.py): 7 niveles, brillo mínimo 40,
saturación mínima 60, suavizado 3×3, nombres "TWI, TWI, TVI, TVI, TVI, IST, IST".
Para hectáreas y temperatura usa los mismos parámetros que la presentación
(imagenes_presentacion/generar_imagenes.py): MODIS 1 km/píxel (R = 1000 m) y escala 15–45 °C.

Ejecutar desde la raíz del repo:
    python evidencias/generar_evidencias.py
"""
import csv
import os
import sys
import time

import cv2
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(RAIZ, "FinalApp")
OUT = os.path.join(RAIZ, "evidencias", "capturas")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, APP)
import niveles_color as N  # noqa: E402

# Valores por defecto de la interfaz (visualizador_niveles.py, líneas 39-46)
N_NIVELES, BRILLO_MIN, SAT_MIN, SUAV = 7, 40, 60, "3×3"
NOMBRES = [s.strip() for s in "TWI, TWI, TVI, TVI, TVI, IST, IST".split(",")]
# Parámetros de la presentación (generar_imagenes.py)
R_METROS, T_MIN, T_MAX = 1000, 15, 45
ANIO = 2021
ANIOS = list(range(2021, 2026))

plt.rcParams.update({"figure.dpi": 110, "savefig.bbox": "tight", "font.size": 10})
bitacora = []


def log(txt=""):
    print(txt)
    bitacora.append(txt)


def guardar(nombre, arr):
    ruta = os.path.join(OUT, nombre)
    Image.fromarray(arr).save(ruta)
    return ruta


def figura(nombre, fig):
    fig.savefig(os.path.join(OUT, nombre))
    plt.close(fig)


def cargar(anio):
    """Igual que visualizador_niveles.py (líneas 110-112): RGBA compuesto sobre negro."""
    ruta = os.path.join(APP, f"Temperatura_Golfo_{anio}.png")
    pil = Image.open(ruta).convert("RGBA")
    negro = Image.new("RGBA", pil.size, (0, 0, 0, 255))
    return pil, np.asarray(Image.alpha_composite(negro, pil).convert("RGB"))


# ─── Paso 0 y 1: imagen original y composición alfa sobre negro ───────────────
pil, rgb = cargar(ANIO)
original = np.asarray(pil)
# Para que se vea la transparencia, se pinta un tablero bajo el RGBA original
tablero = ((np.indices(original.shape[:2]).sum(0) // 16) % 2 * 80 + 150).astype(np.uint8)
alfa = original[..., 3:4].astype(np.float32) / 255
vista_alfa = (original[..., :3] * alfa + tablero[..., None] * (1 - alfa)).astype(np.uint8)
guardar("00_original_rgba.png", vista_alfa)
guardar("01_compuesta_sobre_negro.png", rgb)
log(f"Imagen: Temperatura_Golfo_{ANIO}.png · {rgb.shape[1]}×{rgb.shape[0]} px · "
    f"píxeles con alfa < 255: {(original[..., 3] < 255).mean() * 100:.2f} %")

# ─── Paso 2: filtro de mediana 3×3 ────────────────────────────────────────────
k = N.SUAVIZADOS[SUAV]
filtrada = cv2.medianBlur(rgb, k)
guardar("02_mediana_3x3.png", filtrada)
# Acercamiento a una frontera entre colores para notar el efecto
y0, x0, t = 560, 300, 120
zoom_a = cv2.resize(rgb[y0:y0 + t, x0:x0 + t], (360, 360), interpolation=cv2.INTER_NEAREST)
zoom_b = cv2.resize(filtrada[y0:y0 + t, x0:x0 + t], (360, 360), interpolation=cv2.INTER_NEAREST)
fig, ax = plt.subplots(1, 2, figsize=(8, 4.2))
ax[0].imshow(zoom_a); ax[0].set_title("Antes (acercamiento ×3)")
ax[1].imshow(zoom_b); ax[1].set_title("Después de la mediana 3×3")
for a in ax: a.axis("off")
figura("02b_mediana_acercamiento.png", fig)
cambiados = (np.any(rgb != filtrada, axis=-1)).mean() * 100
log(f"Mediana {k}×{k}: cambió el color de {cambiados:.2f} % de los píxeles")

# ─── Paso 3: conversión a HSV (float32 → H en [0,360)) ────────────────────────
hsv = cv2.cvtColor(filtrada.astype(np.float32) / 255.0, cv2.COLOR_RGB2HSV)
h, s, v = hsv[..., 0], hsv[..., 1] * 255, hsv[..., 2] * 255
fig, ax = plt.subplots(1, 3, figsize=(14, 5.6))
for a, canal, titulo, cmap, vmax in ((ax[0], h, "H · tono (0–360°)", "hsv", 360),
                                     (ax[1], s, "S · saturación (0–255)", "gray", 255),
                                     (ax[2], v, "V · brillo = max(R,G,B) (0–255)", "gray", 255)):
    im = a.imshow(canal, cmap=cmap, vmin=0, vmax=vmax); a.set_title(titulo); a.axis("off")
    fig.colorbar(im, ax=a, fraction=0.046, pad=0.02)
figura("03_canales_hsv.png", fig)

# ─── Paso 4: posición normalizada en la escala azul→rojo ──────────────────────
pos = (N.TONO_INICIO - h) / (N.TONO_INICIO - N.TONO_FIN)
pos = np.where(h > 300, 1.0, pos)
pos = np.clip(pos, 0.0, 1.0)
fig, ax = plt.subplots(figsize=(6.5, 7.2))
im = ax.imshow(pos, cmap="jet", vmin=0, vmax=1); ax.axis("off")
ax.set_title("pos = (240° − H) / 240°  ·  0 = azul, 1 = rojo")
fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
figura("04_posicion_en_escala.png", fig)

# ─── Paso 5: cuantización uniforme en N niveles (sin máscaras aún) ────────────
crudas = np.minimum((pos * N_NIVELES).astype(np.int32), N_NIVELES - 1)
colores = np.array([N.color_de_tono(N.TONO_INICIO - (i + 0.5) * 240 / N_NIVELES)
                    for i in range(N_NIVELES)], np.uint8)
guardar("05_cuantizacion_sin_mascaras.png", colores[crudas])
log(f"Sin máscaras, el negro (H=0°) cae en el nivel {crudas[v < BRILLO_MIN].max() + 1} (rojo): "
    f"{(crudas[v < BRILLO_MIN] == N_NIVELES - 1).mean() * 100:.1f} % de los píxeles oscuros")

# ─── Paso 6 y 7: máscaras de exclusión ────────────────────────────────────────
fondo = v < BRILLO_MIN
sin_color = (~fondo) & (s < SAT_MIN)
guardar("06_mascara_fondo.png", (fondo * 255).astype(np.uint8))
guardar("07_mascara_sin_color.png", (sin_color * 255).astype(np.uint8))
log(f"Fondo (V < {BRILLO_MIN}): {fondo.mean() * 100:.2f} % · "
    f"Sin color (S < {SAT_MIN}): {sin_color.mean() * 100:.3f} %")

# ─── Paso 8: resultado de niveles_color.analizar y verificación ───────────────
t0 = time.perf_counter()
res = N.analizar(rgb, N_NIVELES, BRILLO_MIN, SAT_MIN, SUAV, nombres=NOMBRES)
ms = (time.perf_counter() - t0) * 1000
N.agregar_hectareas(res, "resolucion", R_METROS)
etiquetas = crudas.copy()
etiquetas[sin_color] = N.SIN_COLOR
etiquetas[fondo] = N.FONDO
iguales = np.array_equal(etiquetas, res["etiquetas"])
log(f"analizar() tardó {ms:.1f} ms · etiquetas paso a paso == res['etiquetas']: {iguales}")
assert iguales, "Los pasos intermedios no coinciden con niveles_color.analizar()"
suma = sum(nv["pixeles"] for nv in res["niveles"]) + res["px_fondo"] + res["px_sin_color"]
log(f"Conservación del área: Σ A_i + fondo + sin color = {suma} = W·H = {res['total']}: {suma == res['total']}")

segmentada = N.imagen_segmentada(res)
guardar("08_segmentada.png", segmentada)

# ─── Paso 9: resaltar un nivel (clase caliente IST) ───────────────────────────
for i in (5, 6):
    guardar(f"09_resaltado_nivel_{i + 1}_IST.png", N.imagen_resaltada(rgb, res, i))
# Clase completa IST (niveles 6 y 7) con su contorno
m_ist = np.isin(res["etiquetas"], [5, 6])
sal = (rgb.astype(np.float32) * 0.18).astype(np.uint8); sal[m_ist] = rgb[m_ist]
cont, _ = cv2.findContours(m_ist.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
cv2.drawContours(sal, cont, -1, (255, 255, 255), 1)
guardar("09c_resaltado_clase_IST.png", sal)

# ─── Paso 10: medición (tabla, distribución y leyenda) ────────────────────────
log("")
log(f"Medición {ANIO} (R = {R_METROS} m → {res['ha_px']:.0f} ha/píxel)")
log(f"{'Nivel':<6}{'Clase':<6}{'Píxeles':>10}{'Hectáreas':>14}{'% imagen':>10}{'% datos':>10}")
for nv in res["niveles"]:
    log(f"{nv['numero']:<6}{nv['nombre']:<6}{nv['pixeles']:>10}{nv['ha']:>14,.0f}"
        f"{nv['pct_imagen']:>10.2f}{nv['pct_datos']:>10.2f}")
log(f"Área con datos: {res['px_datos']} px = {res['ha_datos']:,.0f} ha · fondo {res['px_fondo']} px · "
    f"sin color {res['px_sin_color']} px")
with open(os.path.join(OUT, "10_tabla_niveles_2021.csv"), "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(N.filas_csv(res))

fig, ax = plt.subplots(figsize=(8, 3.8))
etq = [f"{nv['numero']}. {nv['nombre']}" for nv in res["niveles"]]
pct = [nv["pct_datos"] for nv in res["niveles"]]
barras = ax.barh(etq, pct, color=[np.array(nv["color"]) / 255 for nv in res["niveles"]])
ax.bar_label(barras, fmt="%.1f %%", padding=3); ax.invert_yaxis()
ax.set_xlabel("% del área con datos"); ax.set_title(f"Distribución por nivel · {ANIO}")
ax.set_xlim(0, max(pct) * 1.2); ax.spines[["top", "right"]].set_visible(False)
figura("10_distribucion_niveles.png", fig)

ley = N.leyenda(res)
fig, ax = plt.subplots(figsize=(11, 0.55 * len(ley) + 0.8)); ax.axis("off")
for j, fila in enumerate(ley):
    y = len(ley) - j
    ax.add_patch(plt.Rectangle((0, y - 0.4), 0.5, 0.8, color=np.array(fila["color"]) / 255))
    ax.text(0.7, y, f"{fila['numero']}. {fila['color_nombre']} · {fila['nombre']} · {fila['intensidad']} "
                    f"({fila['rango']})", va="center", weight="bold")
    ax.text(7.4, y, fila["significado"], va="center", color="#444")
ax.set_xlim(0, 15.5); ax.set_ylim(0.3, len(ley) + 0.7); ax.set_title("Leyenda (niveles_color.leyenda)")
figura("11_leyenda.png", fig)

# ─── Paso 11: el error del fondo negro (por qué existe la máscara FONDO) ──────
res_mal = N.analizar(rgb, N_NIVELES, 0, 0, SUAV, nombres=NOMBRES)
t_bien = N.temperatura_media(res, T_MIN, T_MAX)
t_mal = N.temperatura_media(res_mal, T_MIN, T_MAX)
ist_bien = sum(nv["pct_datos"] for nv in res["niveles"] if nv["nombre"] == "IST")
ist_mal = sum(nv["pct_datos"] for nv in res_mal["niveles"] if nv["nombre"] == "IST")
fig, ax = plt.subplots(1, 2, figsize=(11, 6.6))
ax[0].imshow(N.imagen_segmentada(res_mal)); ax[0].set_title(f"Sin máscaras (brillo 0, sat 0)\nT media = {t_mal:.2f} °C · IST = {ist_mal:.1f} %")
ax[1].imshow(segmentada); ax[1].set_title(f"Con máscaras (brillo {BRILLO_MIN}, sat {SAT_MIN})\nT media = {t_bien:.2f} °C · IST = {ist_bien:.1f} %")
for a in ax: a.axis("off")
figura("12_error_fondo_negro.png", fig)
log("")
log(f"Error del fondo negro ({ANIO}): sin máscaras T media = {t_mal:.2f} °C (IST {ist_mal:.1f} %); "
    f"con máscaras T media = {t_bien:.2f} °C (IST {ist_bien:.1f} %)")

# ─── Paso 12: comparación multitemporal 2021-2025 ─────────────────────────────
lista = []
for a in ANIOS:
    _, rgb_a = cargar(a)
    r = N.analizar(rgb_a, N_NIVELES, BRILLO_MIN, SAT_MIN, SUAV, nombres=NOMBRES)
    N.agregar_hectareas(r, "resolucion", R_METROS)
    lista.append({"nombre": str(a), "res": r})
fig, ax = plt.subplots(1, len(ANIOS), figsize=(16, 4.6))
for a, item in zip(ax, lista):
    a.imshow(N.imagen_segmentada(item["res"])); a.set_title(item["nombre"]); a.axis("off")
figura("13_segmentadas_2021_2025.png", fig)

clases = ["TWI", "TVI", "IST"]
fig, ax = plt.subplots(figsize=(8, 4.2))
for c in clases:
    serie = [sum(nv["pct_datos"] for nv in it["res"]["niveles"] if nv["nombre"] == c) for it in lista]
    col = next(np.array(nv["color"]) / 255 for nv in lista[0]["res"]["niveles"] if nv["nombre"] == c)
    ax.plot(ANIOS, serie, "o-", color=col, label=c, lw=2)
    for x, y in zip(ANIOS, serie):
        ax.annotate(f"{y:.1f}", (x, y), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8)
ax.set_xticks(ANIOS); ax.set_ylabel("% del área con datos"); ax.legend()
ax.set_title("Evolución por clase"); ax.spines[["top", "right"]].set_visible(False)
figura("14_evolucion_por_clase.png", fig)

analisis = N.analisis_temperatura(lista, T_MIN, T_MAX)
fig, ax = plt.subplots(figsize=(8, 4.2))
tm = [f["t_media"] for f in analisis["filas"]]
ax.plot(ANIOS, tm, "o-", color="#e8590c", lw=2)
for x, y in zip(ANIOS, tm):
    ax.annotate(f"{y:.2f} °C", (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8)
ax.set_xticks(ANIOS); ax.set_ylabel("T media estimada (°C)")
ax.set_title(f"Temperatura media estimada (escala {T_MIN}–{T_MAX} °C)")
ax.spines[["top", "right"]].set_visible(False)
figura("15_temperatura_media.png", fig)
with open(os.path.join(OUT, "16_informe_temperatura.txt"), "w", encoding="utf-8") as f:
    f.write(analisis["texto"] + "\n")
log("")
log("Comparación 2021-2025:")
for f_ in analisis["filas"]:
    log(f"  {f_['nombre']}: T media {f_['t_media']:.2f} °C · IST {f_['pct_caliente']:.2f} % · "
        f"{f_['ha_caliente']:,.0f} ha")
log(f"  ΔT = {analisis['dt']:+.2f} °C · Δ IST = {analisis['dpct']:+.2f} pp · Δ ha = {analisis['dha']:+,.0f} ha")

# ─── Lámina resumen con todo el pipeline ──────────────────────────────────────
pasos = [("1. Compuesta sobre negro", rgb), ("2. Mediana 3×3", filtrada),
         ("3. Tono H", (plt.cm.hsv(h / 360)[..., :3] * 255).astype(np.uint8)),
         ("4. Posición 0→1", (plt.cm.jet(pos)[..., :3] * 255).astype(np.uint8)),
         ("5. 7 niveles (sin máscaras)", colores[crudas]),
         ("6. Máscara fondo", np.dstack([(fondo * 255).astype(np.uint8)] * 3)),
         ("7. Segmentada final", segmentada), ("8. Clase IST resaltada", sal)]
fig, ax = plt.subplots(2, 4, figsize=(16, 10))
for a, (titulo, img) in zip(ax.flat, pasos):
    a.imshow(img); a.set_title(titulo, fontsize=12); a.axis("off")
fig.suptitle(f"Pipeline de segmentación por niveles de color · Temperatura_Golfo_{ANIO}.png", fontsize=14)
figura("00_resumen_pipeline.png", fig)

with open(os.path.join(OUT, "resultados.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(bitacora) + "\n")
print(f"\nCapturas en {OUT}")
