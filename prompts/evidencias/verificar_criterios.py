"""Comprueba, contra el código final de FinalApp, los criterios de aceptación y los casos
de prueba escritos en los prompts 5, 6, 7, 10 y 11 (FinalApp/PROMPTS.md).

Ejecutar desde la raíz del repo:
    python prompts/evidencias/verificar_criterios.py
La salida se guarda en prompts/evidencias/salida_verificacion.txt
"""
import os
import sys
import time

import cv2
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RAIZ, "FinalApp"))
import niveles_color as N  # noqa: E402

lineas = []


def chk(prompt, descripcion, ok, detalle):
    txt = f"[{'OK ' if ok else 'FALLA'}] {prompt} · {descripcion} → {detalle}"
    print(txt)
    lineas.append(txt)


def rampa_jet(ancho=700, alto=200, desplazamiento=0.0):
    """Rampa horizontal en gris → COLORMAP_JET (en RGB)."""
    x = np.linspace(0, 1, ancho) + desplazamiento
    gris = (np.clip(x, 0, 1) * 255).astype(np.uint8)
    gris = np.tile(gris, (alto, 1))
    return cv2.cvtColor(cv2.applyColorMap(gris, cv2.COLORMAP_JET), cv2.COLOR_BGR2RGB)


# ── Prompt 5 ──────────────────────────────────────────────────────────────────
res = N.analizar(rampa_jet(), n_niveles=4)
pcts = [round(nv["pct_datos"], 2) for nv in res["niveles"]]
chk("P5", "Rampa JET con N = 4 ≈ 25 % por nivel (± 3 %)", all(abs(p - 25) <= 3 for p in pcts), f"{pcts}")
# Diagnóstico de la falla anterior: ¿es el código o es la rampa JET?
x = np.arange(256, dtype=np.uint8).reshape(1, -1)
jet = cv2.cvtColor(cv2.applyColorMap(x, cv2.COLORMAP_JET), cv2.COLOR_BGR2RGB)
tono = cv2.cvtColor(jet.astype(np.float32) / 255, cv2.COLOR_RGB2HSV)[0, :, 0]
muestra = {g: round(float(tono[g])) for g in (0, 32, 64, 128, 192, 224, 255)}
lineas.append(f"      diagnóstico: tono de COLORMAP_JET según el gris de entrada {muestra}")
print(lineas[-1])
hsv = np.zeros((200, 700, 3), np.uint8)
hsv[..., 0] = np.tile((np.linspace(240, 0, 700) / 2).astype(np.uint8), (200, 1))  # H de OpenCV uint8: 0-180
hsv[..., 1:] = 255
rampa_tono = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
pcts_t = [round(nv["pct_datos"], 2) for nv in N.analizar(rampa_tono, 4)["niveles"]]
chk("P5*", "Rampa lineal en TONO (240°→0°) con N = 4 ≈ 25 %", all(abs(p - 25) <= 3 for p in pcts_t), f"{pcts_t}")
suma = sum(nv["pixeles"] for nv in res["niveles"]) + res["px_fondo"] + res["px_sin_color"]
chk("P5", "Σ A_i + fondo + sin color = W·H", suma == res["total"], f"{suma} vs {res['total']}")
grande = cv2.resize(rampa_jet(), (2000, 2000), interpolation=cv2.INTER_NEAREST)
tiempos = []
for _ in range(5):
    t0 = time.perf_counter(); N.analizar(grande); tiempos.append((time.perf_counter() - t0) * 1000)
chk("P5", "2000×2000 en < 300 ms", min(tiempos) < 300, f"mejor de 5: {min(tiempos):.0f} ms")

# ── Prompt 6 ──────────────────────────────────────────────────────────────────
hpp = N.ha_por_pixel("resolucion", 30, 0)
chk("P6", "R = 30 m → 0.09 ha/px y 100 px = 9 ha", abs(hpp - 0.09) < 1e-12 and abs(100 * hpp - 9) < 1e-9,
    f"{hpp} ha/px · 100 px = {100 * hpp:g} ha")
r2 = N.agregar_hectareas(N.analizar(rampa_jet(), 7), "area", 1000)
s_ha = sum(nv["ha"] for nv in r2["niveles"])
chk("P6", "Modo área A = 1000 → Σ ha_i = 1000", abs(s_ha - 1000) < 1e-6, f"Σ ha_i = {s_ha:.6f}")
chk("P6", "Valor inválido o ≤ 0 → 0 sin excepción",
    N.ha_por_pixel("resolucion", "abc", 10) == 0 and N.ha_por_pixel("area", -5, 10) == 0, "devuelve 0.0")

# ── Prompt 7 ──────────────────────────────────────────────────────────────────
r7 = N.analizar(rampa_jet(), 7, nombres=[s.strip() for s in "TWI, TWI, TVI, TVI, TVI, IST, IST".split(",")])
fila = N.leyenda(r7)[0]
esperado = {"numero": 1, "nombre": "TWI", "color": (0, 72, 255), "color_nombre": "Azul",
            "rango": "240°–206°", "intensidad": "Muy bajo",
            "significado": "Índice de humedad: agua y zonas húmedas (valores bajos, frío)"}
chk("P7", "Primera fila de la leyenda = ejemplo few-shot", fila == esperado, f"{fila}")

# ── Prompt 10 ─────────────────────────────────────────────────────────────────
nombres = [s.strip() for s in "TWI, TWI, TVI, TVI, TVI, IST, IST".split(",")]
lista = []
for anio, d in (("2015", 0.0), ("2020", 0.08), ("2024", 0.15)):
    r = N.analizar(rampa_jet(desplazamiento=d), 7, nombres=nombres)
    N.agregar_hectareas(r, "resolucion", 30)
    lista.append({"nombre": anio, "res": r})
a = N.analisis_temperatura(lista, 20, 45)
tm = [round(f["t_media"], 2) for f in a["filas"]]
ist = [round(f["pct_caliente"], 1) for f in a["filas"]]
ritmo = a["dt"] / 9
chk("P10", "T̄ 30.0 → 34.0 °C (ΔT ≈ +4)", abs(tm[0] - 30) < 0.5 and abs(tm[-1] - 34) < 0.5, f"T̄ = {tm}, ΔT = {a['dt']:+.2f} °C")
chk("P10", "Ritmo ≈ +0.44 °C/año", abs(ritmo - 0.44) < 0.06, f"{ritmo:+.3f} °C/año")
chk("P10", "IST 26.5 % → 45.3 %", abs(ist[0] - 26.5) < 2 and abs(ist[-1] - 45.3) < 2, f"IST = {ist}")
chk("P10", "Conclusión «AUMENTÓ»", "AUMENTÓ" in a["texto"], a["texto"].split("CONCLUSIÓN\n")[1].splitlines()[0])

# ── Prompt 11 (casos extra de QA) ─────────────────────────────────────────────
negra = np.zeros((50, 80, 3), np.uint8)
rn = N.analizar(negra)
chk("P11", "Imagen negra → px_datos = 0 sin división entre cero", rn["px_datos"] == 0,
    f"px_datos = {rn['px_datos']}, pct_datos = {[nv['pct_datos'] for nv in rn['niveles']][:2]}…")
n = 7
uniforme = np.full((40, 40, 3), (0, 0, 255), np.uint8)   # azul puro = nivel 0
ru = N.analizar(uniforme, n)
t0 = N.temperatura_media(ru, 20, 45)
chk("P11", "100 % del nivel 0 → T̄ = T_min + 0.5·(T_max − T_min)/N", abs(t0 - (20 + 0.5 * 25 / n)) < 1e-9, f"{t0:.4f} °C")
uno = N.analisis_temperatura(lista[:1], 20, 45)
chk("P11", "Un solo año → mensaje controlado", "al menos 2" in uno["texto"], uno["texto"])

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "salida_verificacion.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(lineas) + "\n")
