# =============================================================================
#  niveles_color.py
#  Segmentación por niveles de la escala de color (conserva detalles).
# =============================================================================
import colorsys
import numpy as np
import cv2

TONO_INICIO = 240.0   # azul (bajo)
TONO_FIN = 0.0        # rojo (alto)

FONDO = -1
SIN_COLOR = -2
SUAVIZADOS = {"Ninguno": 1, "3×3": 3, "5×5": 5, "7×7": 7}

def color_de_tono(h):
    r, g, b = colorsys.hsv_to_rgb((h % 360) / 360.0, 1.0, 1.0)
    return int(r * 255), int(g * 255), int(b * 255)

def analizar(img_rgb, n_niveles=7, brillo_min=40, saturacion_min=60, suavizado="Ninguno", nombres=None):
    """
    Divide la escala de tono en N niveles iguales.
    nombres: lista opcional de strings para nombrar cada nivel.
    """
    n = int(max(2, n_niveles))
    k = SUAVIZADOS.get(suavizado, 1)
    if k > 1:
        img_rgb = cv2.medianBlur(img_rgb, k)

    hsv = cv2.cvtColor(img_rgb.astype(np.float32) / 255.0, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1] * 255, hsv[..., 2] * 255

    # Posición en la escala: 0 = azul, 1 = rojo
    pos = (TONO_INICIO - h) / (TONO_INICIO - TONO_FIN)
    pos = np.where(h > 300, 1.0, pos)        # magentas → rojo
    pos = np.clip(pos, 0.0, 1.0)             # violetas → azul
    etiquetas = np.minimum((pos * n).astype(np.int32), n - 1)

    fondo = v < brillo_min
    sin_color = (~fondo) & (s < saturacion_min)
    etiquetas[sin_color] = SIN_COLOR
    etiquetas[fondo] = FONDO

    alto, ancho = etiquetas.shape
    total = alto * ancho
    validos = etiquetas >= 0
    conteo = np.bincount(etiquetas[validos], minlength=n)
    px_datos = int(validos.sum())
    px_fondo = int(fondo.sum())
    px_sin_color = int(sin_color.sum())

    niveles = []
    paso = (TONO_INICIO - TONO_FIN) / n
    for i in range(n):
        h_ini = TONO_INICIO - i * paso
        h_fin = TONO_INICIO - (i + 1) * paso
        h_centro = (h_ini + h_fin) / 2
        px = int(conteo[i])

        # Asignar el nombre proporcionado o uno por defecto
        if nombres and i < len(nombres) and nombres[i].strip():
            nombre = nombres[i].strip()
        else:
            nombre = f"Nivel {i + 1}"

        niveles.append({
            "indice": i,
            "numero": i + 1,
            "nombre": nombre,
            "tono_ini": h_ini,
            "tono_fin": h_fin,
            "color": color_de_tono(h_centro),
            "pixeles": px,
            "pct_imagen": 100.0 * px / total if total else 0.0,
            "pct_datos": 100.0 * px / px_datos if px_datos else 0.0,
        })

    return {
        "etiquetas": etiquetas,
        "niveles": niveles,
        "total": total,
        "px_fondo": px_fondo,
        "px_sin_color": px_sin_color,
        "px_datos": px_datos,
        "ancho": ancho,
        "alto": alto,
    }

COLOR_FONDO = (11, 14, 20)
COLOR_SIN_COLOR = (120, 124, 135)

def imagen_segmentada(res):
    n = len(res["niveles"])
    paleta = np.zeros((n + 2, 3), np.uint8)
    for nv in res["niveles"]:
        paleta[nv["indice"]] = nv["color"]
    paleta[n] = COLOR_SIN_COLOR
    paleta[n + 1] = COLOR_FONDO
    idx = res["etiquetas"].copy()
    idx[idx == SIN_COLOR] = n
    idx[idx == FONDO] = n + 1
    return paleta[idx]

def imagen_resaltada(img_rgb, res, indice, atenuar=0.18):
    mascara = res["etiquetas"] == indice
    salida = (img_rgb.astype(np.float32) * atenuar).astype(np.uint8)
    salida[mascara] = img_rgb[mascara]
    contornos, _ = cv2.findContours(mascara.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(salida, contornos, -1, (255, 255, 255), 1)
    return salida

def filas_csv(res):
    ha_px = res.get("ha_px", 0.0)
    filas = [["nivel", "nombre", "significado", "color_RGB", "tono_desde", "tono_hasta", "area_pixeles",
              "area_hectareas", "porcentaje_imagen", "porcentaje_area_con_datos"]]
    for nv in res["niveles"]:
        filas.append([nv["numero"], nv["nombre"], nv.get("intensidad", ""), str(tuple(nv["color"])),
                      round(nv["tono_ini"], 1), round(nv["tono_fin"], 1), nv["pixeles"],
                      round(nv.get("ha", 0.0), 4), round(nv["pct_imagen"], 3), round(nv["pct_datos"], 3)])
    t = res["total"]
    filas.append(["", "Sin color (gris/blanco)", "", "", "", "", res["px_sin_color"], round(res["px_sin_color"] * ha_px, 4), round(100 * res["px_sin_color"] / t, 3), ""])
    filas.append(["", "Fondo (negro / sin dato)", "", "", "", "", res["px_fondo"], round(res["px_fondo"] * ha_px, 4), round(100 * res["px_fondo"] / t, 3), ""])
    filas.append(["", "Área con datos", "", "", "", "", res["px_datos"], round(res["px_datos"] * ha_px, 4), round(100 * res["px_datos"] / t, 3), 100.0])
    filas.append(["", "TOTAL imagen", "", "", "", "", t, round(t * ha_px, 4), 100.0, ""])
    filas.append(["", f"Hectáreas por píxel = {ha_px:.6f} ha  ({ha_px * 10000:.2f} m²)", "", "", "", "", "", "", "", ""])
    return filas


# =============================================================================
#  LEYENDA: qué significa cada color
# =============================================================================
# Significado de cada clase. Ajustar al tema del proyecto si hace falta.
SIGNIFICADO_CLASES = {
    "TWI": "Índice de humedad: agua y zonas húmedas (valores bajos, frío)",
    "TVI": "Índice de vegetación: cobertura vegetal (valores intermedios)",
    "IST": "Temperatura superficial: zonas calientes / suelo expuesto (valores altos)",
}
CLASE_CALIENTE = "IST"   # la clase que representa calor en el análisis de temperatura

_INTENSIDADES = ["Muy bajo", "Bajo", "Medio-bajo", "Medio", "Medio-alto", "Alto", "Muy alto"]


def nombre_color(h):
    """Nombre aproximado del color según su tono (0-360°)."""
    h = h % 360
    for limite, nombre in ((15, "Rojo"), (45, "Naranja"), (70, "Amarillo"), (100, "Verde-amarillo"),
                           (150, "Verde"), (190, "Cian"), (215, "Azul claro"), (260, "Azul"),
                           (300, "Violeta"), (345, "Magenta"), (361, "Rojo")):
        if h < limite:
            return nombre
    return "Rojo"


def intensidad(i, n):
    """Etiqueta de intensidad para el nivel i de n (0 = más bajo)."""
    if n == 1:
        return "Medio"
    pos = i / (n - 1)
    return _INTENSIDADES[int(round(pos * (len(_INTENSIDADES) - 1)))]


def leyenda(res):
    """Lista de filas de leyenda: una por nivel, de azul (bajo) a rojo (alto)."""
    n = len(res["niveles"])
    filas = []
    for nv in res["niveles"]:
        centro = (nv["tono_ini"] + nv["tono_fin"]) / 2
        filas.append({
            "numero": nv["numero"],
            "nombre": nv["nombre"],
            "color": nv["color"],
            "color_nombre": nombre_color(centro),
            "rango": f"{nv['tono_ini']:.0f}°–{nv['tono_fin']:.0f}°",
            "intensidad": intensidad(nv["indice"], n),
            "significado": SIGNIFICADO_CLASES.get(nv["nombre"].upper(), "Clase definida por el usuario"),
        })
    return filas


# =============================================================================
#  CONVERSIÓN DE PÍXELES A HECTÁREAS
#  1 ha = 10 000 m²
#  - Por resolución: cada píxel mide R × R metros  →  ha/px = R² / 10 000
#  - Por área conocida: el área con datos mide A ha  →  ha/px = A / px_datos
# =============================================================================
M2_POR_HA = 10_000.0


def ha_por_pixel(modo, valor, px_datos):
    try:
        valor = float(valor)
    except (TypeError, ValueError):
        return 0.0
    if valor <= 0:
        return 0.0
    if modo == "area":
        return valor / px_datos if px_datos else 0.0
    return (valor * valor) / M2_POR_HA          # modo "resolucion"


def agregar_hectareas(res, modo, valor):
    """Añade a cada nivel su área en hectáreas (campo 'ha')."""
    ha_px = ha_por_pixel(modo, valor, res["px_datos"])
    res["ha_px"] = ha_px
    res["ha_datos"] = res["px_datos"] * ha_px
    res["ha_total"] = res["total"] * ha_px
    for nv in res["niveles"]:
        nv["ha"] = nv["pixeles"] * ha_px
        nv["intensidad"] = intensidad(nv["indice"], len(res["niveles"]))
    return res


# =============================================================================
#  ANÁLISIS FINAL DE CAMBIO DE TEMPERATURA
#  Cada nivel representa un rango de la barra de color. Si la barra va de
#  T_min (azul) a T_max (rojo), el centro del nivel i (de n) vale:
#        T_i = T_min + (i + 0.5) / n · (T_max − T_min)
#  La temperatura media de la imagen es el promedio ponderado por área:
#        T_media = Σ (%datos_i / 100) · T_i
# =============================================================================
def temperatura_nivel(i, n, t_min, t_max):
    return t_min + (i + 0.5) / n * (t_max - t_min)


def temperatura_media(res, t_min, t_max):
    n = len(res["niveles"])
    return sum(nv["pct_datos"] / 100.0 * temperatura_nivel(nv["indice"], n, t_min, t_max)
               for nv in res["niveles"])


def _anio(nombre):
    import re
    m = re.search(r"(19|20)\d{2}", str(nombre))
    return int(m.group(0)) if m else None


def analisis_temperatura(lista, t_min, t_max, clase_caliente=CLASE_CALIENTE):
    """
    lista: [{"nombre": "2019", "res": res}, ...] en orden cronológico.
    Devuelve los datos por año y un texto de conclusión.
    """
    clase_caliente = clase_caliente.strip().upper()
    filas = []
    for item in lista:
        res = item["res"]
        n = len(res["niveles"])
        calientes = [nv for nv in res["niveles"] if nv["nombre"].upper() == clase_caliente]
        # Si no hay clase con ese nombre, se toma el tercio superior de la escala
        if not calientes:
            calientes = [nv for nv in res["niveles"] if nv["indice"] >= n - max(1, n // 3)]
        filas.append({
            "nombre": item["nombre"],
            "anio": _anio(item["nombre"]),
            "t_media": temperatura_media(res, t_min, t_max),
            "pct_caliente": sum(nv["pct_datos"] for nv in calientes),
            "ha_caliente": sum(nv.get("ha", 0.0) for nv in calientes),
            "ha_px": res.get("ha_px", 0.0),
            "nivel_max": max(res["niveles"], key=lambda nv: nv["pixeles"])["nombre"],
        })

    if len(filas) < 2:
        return {"filas": filas, "texto": "Se necesitan al menos 2 imágenes para analizar el cambio."}

    a, b = filas[0], filas[-1]
    dt = b["t_media"] - a["t_media"]
    dpct = b["pct_caliente"] - a["pct_caliente"]
    dha = b["ha_caliente"] - a["ha_caliente"]
    anios = (b["anio"] - a["anio"]) if (a["anio"] and b["anio"] and b["anio"] != a["anio"]) else None

    if abs(dt) < 0.25:
        tendencia = "se mantuvo prácticamente ESTABLE"
    elif dt > 0:
        tendencia = "AUMENTÓ"
    else:
        tendencia = "DISMINUYÓ"

    lineas = [
        f"Periodo analizado: {a['nombre']} → {b['nombre']}  ({len(filas)} imágenes)",
        f"Escala de temperatura supuesta: {t_min:g} °C (azul) a {t_max:g} °C (rojo)",
        "",
        f"• Temperatura media estimada: {a['t_media']:.2f} °C → {b['t_media']:.2f} °C  "
        f"(Δ = {dt:+.2f} °C)",
    ]
    if anios:
        lineas.append(f"• Ritmo de cambio: {dt / anios:+.3f} °C por año  ({dt / anios * 10:+.2f} °C por década)")
    lineas.append(f"• Zona caliente ({clase_caliente}): {a['pct_caliente']:.2f} % → {b['pct_caliente']:.2f} %  "
                  f"(Δ = {dpct:+.2f} puntos porcentuales)")
    if a["ha_px"] and b["ha_px"]:
        lineas.append(f"• Superficie caliente: {a['ha_caliente']:,.2f} ha → {b['ha_caliente']:,.2f} ha  "
                      f"(Δ = {dha:+,.2f} ha)")
    lineas += [
        f"• Clase dominante: {a['nivel_max']} → {b['nivel_max']}",
        "",
        "CONCLUSIÓN",
        f"La temperatura superficial media {tendencia} entre {a['nombre']} y {b['nombre']}"
        + (f" ({dt:+.2f} °C)." if abs(dt) >= 0.25 else "."),
    ]
    if dpct > 1:
        lineas.append(f"La superficie clasificada como caliente creció {dpct:.1f} puntos porcentuales, "
                      "lo que indica una expansión de zonas con mayor temperatura "
                      "(posible pérdida de vegetación o urbanización).")
    elif dpct < -1:
        lineas.append(f"La superficie clasificada como caliente se redujo {abs(dpct):.1f} puntos porcentuales, "
                      "lo que indica un enfriamiento relativo o recuperación de cobertura vegetal/húmeda.")
    else:
        lineas.append("La proporción de zonas calientes casi no cambió.")
    lineas += [
        "",
        "Nota: los valores son ESTIMADOS a partir de la escala de color. Cada nivel se representa "
        "por la temperatura de su punto medio, así que la precisión depende del número de niveles "
        "y de que T mín / T máx coincidan con la barra de color del mapa original.",
    ]
    return {"filas": filas, "texto": "\n".join(lineas), "dt": dt, "dpct": dpct, "dha": dha}
