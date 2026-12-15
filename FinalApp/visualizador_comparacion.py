# =============================================================================
#  visualizador_comparacion.py
#  Comparación multitemporal de los resultados de «Niveles de color».
#    · Evolución          → línea por clase (TWI, TVI, IST) en % o hectáreas
#    · Escala de colores  → barra de niveles de cada año + diferencia por nivel
#    · Temperatura        → temperatura media estimada y conclusión final
# =============================================================================
import math
import tkinter as tk
from tkinter import ttk, messagebox
import tema as T
import niveles_color as N

NOMBRE = "Comparación"
ACENTO = "#F59E0B"
ACENTO_HOVER = "#FBBF24"
PREFIJO = "CMP"

UNIDAD = {"pct_datos": "%", "pct_imagen": "%", "ha": "ha"}


def _hex(rgb):
    return "#%02x%02x%02x" % tuple(int(c) for c in rgb)


def _techo_bonito(v):
    """Redondea hacia arriba a 1, 2, 2.5 o 5 × 10^k (para el eje Y)."""
    if v <= 0:
        return 1
    e = 10 ** math.floor(math.log10(v))
    for m in (1, 2, 2.5, 5, 10):
        if v <= m * e:
            return m * e
    return 10 * e


def _fmt(v, metrica):
    return f"{v:,.2f} ha" if metrica == "ha" else f"{v:.2f} %"


def crear_ventana(master, conectores=None):
    conectores = conectores or []
    T.configurar_estilos(ACENTO)
    T.estilo_botones(PREFIJO, ACENTO, ACENTO_HOVER)

    estado = {
        "resultados": [],
        "metrica": tk.StringVar(value="pct_datos"),
        "vista": tk.StringVar(value="evolucion"),
    }
    v_tmin = tk.StringVar(value="20")
    v_tmax = tk.StringVar(value="45")
    v_clase = tk.StringVar(value=N.CLASE_CALIENTE)

    root_frame = tk.Frame(master, bg=T.BG)

    # ── API ──────────────────────────────────────────────────────────────────
    def set_resultados(lista):
        estado["resultados"] = lista
        actualizar_todo()

    def get_resultados():
        return estado["resultados"]

    def actualizar_todo(*_):
        llenar_tabla()
        dibujar()
        lbl_info.configure(text=f"{len(estado['resultados'])} años cargados para comparar")

    # ── Datos agrupados por clase ────────────────────────────────────────────
    def clases_y_colores():
        nombres, colores = [], {}
        for nivel in estado["resultados"][0]["res"]["niveles"]:
            if nivel["nombre"] not in nombres:
                nombres.append(nivel["nombre"])
                colores[nivel["nombre"]] = _hex(nivel["color"])
        return nombres, colores

    def valor_clase(item, nombre, metrica):
        return sum(n.get(metrica, 0.0) for n in item["res"]["niveles"] if n["nombre"] == nombre)

    def mensaje_vacio(canvas, texto="Abre al menos 2 imágenes en «Niveles de color» y envíalas aquí."):
        canvas.create_text(canvas.winfo_width() // 2, canvas.winfo_height() // 2,
                           text=texto, fill=T.MUTED, font=(T.FUENTE, 12))

    def dibujar(*_):
        vista = estado["vista"].get()
        if vista == "evolucion":
            dibujar_evolucion()
        elif vista == "escala":
            dibujar_escala()
        else:
            dibujar_temperatura()

    # ── Vista 1: evolución por clase ─────────────────────────────────────────
    def dibujar_evolucion():
        grafica.delete("all")
        res_list = estado["resultados"]
        if len(res_list) < 2:
            mensaje_vacio(grafica)
            return

        nombres, colores = clases_y_colores()
        metrica = estado["metrica"].get()
        unidad = UNIDAD[metrica]
        datos = {nm: [valor_clase(it, nm, metrica) for it in res_list] for nm in nombres}

        max_val = max([max(v) for v in datos.values()] + [0])
        if metrica == "ha":
            y_max = _techo_bonito(max_val * 1.1)
        else:
            y_max = min(100, max(20, math.ceil(max_val / 10.0) * 10))

        margen_izq, margen_der, margen_sup, margen_inf = 80, 30, 50, 60
        ancho = max(grafica.winfo_width(), 400)
        alto = max(grafica.winfo_height(), 300)
        x_ini, x_fin = margen_izq, ancho - margen_der
        y_ini, y_fin = margen_sup, alto - margen_inf

        grafica.create_line(x_ini, y_fin, x_fin, y_fin, fill=T.BORDER, width=2)
        grafica.create_line(x_ini, y_ini, x_ini, y_fin, fill=T.BORDER, width=2)

        n = len(res_list)
        paso_x = (x_fin - x_ini) / max(n - 1, 1)
        for i, item in enumerate(res_list):
            grafica.create_text(x_ini + i * paso_x, y_fin + 15, text=item["nombre"],
                                fill=T.TEXT, font=(T.FUENTE, 9, "bold"))

        for k in range(6):
            val = y_max * k / 5
            y = y_fin - (val / y_max) * (y_fin - y_ini)
            grafica.create_line(x_ini - 5, y, x_ini, y, fill=T.BORDER)
            etiqueta = f"{val:,.0f} ha" if unidad == "ha" else f"{val:.0f}%"
            grafica.create_text(x_ini - 10, y, text=etiqueta, anchor="e", fill=T.SUBTEXT, font=(T.FUENTE, 8))
            grafica.create_line(x_ini, y, x_fin, y, fill=T.BORDER, dash=(2, 4))

        for nombre in nombres:
            color = colores[nombre]
            puntos = [(x_ini + j * paso_x, y_fin - (v / y_max) * (y_fin - y_ini))
                      for j, v in enumerate(datos[nombre])]
            for k in range(len(puntos) - 1):
                grafica.create_line(*puntos[k], *puntos[k + 1], fill=color, width=3)
            for j, (x, y) in enumerate(puntos):
                grafica.create_oval(x - 4, y - 4, x + 4, y + 4, fill=color, outline="white", width=1)
                txt = f"{datos[nombre][j]:,.1f}" + (" ha" if unidad == "ha" else "%")
                grafica.create_text(x, y - 12, text=txt, fill=color, font=(T.FUENTE, 9, "bold"))

        x_ley = x_ini
        for nombre in nombres:
            grafica.create_rectangle(x_ley, y_ini - 30, x_ley + 12, y_ini - 18, fill=colores[nombre], outline="")
            grafica.create_text(x_ley + 18, y_ini - 24, text=nombre, anchor="w", fill=T.TEXT,
                                font=(T.FUENTE, 9, "bold"))
            x_ley += 100

    # ── Vista 2: comparación de escala de colores ────────────────────────────
    def dibujar_escala():
        grafica.delete("all")
        res_list = estado["resultados"]
        if len(res_list) < 2:
            mensaje_vacio(grafica)
            return

        ancho = max(grafica.winfo_width(), 500)
        alto = max(grafica.winfo_height(), 300)
        niveles_ref = res_list[0]["res"]["niveles"]
        nlev = len(niveles_ref)
        if any(len(it["res"]["niveles"]) != nlev for it in res_list):
            mensaje_vacio(grafica, "Todas las imágenes deben tener el mismo número de niveles.")
            return

        x_ini, x_fin = 90, ancho - 30
        w_total = x_fin - x_ini

        # a) Leyenda / escala de referencia
        y = 18
        grafica.create_text(x_ini, y, anchor="w", text="ESCALA DE REFERENCIA  (azul = bajo → rojo = alto)",
                            fill=ACENTO, font=(T.FUENTE, 9, "bold"))
        y += 14
        w = w_total / nlev
        for k, nv in enumerate(niveles_ref):
            x0 = x_ini + k * w
            grafica.create_rectangle(x0, y, x0 + w, y + 22, fill=_hex(nv["color"]), outline=T.CARD)
            grafica.create_text(x0 + w / 2, y + 11, text=f"{nv['numero']}", fill="black",
                                font=(T.FUENTE, 8, "bold"))
            grafica.create_text(x0 + w / 2, y + 32, text=nv["nombre"], fill=T.TEXT, font=(T.FUENTE, 8, "bold"))
            grafica.create_text(x0 + w / 2, y + 45, text=N.intensidad(nv["indice"], nlev),
                                fill=T.SUBTEXT, font=(T.FUENTE, 7))
        y += 64

        # b) Barra apilada por año: cuánto ocupa cada color
        grafica.create_text(x_ini, y, anchor="w", text="DISTRIBUCIÓN DE COLORES POR AÑO  (% del área con datos)",
                            fill=ACENTO, font=(T.FUENTE, 9, "bold"))
        y += 14
        fila_h = max(18, min(34, (alto - y - 200) / max(len(res_list), 1)))
        for item in res_list:
            grafica.create_text(x_ini - 10, y + fila_h / 2, anchor="e", text=item["nombre"],
                                fill=T.TEXT, font=(T.FUENTE, 9, "bold"))
            x = x_ini
            for nv in item["res"]["niveles"]:
                ww = w_total * nv["pct_datos"] / 100.0
                if ww <= 0:
                    continue
                grafica.create_rectangle(x, y, x + ww, y + fila_h - 4, fill=_hex(nv["color"]), outline="")
                if ww > 34:
                    grafica.create_text(x + ww / 2, y + (fila_h - 4) / 2, text=f"{nv['pct_datos']:.0f}%",
                                        fill="black", font=(T.FUENTE, 8, "bold"))
                x += ww
            y += fila_h
        y += 14

        # c) Diferencia por nivel entre el primer y el último año
        a, b = res_list[0], res_list[-1]
        grafica.create_text(x_ini, y, anchor="w",
                            text=f"CAMBIO POR COLOR  {a['nombre']} → {b['nombre']}  (puntos porcentuales)",
                            fill=ACENTO, font=(T.FUENTE, 9, "bold"))
        y += 14
        difs = [b["res"]["niveles"][i]["pct_datos"] - a["res"]["niveles"][i]["pct_datos"] for i in range(nlev)]
        max_abs = max([abs(d) for d in difs] + [1])
        alto_zona = max(60, alto - y - 30)
        y_cero = y + alto_zona / 2
        grafica.create_line(x_ini, y_cero, x_fin, y_cero, fill=T.BORDER, width=1)
        for k, d in enumerate(difs):
            x0 = x_ini + k * w + w * 0.2
            x1 = x_ini + (k + 1) * w - w * 0.2
            h = (alto_zona / 2 - 14) * d / max_abs
            grafica.create_rectangle(x0, y_cero, x1, y_cero - h, fill=_hex(niveles_ref[k]["color"]), outline="")
            ty = y_cero - h - 8 if d >= 0 else y_cero - h + 8
            grafica.create_text((x0 + x1) / 2, ty, text=f"{d:+.1f}", fill=T.TEXT, font=(T.FUENTE, 8, "bold"))
        grafica.create_text(x_ini - 10, y + 6, anchor="e", text="aumenta", fill=T.SUBTEXT, font=(T.FUENTE, 7))
        grafica.create_text(x_ini - 10, y + alto_zona - 6, anchor="e", text="disminuye", fill=T.SUBTEXT,
                            font=(T.FUENTE, 7))

    # ── Vista 3: análisis final de cambio de temperatura ─────────────────────
    def leer_temps():
        try:
            t_min, t_max = float(v_tmin.get()), float(v_tmax.get())
        except ValueError:
            return None
        return (t_min, t_max) if t_max > t_min else None

    def dibujar_temperatura():
        grafica.delete("all")
        texto.configure(state="normal")
        texto.delete("1.0", "end")
        res_list = estado["resultados"]
        temps = leer_temps()
        if len(res_list) < 2:
            mensaje_vacio(grafica)
            texto.configure(state="disabled")
            return
        if temps is None:
            mensaje_vacio(grafica, "T máx debe ser mayor que T mín (números en °C).")
            texto.configure(state="disabled")
            return

        analisis = N.analisis_temperatura(res_list, *temps, clase_caliente=v_clase.get())
        texto.insert("1.0", analisis["texto"])
        texto.configure(state="disabled")
        filas = analisis["filas"]

        ancho = max(grafica.winfo_width(), 400)
        alto = max(grafica.winfo_height(), 220)
        x_ini, x_fin, y_ini, y_fin = 80, ancho - 30, 40, alto - 45
        t_min, t_max = temps
        grafica.create_text(x_ini, 18, anchor="w", text="TEMPERATURA MEDIA ESTIMADA POR AÑO",
                            fill=ACENTO, font=(T.FUENTE, 9, "bold"))
        for k in range(6):
            val = t_min + (t_max - t_min) * k / 5
            y = y_fin - (y_fin - y_ini) * k / 5
            grafica.create_text(x_ini - 10, y, anchor="e", text=f"{val:.1f} °C", fill=T.SUBTEXT, font=(T.FUENTE, 8))
            grafica.create_line(x_ini, y, x_fin, y, fill=T.BORDER, dash=(2, 4))

        n = len(filas)
        w = (x_fin - x_ini) / n
        for i, f in enumerate(filas):
            pos = (f["t_media"] - t_min) / (t_max - t_min)
            # color de la barra según su posición en la escala azul → rojo
            color = _hex(N.color_de_tono(N.TONO_INICIO - pos * (N.TONO_INICIO - N.TONO_FIN)))
            x0, x1 = x_ini + i * w + w * 0.25, x_ini + (i + 1) * w - w * 0.25
            y = y_fin - pos * (y_fin - y_ini)
            grafica.create_rectangle(x0, y_fin, x1, y, fill=color, outline="")
            grafica.create_text((x0 + x1) / 2, y - 10, text=f"{f['t_media']:.2f} °C", fill=T.TEXT,
                                font=(T.FUENTE, 9, "bold"))
            grafica.create_text((x0 + x1) / 2, y_fin + 14, text=f["nombre"], fill=T.TEXT,
                                font=(T.FUENTE, 9, "bold"))
            grafica.create_text((x0 + x1) / 2, y_fin + 28, text=f"{v_clase.get().upper()}: {f['pct_caliente']:.1f}%",
                                fill=T.SUBTEXT, font=(T.FUENTE, 8))
        dt = analisis.get("dt", 0)
        color_dt = "#EF4444" if dt > 0.25 else ("#3B82F6" if dt < -0.25 else T.SUBTEXT)
        grafica.create_text(x_fin, 18, anchor="e", text=f"Δ total = {dt:+.2f} °C", fill=color_dt,
                            font=(T.FUENTE, 12, "bold"))

    # ── Tabla ────────────────────────────────────────────────────────────────
    def llenar_tabla():
        tabla.delete(*tabla.get_children())
        res_list = estado["resultados"]
        if not res_list:
            return
        metrica = estado["metrica"].get()
        cols = [item["nombre"] for item in res_list] + ["Δ cambio"]
        tabla.configure(columns=cols)
        for c in cols:
            tabla.heading(c, text=c, anchor="center")
            tabla.column(c, width=100, anchor="center")

        nombres, _ = clases_y_colores()
        for nombre in nombres:
            vals = [valor_clase(it, nombre, metrica) for it in res_list]
            delta = vals[-1] - vals[0]
            textos = [_fmt(v, metrica) for v in vals]
            textos.append(f"{delta:+,.2f} ha" if metrica == "ha" else f"{delta:+.2f} pp")
            tabla.insert("", "end", text=f"  {nombre}", values=textos)
        if metrica == "ha":
            tot = [it["res"].get("ha_datos", 0.0) for it in res_list]
            tabla.insert("", "end", text="  Área con datos",
                         values=[_fmt(v, "ha") for v in tot] + [f"{tot[-1] - tot[0]:+,.2f} ha"])

    # ── Interfaz ─────────────────────────────────────────────────────────────
    der = T.encabezado(root_frame, NOMBRE, "Evolución del cambio climático a través de los años", ACENTO)
    lbl_info = tk.Label(der, text="Esperando datos...", bg=T.SURFACE, fg=T.MUTED, font=(T.FUENTE, 9, "italic"))
    lbl_info.pack(side="right", padx=18)

    set_estado = T.barra_estado(root_frame)

    body = tk.Frame(root_frame, bg=T.BG)
    body.pack(fill="both", expand=True, padx=14, pady=12)

    barra_controles = tk.Frame(body, bg=T.BG)
    barra_controles.pack(fill="x", pady=(0, 10))

    def cambiar_vista():
        # El panel de temperatura solo se muestra en su vista
        if estado["vista"].get() == "temperatura":
            barra_temp.pack(fill="x", pady=(0, 10), after=barra_controles)
            texto_frame.pack(fill="x", pady=(10, 0), after=paned)
        else:
            barra_temp.pack_forget()
            texto_frame.pack_forget()
        actualizar_todo()

    T.selector_segmentado(
        barra_controles,
        [("evolucion", "Evolución por clase"), ("escala", "Escala de colores"), ("temperatura", "Cambio de temperatura")],
        estado["vista"], ACENTO, cambiar_vista).pack(side="left")

    T.selector_segmentado(
        barra_controles,
        [("pct_datos", "% área con datos"), ("pct_imagen", "% imagen"), ("ha", "Hectáreas")],
        estado["metrica"], ACENTO, actualizar_todo).pack(side="right")
    tk.Label(barra_controles, text="Métrica:", bg=T.BG, fg=T.SUBTEXT, font=(T.FUENTE, 9)).pack(side="right", padx=6)

    # Controles de temperatura
    barra_temp = tk.Frame(body, bg=T.CARD, padx=10, pady=8)
    for etiqueta, var in (("T mín de la escala (azul) °C:", v_tmin), ("T máx de la escala (rojo) °C:", v_tmax),
                          ("Clase caliente:", v_clase)):
        tk.Label(barra_temp, text=etiqueta, bg=T.CARD, fg=T.SUBTEXT, font=(T.FUENTE, 9)).pack(side="left", padx=(8, 4))
        tk.Entry(barra_temp, textvariable=var, width=7, bg=T.BG, fg=T.TEXT, insertbackground=T.TEXT,
                 relief="flat", font=(T.FUENTE, 9)).pack(side="left", ipady=3)
        var.trace_add("write", lambda *_: estado["vista"].get() == "temperatura" and dibujar())

    paned = tk.PanedWindow(body, orient=tk.VERTICAL, bg=T.BG, sashwidth=6, sashrelief="flat")
    paned.pack(fill="both", expand=True)

    grafica = tk.Canvas(paned, bg=T.CARD, highlightthickness=1, highlightbackground=T.BORDER)
    paned.add(grafica, stretch="always", minsize=250)
    grafica.bind("<Configure>", dibujar)

    frame_tabla = tk.Frame(paned, bg=T.BG)
    paned.add(frame_tabla, stretch="never", minsize=130)
    marco_tabla = tk.Frame(frame_tabla, bg=T.BORDER, padx=1, pady=1)
    marco_tabla.pack(fill="both", expand=True)
    scroll = ttk.Scrollbar(marco_tabla, orient="vertical")
    tabla = ttk.Treeview(marco_tabla, show="tree headings", style="App.Treeview", yscrollcommand=scroll.set)
    scroll.config(command=tabla.yview)
    scroll.pack(side="right", fill="y")
    tabla.pack(side="left", fill="both", expand=True)
    tabla.heading("#0", text="CLASE AGRUPADA", anchor="w")
    tabla.column("#0", width=150, anchor="w")

    # Texto del análisis de temperatura
    texto_frame = tk.Frame(body, bg=T.BORDER, padx=1, pady=1)
    texto = tk.Text(texto_frame, height=14, bg=T.CARD, fg=T.TEXT, relief="flat", wrap="word",
                    font=(T.FUENTE, 10), padx=12, pady=10)
    texto.pack(fill="both", expand=True)
    texto.configure(state="disabled")

    return {
        "nombre": NOMBRE,
        "frame": root_frame,
        "get_image": lambda: None,
        "set_image": lambda img: messagebox.showinfo("Info", "Este visualizador no recibe imágenes, sino resultados."),
        "set_resultados": set_resultados,
        "get_resultados": get_resultados,
    }
