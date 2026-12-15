# =============================================================================
#  visualizador_niveles.py
#  Segmentación por niveles de color con soporte para múltiples imágenes.
# =============================================================================
import csv
import os
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import numpy as np
from PIL import Image

import tema as T
import niveles_color as N

NOMBRE = "Niveles de color"
ACENTO = "#14B8A6"
ACENTO_HOVER = "#2DD4BF"
PREFIJO = "NIV"

def _hex(rgb):
    return "#%02x%02x%02x" % tuple(int(c) for c in rgb)

def crear_ventana(master, conectores=None):
    conectores = conectores or []
    T.configurar_estilos(ACENTO)
    T.estilo_botones(PREFIJO, ACENTO, ACENTO_HOVER)

    estado = {
        "imagenes": [], # [{"nombre": str, "original": PIL, "rgb": np, "res": dict, "seg": PIL}]
        "actual": -1,
        "sel": None, 
        "cache_resaltado": {}, 
        "after": None,
        "swatches": [],
    }

    v_niveles = tk.IntVar(value=7)
    v_brillo = tk.IntVar(value=40)
    v_sat = tk.IntVar(value=60)
    v_suav = tk.StringVar(value="3×3")
    v_vista = tk.StringVar(value="seg")
    v_nombres = tk.StringVar(value="TWI, TWI, TVI, TVI, TVI, IST, IST")
    v_modo_ha = tk.StringVar(value="resolucion")   # "resolucion" (m/píxel) o "area" (ha conocidas)
    v_valor_ha = tk.StringVar(value="30")           # 30 m = píxel Landsat

    root_frame = tk.Frame(master, bg=T.BG)

    # ── Lógica ───────────────────────────────────────────────────────────────
    def programar(*_):
        if estado["after"]:
            root_frame.after_cancel(estado["after"])
        estado["after"] = root_frame.after(150, recalcular_todo)

    def recalcular_todo():
        estado["after"] = None
        if not estado["imagenes"]:
            return
        
        t0 = time.perf_counter()
        nombres_list = [s.strip() for s in v_nombres.get().split(",")]
        
        for img in estado["imagenes"]:
            if img["rgb"] is None:
                continue
            res = N.analizar(img["rgb"], v_niveles.get(), v_brillo.get(),
                             v_sat.get(), v_suav.get(), nombres=nombres_list)
            N.agregar_hectareas(res, v_modo_ha.get(), v_valor_ha.get())
            img["res"] = res
            img["seg"] = Image.fromarray(N.imagen_segmentada(res), "RGB").convert("RGBA")
            
        estado["cache_resaltado"] = {}
        if estado["sel"] is not None and estado["sel"] >= len(estado["imagenes"][estado["actual"]]["res"]["niveles"]):
            estado["sel"] = None
            
        ms = (time.perf_counter() - t0) * 1000
        
        if estado["actual"] >= 0:
            actualizar_vista_actual()
            
        set_estado(f"{len(estado['imagenes'])} imágenes analizadas en {ms:.0f} ms")

    def actualizar_vista_actual():
        idx = estado["actual"]
        if idx < 0 or idx >= len(estado["imagenes"]):
            return
        img = estado["imagenes"][idx]
        if "res" not in img:
            return
            
        llenar_resumen(img["res"])
        llenar_tabla(img["res"])
        llenar_leyenda(img["res"])
        dibujar_grafica(img["res"])
        redibujar()
        
        lista_img.selection_clear(0, tk.END)
        lista_img.selection_set(idx)
        v_nombre_img.set(img["nombre"])

    def cargar_desde_archivo():
        ruta = filedialog.askopenfilename(
            title="Añadir mapa en pseudocolor",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp *.webp *.tif *.tiff"),
                       ("Todos", "*.*")])
        if not ruta:
            return
        try:
            img_pil = Image.open(ruta).convert("RGBA")
            negro = Image.new("RGBA", img_pil.size, (0, 0, 0, 255))
            rgb = np.asarray(Image.alpha_composite(negro, img_pil).convert("RGB"))
            
            nuevo = {
                "nombre": os.path.basename(ruta),
                "original": img_pil,
                "rgb": rgb
            }
            estado["imagenes"].append(nuevo)
            estado["actual"] = len(estado["imagenes"]) - 1
            actualizar_lista()
            recalcular_todo()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la imagen:\n{e}")

    def actualizar_lista():
        lista_img.delete(0, tk.END)
        for img in estado["imagenes"]:
            lista_img.insert(tk.END, img["nombre"])
        if estado["actual"] >= 0:
            lista_img.selection_set(estado["actual"])

    def al_seleccionar_lista(event):
        sel = lista_img.curselection()
        if sel:
            estado["actual"] = sel[0]
            actualizar_vista_actual()

    def al_cambiar_nombre(*_):
        idx = estado["actual"]
        if 0 <= idx < len(estado["imagenes"]):
            nuevo_nombre = v_nombre_img.get()
            estado["imagenes"][idx]["nombre"] = nuevo_nombre
            actualizar_lista()
            lista_img.selection_set(idx)

    def imagen_vista():
        if estado["actual"] < 0: return None
        img = estado["imagenes"][estado["actual"]]
        vista = v_vista.get()
        
        if vista == "original":
            return img["original"]
        if vista == "resaltar" and "res" in img:
            res = img["res"]
            if estado["sel"] is None:
                estado["sel"] = max(res["niveles"], key=lambda n: n["pixeles"])["indice"]
                marcar_seleccion()
            i = estado["sel"]
            cache_key = f"{estado['actual']}_{i}"
            if cache_key not in estado["cache_resaltado"]:
                arr = N.imagen_resaltada(img["rgb"], res, i)
                estado["cache_resaltado"][cache_key] = Image.fromarray(arr, "RGB")
            return estado["cache_resaltado"][cache_key]
            
        return img.get("seg", img["original"])

    def redibujar(*_):
        img = imagen_vista()
        if img is None: return
        T.dibujar_en_lienzo(lienzo, img)
        
        if v_vista.get() == "resaltar" and estado["sel"] is not None and estado["actual"] >= 0:
            nv = estado["imagenes"][estado["actual"]]["res"]["niveles"][estado["sel"]]
            vista_lbl.configure(text=f"{nv['nombre']} · {nv['pixeles']:,} px · {nv['pct_datos']:.2f} %")
        else:
            vista_lbl.configure(text="")

    def seleccionar_nivel(i):
        estado["sel"] = i
        v_vista.set("resaltar")
        selector.repintar()
        marcar_seleccion()
        dibujar_grafica(estado["imagenes"][estado["actual"]]["res"])
        redibujar()

    # ── API ──────────────────────────────────────────────────────────────────
    def get_image():
        if estado["actual"] >= 0:
            return estado["imagenes"][estado["actual"]].get("seg")
        return None

    def set_image(pil_img):
        img_pil = pil_img.convert("RGBA")
        negro = Image.new("RGBA", img_pil.size, (0, 0, 0, 255))
        rgb = np.asarray(Image.alpha_composite(negro, img_pil).convert("RGB"))
        nuevo = {
            "nombre": f"Recibida {len(estado['imagenes'])+1}",
            "original": img_pil,
            "rgb": rgb
        }
        estado["imagenes"].append(nuevo)
        estado["actual"] = len(estado["imagenes"]) - 1
        actualizar_lista()
        recalcular_todo()

    # ── Acciones ─────────────────────────────────────────────────────────────
    def guardar():
        img = get_image()
        if img is None:
            messagebox.showinfo("Sin imagen", "Selecciona una imagen primero.")
            return
        ruta = filedialog.asksaveasfilename(defaultextension=".png", initialfile="segmentada.png",
                                            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")])
        if ruta:
            imagen_vista().convert("RGB").save(ruta)
            set_estado(f"Imagen guardada en {ruta}", T.OK)

    def exportar_csv():
        if not estado["imagenes"]:
            messagebox.showinfo("Sin datos", "No hay imágenes cargadas.")
            return
        ruta = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="niveles.csv",
                                            filetypes=[("CSV", "*.csv")])
        if not ruta: return
        with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            for img in estado["imagenes"]:
                if "res" in img:
                    w.writerow([f"--- {img['nombre']} ---"])
                    w.writerows(N.filas_csv(img["res"]))
                    w.writerow([])
        set_estado(f"Resultados exportados a {ruta}", T.OK)

    def enviar(nombre_destino):
        destino = next((c for c in conectores if c["nombre"] == nombre_destino), None)
        if not destino: return
        
        if nombre_destino == "Comparación":
            datos = [{"nombre": img["nombre"], "res": img["res"]} for img in estado["imagenes"] if "res" in img]
            if not datos:
                messagebox.showinfo("Sin datos", "No hay imágenes analizadas.")
                return
            # AQUI ESTABA EL ERROR: hasattr busca atributos de objeto, no llaves de diccionario
            if "set_resultados" in destino["api"]:
                destino["api"]["set_resultados"](datos)
                mostrar = destino.get("mostrar")
                if callable(mostrar): mostrar()
                set_estado(f"Resultados de {len(datos)} imágenes enviados a Comparación", T.OK)
            else:
                messagebox.showerror("Error", "El destino no acepta resultados.")
        else:
            img = get_image()
            if img is None:
                messagebox.showinfo("Sin resultado", "Selecciona una imagen primero.")
                return
            destino["api"]["set_image"](img.copy())
            mostrar = destino.get("mostrar")
            if callable(mostrar): mostrar()
            set_estado(f"Imagen segmentada enviada a «{nombre_destino}»", T.OK)

    # ── Interfaz ─────────────────────────────────────────────────────────────
    der = T.encabezado(root_frame, NOMBRE, "Segmentación multitemporal", ACENTO)
    ttk.Button(der, text="⊕  Añadir imagen", style=f"{PREFIJO}.Primario.TButton",
               command=cargar_desde_archivo).pack(side="right", padx=4)
    ttk.Button(der, text="↓  Guardar imagen", style=f"{PREFIJO}.Secundario.TButton",
               command=guardar).pack(side="right", padx=4)
    ttk.Button(der, text="⇩  Exportar CSV", style=f"{PREFIJO}.Secundario.TButton",
               command=exportar_csv).pack(side="right", padx=4)

    T.barra_conexion(root_frame, conectores, ACENTO, PREFIJO, enviar)
    set_estado = T.barra_estado(root_frame)

    body = tk.Frame(root_frame, bg=T.BG)
    body.pack(fill="both", expand=True)

    derecha = tk.Frame(body, bg=T.PANEL, width=460)
    derecha.pack(side="right", fill="y")
    derecha.pack_propagate(False)
    tk.Frame(body, bg=T.BORDER, width=1).pack(side="right", fill="y")

    izquierda = tk.Frame(body, bg=T.BG)
    izquierda.pack(side="left", fill="both", expand=True, padx=14, pady=12)

    barra_vista = tk.Frame(izquierda, bg=T.BG)
    barra_vista.pack(fill="x")
    selector = T.selector_segmentado(
        barra_vista,
        [("original", "Original"), ("seg", "Segmentada"), ("resaltar", "Resaltar nivel")],
        v_vista, ACENTO, redibujar)
    selector.pack(side="left")
    vista_lbl = tk.Label(barra_vista, text="", bg=T.BG, fg=T.SUBTEXT, font=(T.FUENTE, 9))
    vista_lbl.pack(side="left", padx=12)

    lienzo = T.lienzo_imagen(izquierda, "Añade imágenes para comenzar el análisis")
    lienzo.pack(fill="both", expand=True, pady=(10, 0))
    lienzo.bind("<Configure>", redibujar, add="+")

    exterior, panel = T.panel_con_scroll(derecha)
    exterior.pack(fill="both", expand=True)

    # -- Lista de imágenes cargadas
    T.seccion(panel, "IMÁGENES CARGADAS", ACENTO)
    lista_img = tk.Listbox(panel, bg=T.BG, fg=T.TEXT, selectbackground=T.CARD_HI, 
                           selectforeground=T.TEXT, relief="flat", font=(T.FUENTE, 9), height=4)
    lista_img.pack(fill="x", padx=14, pady=(4, 6))
    lista_img.bind("<<ListboxSelect>>", al_seleccionar_lista)

    v_nombre_img = tk.StringVar()
    v_nombre_img.trace_add("write", al_cambiar_nombre)
    tk.Label(panel, text="Nombre para comparación (ej. 2019):", bg=T.PANEL, fg=T.MUTED, font=(T.FUENTE, 8)).pack(anchor="w", padx=14)
    entry_nombre = tk.Entry(panel, textvariable=v_nombre_img, bg=T.CARD, fg=T.TEXT, 
                            insertbackground=T.TEXT, relief="flat", font=(T.FUENTE, 9))
    entry_nombre.pack(fill="x", padx=14, pady=(2, 10), ipady=4)

    # -- Parámetros
    T.seccion(panel, "PARÁMETROS", ACENTO)
    T.tarjeta_slider(panel, "Número de niveles", v_niveles, 2, 12, ACENTO, programar, fmt="d")
    T.tarjeta_slider(panel, "Umbral de fondo (brillo mínimo)", v_brillo, 0, 120, ACENTO, programar, fmt="d")
    T.tarjeta_slider(panel, "Saturación mínima (descarta grises)", v_sat, 0, 150, ACENTO, programar, fmt="d")
    T.tarjeta_combo(panel, "Suavizado", v_suav, list(N.SUAVIZADOS), programar)
    v_suav.trace_add("write", programar)

    card = tk.Frame(panel, bg=T.CARD, padx=12, pady=9)
    card.pack(fill="x", padx=14, pady=3)
    tk.Label(card, text="Nombres de niveles (separados por coma)", bg=T.CARD, fg=T.TEXT, font=(T.FUENTE, 9)).pack(anchor="w")
    entry_nombres = tk.Entry(card, textvariable=v_nombres, bg=T.BG, fg=T.TEXT, insertbackground=T.TEXT, relief="flat", font=(T.FUENTE, 9))
    entry_nombres.pack(fill="x", pady=(6, 0), ipady=4)
    v_nombres.trace_add("write", programar)

    # -- Conversión a hectáreas
    T.seccion(panel, "CONVERSIÓN PÍXELES → HECTÁREAS", ACENTO)
    card_ha = tk.Frame(panel, bg=T.CARD, padx=12, pady=9)
    card_ha.pack(fill="x", padx=14, pady=3)
    lbl_ha_valor = tk.Label(card_ha, text="", bg=T.CARD, fg=T.TEXT, font=(T.FUENTE, 9))
    lbl_ha_info = tk.Label(card_ha, text="", bg=T.CARD, fg=T.SUBTEXT, font=(T.FUENTE, 8),
                           justify="left", wraplength=400)

    def cambiar_modo_ha():
        if v_modo_ha.get() == "resolucion":
            lbl_ha_valor.configure(text="Tamaño del píxel en el terreno (metros):")
            v_valor_ha.set("30")
        else:
            lbl_ha_valor.configure(text="Área real de la zona con datos (hectáreas):")
            v_valor_ha.set("1000")
        programar()

    T.selector_segmentado(card_ha, [("resolucion", "Por resolución (m/px)"), ("area", "Por área conocida (ha)")],
                          v_modo_ha, ACENTO, cambiar_modo_ha, bg=T.CARD).pack(anchor="w")
    lbl_ha_valor.configure(text="Tamaño del píxel en el terreno (metros):")
    lbl_ha_valor.pack(anchor="w", pady=(8, 0))
    tk.Entry(card_ha, textvariable=v_valor_ha, bg=T.BG, fg=T.TEXT, insertbackground=T.TEXT,
             relief="flat", font=(T.FUENTE, 9)).pack(fill="x", pady=(4, 4), ipady=4)
    lbl_ha_info.pack(anchor="w")
    v_valor_ha.trace_add("write", programar)

    # -- Resumen
    T.seccion(panel, "RESUMEN", ACENTO)
    resumen = tk.Frame(panel, bg=T.PANEL)
    resumen.pack(fill="x", padx=14)
    chips = {}
    for col, clave in enumerate(("datos", "fondo", "dominante")):
        c = tk.Frame(resumen, bg=T.CARD, padx=10, pady=8)
        c.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 4, 0))
        resumen.columnconfigure(col, weight=1, uniform="chips")
        titulo = tk.Label(c, text="", bg=T.CARD, fg=T.MUTED, font=(T.FUENTE, 7, "bold"))
        titulo.pack(anchor="w")
        valor = tk.Label(c, text="—", bg=T.CARD, fg=T.TEXT, font=(T.FUENTE, 12, "bold"))
        valor.pack(anchor="w")
        sub = tk.Label(c, text="", bg=T.CARD, fg=T.SUBTEXT, font=(T.FUENTE, 8))
        sub.pack(anchor="w")
        chips[clave] = (titulo, valor, sub)
    chips["datos"][0].configure(text="ÁREA CON DATOS")
    chips["fondo"][0].configure(text="FONDO / SIN DATO")
    chips["dominante"][0].configure(text="NIVEL DOMINANTE")

    def llenar_resumen(res):
        t = res["total"]
        chips["datos"][1].configure(text=f"{res['px_datos']:,} px")
        chips["datos"][2].configure(text=f"{res.get('ha_datos', 0):,.2f} ha · {100 * res['px_datos'] / t:.2f} %")
        ha_px = res.get("ha_px", 0.0)
        lbl_ha_info.configure(text=(
            f"1 píxel = {ha_px * 10000:,.2f} m² = {ha_px:.6f} ha   ·   "
            f"1 ha = {1 / ha_px:,.1f} píxeles\n"
            f"Área con datos: {res['px_datos']:,} px × {ha_px:.6f} = {res.get('ha_datos', 0):,.2f} ha"
            if ha_px else "Introduce un valor mayor que 0 para convertir a hectáreas."))
        chips["fondo"][1].configure(text=f"{res['px_fondo']:,} px")
        chips["fondo"][2].configure(text=f"{100 * res['px_fondo'] / t:.2f} % de la imagen")
        if res["px_datos"]:
            dom = max(res["niveles"], key=lambda n: n["pixeles"])
            chips["dominante"][1].configure(text=dom["nombre"], fg=_hex(dom["color"]), font=(T.FUENTE, 12, "bold"))
            chips["dominante"][2].configure(text=f"{dom['pct_datos']:.2f} % del área con datos")
        else:
            chips["dominante"][1].configure(text="—", fg=T.TEXT)
            chips["dominante"][2].configure(text="")

    # -- Tabla
    T.seccion(panel, "RESULTADOS POR NIVEL", ACENTO)
    marco_tabla = tk.Frame(panel, bg=T.BORDER, padx=1, pady=1)
    marco_tabla.pack(fill="x", padx=14)
    tabla = ttk.Treeview(marco_tabla, columns=("px", "ha", "pi", "pd"), show="tree headings",
                         style="App.Treeview", height=8, selectmode="browse")
    tabla.heading("#0", text="NIVEL / COLOR", anchor="w")
    tabla.heading("px", text="ÁREA (px)", anchor="e")
    tabla.heading("ha", text="HECTÁREAS", anchor="e")
    tabla.heading("pi", text="% IMAGEN", anchor="e")
    tabla.heading("pd", text="% CON DATOS", anchor="e")
    tabla.column("#0", width=110, anchor="w", stretch=True)
    tabla.column("px", width=72, anchor="e", stretch=False)
    tabla.column("ha", width=78, anchor="e", stretch=False)
    tabla.column("pi", width=66, anchor="e", stretch=False)
    tabla.column("pd", width=80, anchor="e", stretch=False)
    tabla.tag_configure("extra", foreground=T.SUBTEXT)
    tabla.tag_configure("total", foreground=T.TEXT, font=(T.FUENTE, 9, "bold"))
    tabla.pack(fill="x")

    def llenar_tabla(res):
        tabla.delete(*tabla.get_children())
        estado["swatches"] = []
        for nv in res["niveles"]:
            sw = tk.PhotoImage(width=14, height=14)
            sw.put(_hex(nv["color"]), to=(0, 0, 14, 14))
            estado["swatches"].append(sw)
            tabla.insert("", "end", iid=str(nv["indice"]), image=sw,
                         text=f"  {nv['numero']}. {nv['nombre']}",
                         values=(f"{nv['pixeles']:,}", f"{nv.get('ha', 0):,.2f}", f"{nv['pct_imagen']:.2f} %", f"{nv['pct_datos']:.2f} %"))
        t = res["total"]
        ha_px = res.get("ha_px", 0.0)
        tabla.insert("", "end", iid="sin_color", text="      Sin color", tags=("extra",), values=(f"{res['px_sin_color']:,}", f"{res['px_sin_color'] * ha_px:,.2f}", f"{100*res['px_sin_color']/t:.2f} %", "—"))
        tabla.insert("", "end", iid="fondo", text="      Fondo / sin dato", tags=("extra",), values=(f"{res['px_fondo']:,}", f"{res['px_fondo'] * ha_px:,.2f}", f"{100*res['px_fondo']/t:.2f} %", "—"))
        tabla.insert("", "end", iid="total", text="      TOTAL", tags=("total",), values=(f"{t:,}", f"{t * ha_px:,.2f}", "100.00 %", "100.00 %" if res["px_datos"] else "—"))
        tabla.configure(height=len(res["niveles"]) + 3)
        marcar_seleccion()

    def marcar_seleccion():
        if estado["sel"] is not None and tabla.exists(str(estado["sel"])):
            if tabla.selection() != (str(estado["sel"]),):
                tabla.selection_set(str(estado["sel"]))
        elif tabla.selection():
            tabla.selection_remove(*tabla.selection())

    def al_elegir_fila(_):
        sel = tabla.selection()
        if sel and sel[0].isdigit() and int(sel[0]) != estado["sel"]:
            seleccionar_nivel(int(sel[0]))
    tabla.bind("<<TreeviewSelect>>", al_elegir_fila)

    # -- Leyenda
    T.seccion(panel, "LEYENDA  (QUÉ SIGNIFICA CADA COLOR)", ACENTO)
    marco_leyenda = tk.Frame(panel, bg=T.PANEL)
    marco_leyenda.pack(fill="x", padx=14)

    def llenar_leyenda(res):
        for w in marco_leyenda.winfo_children():
            w.destroy()
        # Barra de escala azul → rojo
        barra = tk.Canvas(marco_leyenda, bg=T.PANEL, height=34, highlightthickness=0)
        barra.pack(fill="x", pady=(0, 6))
        niveles = res["niveles"]

        def pintar_barra(_=None):
            barra.delete("all")
            ancho = max(barra.winfo_width(), 300)
            w = ancho / len(niveles)
            for k, nv in enumerate(niveles):
                barra.create_rectangle(k * w, 0, (k + 1) * w, 18, fill=_hex(nv["color"]), outline=T.PANEL)
                barra.create_text(k * w + w / 2, 9, text=str(nv["numero"]), fill="black", font=(T.FUENTE, 8, "bold"))
            barra.create_text(0, 27, anchor="w", text="◀ BAJO (frío / húmedo)", fill=T.SUBTEXT, font=(T.FUENTE, 7, "bold"))
            barra.create_text(ancho, 27, anchor="e", text="ALTO (caliente) ▶", fill=T.SUBTEXT, font=(T.FUENTE, 7, "bold"))
        barra.bind("<Configure>", pintar_barra)
        pintar_barra()

        for fila in N.leyenda(res):
            f = tk.Frame(marco_leyenda, bg=T.CARD, padx=8, pady=5)
            f.pack(fill="x", pady=1)
            tk.Frame(f, bg=_hex(fila["color"]), width=16, height=16).pack(side="left", padx=(0, 8))
            txt = tk.Frame(f, bg=T.CARD)
            txt.pack(side="left", fill="x", expand=True)
            tk.Label(txt, text=f"{fila['numero']}. {fila['color_nombre']}  ·  {fila['nombre']}  ·  {fila['intensidad']}  ({fila['rango']})",
                     bg=T.CARD, fg=T.TEXT, font=(T.FUENTE, 8, "bold"), anchor="w").pack(fill="x")
            tk.Label(txt, text=fila["significado"], bg=T.CARD, fg=T.SUBTEXT, font=(T.FUENTE, 8),
                     anchor="w", justify="left", wraplength=360).pack(fill="x")
        f = tk.Frame(marco_leyenda, bg=T.CARD, padx=8, pady=5)
        f.pack(fill="x", pady=1)
        tk.Frame(f, bg=_hex(N.COLOR_SIN_COLOR), width=16, height=16).pack(side="left", padx=(0, 8))
        tk.Label(f, text="Gris: sin color (nubes, blancos, texto)", bg=T.CARD, fg=T.SUBTEXT, font=(T.FUENTE, 8)).pack(side="left")
        f = tk.Frame(marco_leyenda, bg=T.CARD, padx=8, pady=5)
        f.pack(fill="x", pady=1)
        tk.Frame(f, bg=_hex(N.COLOR_FONDO), width=16, height=16, highlightthickness=1,
                 highlightbackground=T.BORDER).pack(side="left", padx=(0, 8))
        tk.Label(f, text="Negro: fondo / sin dato (no se cuenta en el área)", bg=T.CARD, fg=T.SUBTEXT, font=(T.FUENTE, 8)).pack(side="left")

    # -- Gráfica
    T.seccion(panel, "DISTRIBUCIÓN  (% DEL ÁREA CON DATOS)", ACENTO)
    grafica = tk.Canvas(panel, bg=T.CARD, highlightthickness=0, height=180)
    grafica.pack(fill="x", padx=14)

    def dibujar_grafica(res):
        grafica.delete("all")
        if res is None: return
        niveles = res["niveles"]
        fila_h, margen = 22, 10
        alto = margen * 2 + fila_h * len(niveles)
        grafica.configure(height=alto)
        ancho = max(grafica.winfo_width(), 300)
        x_barra, x_fin = 108, ancho - 62
        maximo = max((n["pct_datos"] for n in niveles), default=0) or 1
        for k, nv in enumerate(niveles):
            y = margen + k * fila_h
            seleccionado = nv["indice"] == estado["sel"]
            tag = f"nivel{nv['indice']}"
            if seleccionado:
                grafica.create_rectangle(0, y, ancho, y + fila_h, fill=T.CARD_HI, outline="", tags=tag)
            grafica.create_text(10, y + fila_h / 2, anchor="w", text=f"{nv['numero']}. {nv['nombre']}",
                                fill=T.TEXT if seleccionado else T.SUBTEXT, font=(T.FUENTE, 8), tags=tag)
            largo = (x_fin - x_barra) * nv["pct_datos"] / maximo
            grafica.create_rectangle(x_barra, y + 5, x_barra + max(largo, 1), y + fila_h - 5,
                                     fill=_hex(nv["color"]), outline="", tags=tag)
            grafica.create_text(ancho - 8, y + fila_h / 2, anchor="e", text=f"{nv['pct_datos']:.1f} %",
                                fill=T.TEXT, font=(T.FUENTE, 8, "bold"), tags=tag)
            grafica.tag_bind(tag, "<Button-1>", lambda e, i=nv["indice"]: seleccionar_nivel(i))
            grafica.tag_bind(tag, "<Enter>", lambda e: grafica.configure(cursor="hand2"))
            grafica.tag_bind(tag, "<Leave>", lambda e: grafica.configure(cursor=""))
    grafica.bind("<Configure>", lambda e: dibujar_grafica(estado["imagenes"][estado["actual"]]["res"]) if estado["actual"] >= 0 else None)

    return {
        "nombre": NOMBRE,
        "frame": root_frame,
        "get_image": get_image,
        "set_image": set_image,
    }