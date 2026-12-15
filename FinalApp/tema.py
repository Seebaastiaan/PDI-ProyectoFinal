# =============================================================================
#  tema.py
#  Identidad visual compartida por TODOS los visualizadores.
#
#  Antes cada ventana repetía su propia paleta, sus estilos ttk y la misma
#  barra de "Enviar a…" copiada y pegada. Ahora todo eso vive aquí:
#    - Paleta de colores y tipografías
#    - configurar_estilos(): registra los estilos ttk UNA sola vez
#    - Constructores de piezas de interfaz reutilizables (encabezado, barra
#      de conexión, panel con scroll, tarjetas de controles, barra de estado…)
# =============================================================================
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

# ── Paleta ───────────────────────────────────────────────────────────────────
BG       = "#0B0E14"   # fondo general
SURFACE  = "#11151F"   # barras (encabezado, estado)
PANEL    = "#161B27"   # paneles laterales
CARD     = "#1C2230"   # tarjetas de controles
CARD_HI  = "#232A3B"   # tarjeta con hover / seleccionada
BORDER   = "#2A3142"
TEXT     = "#E6EAF2"
SUBTEXT  = "#8A93A6"
MUTED    = "#5B6478"
OK       = "#3DDC97"
WARN     = "#F5A524"

FUENTE = "Segoe UI"
MONO   = "Consolas"

_estilos_registrados = False


def configurar_estilos(acento="#4F8CFF"):
    """Registra los estilos ttk compartidos. Es seguro llamarla varias veces."""
    global _estilos_registrados
    style = ttk.Style()
        # Notebook (pestañas superiores)
    style.configure("App.TNotebook", background=BG, borderwidth=0, tabmargins=[0, 0, 0, 0])
    style.configure("App.TNotebook.Tab", background=SURFACE, foreground=SUBTEXT,
                    padding=[12, 6], font=(FUENTE, 9, "bold"), borderwidth=0)
    style.map("App.TNotebook.Tab",
              background=[("selected", PANEL)],
              foreground=[("selected", TEXT)])
    if not _estilos_registrados:
        style.theme_use("clam")
        _estilos_registrados = True

    style.configure("App.TFrame", background=BG)

    # Scrollbar delgada, sin flechas (layout propio: solo canal + barra)
    style.layout("App.Vertical.TScrollbar", [
        ("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
            ("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]})])
    style.configure("App.Vertical.TScrollbar", background=BORDER, troughcolor=PANEL,
                    bordercolor=PANEL, lightcolor=BORDER, darkcolor=BORDER,
                    gripcount=0, arrowsize=8, borderwidth=0)
    style.map("App.Vertical.TScrollbar", background=[("active", MUTED), ("!active", BORDER)])

    # Combobox
    style.configure("App.TCombobox", fieldbackground=BG, background=BORDER,
                    foreground=TEXT, arrowcolor=TEXT, bordercolor=BORDER,
                    lightcolor=BORDER, darkcolor=BORDER)
    style.map("App.TCombobox", fieldbackground=[("readonly", BG)],
              foreground=[("readonly", TEXT)], selectbackground=[("readonly", BG)],
              selectforeground=[("readonly", TEXT)])

    # Radiobuttons y checkbuttons

    # Tabla (Treeview)
    style.configure("App.Treeview", background=CARD, fieldbackground=CARD,
                    foreground=TEXT, rowheight=26, borderwidth=0, font=(FUENTE, 9),
                    bordercolor=CARD, lightcolor=CARD, darkcolor=CARD)
    style.map("App.Treeview", background=[("selected", CARD_HI)],
              foreground=[("selected", TEXT)])
    style.configure("App.Treeview.Heading", background=PANEL, foreground=SUBTEXT,
                    font=(FUENTE, 8, "bold"), borderwidth=0, relief="flat")
    style.map("App.Treeview.Heading", background=[("active", PANEL)])
    # Notebook (pestañas superiores y sub-pestañas)
    # Notebook (pestañas superiores)
    style.configure("App.TNotebook", background=BG, borderwidth=0, tabmargins=[0, 0, 0, 0])
    style.configure("App.TNotebook.Tab", background=SURFACE, foreground=SUBTEXT,
                    padding=[12, 6], font=(FUENTE, 9, "bold"), borderwidth=0)
    style.map("App.TNotebook.Tab",
              background=[("selected", PANEL)],
              foreground=[("selected", TEXT)])

_prefijo_por_acento = {}


def _prefijo(acento):
    return _prefijo_por_acento.get(acento, "App")


def estilo_botones(prefijo, acento, acento_hover):
    """Crea los estilos que dependen del color de acento de cada ventana:
    botones, sliders y radiobuttons (así cada ventana conserva su color)."""
    style = ttk.Style()
    _prefijo_por_acento[acento] = prefijo
    style.configure(f"{prefijo}.Horizontal.TScale", background=acento, troughcolor=BORDER,
                    bordercolor=CARD, lightcolor=acento, darkcolor=acento,
                    gripcount=0, sliderlength=14, borderwidth=0)
    style.map(f"{prefijo}.Horizontal.TScale",
              background=[("pressed", acento_hover), ("active", acento_hover), ("!active", acento)],
              lightcolor=[("active", acento_hover)], darkcolor=[("active", acento_hover)])
    style.configure(f"{prefijo}.TRadiobutton", background=CARD, foreground=TEXT,
                    font=(FUENTE, 9), indicatorcolor=BG, indicatorbackground=BG)
    style.map(f"{prefijo}.TRadiobutton", background=[("active", CARD)],
              indicatorcolor=[("selected", acento), ("!selected", BG)])
    style.configure(f"{prefijo}.Primario.TButton", background=acento, foreground="white",
                    font=(FUENTE, 9, "bold"), borderwidth=0, relief="flat", padding=[14, 7])
    style.map(f"{prefijo}.Primario.TButton", background=[("active", acento_hover)])
    style.configure(f"{prefijo}.Secundario.TButton", background=CARD, foreground=TEXT,
                    font=(FUENTE, 9), borderwidth=0, relief="flat", padding=[12, 7])
    style.map(f"{prefijo}.Secundario.TButton", background=[("active", CARD_HI)])
    style.configure(f"{prefijo}.Enviar.TButton", background="#123528", foreground=OK,
                    font=(FUENTE, 9, "bold"), borderwidth=0, relief="flat", padding=[12, 6])
    style.map(f"{prefijo}.Enviar.TButton", background=[("active", "#17452F")])


# ── Piezas de interfaz ───────────────────────────────────────────────────────
def encabezado(parent, titulo, subtitulo, acento):
    """Barra superior con título. Devuelve el frame derecho para poner botones."""
    bar = tk.Frame(parent, bg=SURFACE, height=58)
    bar.pack(fill="x")
    bar.pack_propagate(False)
    tk.Frame(parent, bg=acento, height=2).pack(fill="x")

    izq = tk.Frame(bar, bg=SURFACE)
    izq.pack(side="left", padx=18)
    punto = tk.Canvas(izq, width=12, height=12, bg=SURFACE, highlightthickness=0)
    punto.create_oval(1, 1, 11, 11, fill=acento, outline="")
    punto.pack(side="left", padx=(0, 10))
    textos = tk.Frame(izq, bg=SURFACE)
    textos.pack(side="left")
    tk.Label(textos, text=titulo, bg=SURFACE, fg=TEXT,
             font=(FUENTE, 13, "bold")).pack(anchor="w")
    tk.Label(textos, text=subtitulo, bg=SURFACE, fg=SUBTEXT,
             font=(FUENTE, 8)).pack(anchor="w")

    der = tk.Frame(bar, bg=SURFACE)
    der.pack(side="right", padx=12)
    return der


def barra_conexion(parent, conectores, acento, prefijo, al_enviar):
    """
    Barra "Enviar resultado a: [A] [B]  ➜ Enviar".
    al_enviar(nombre_destino) se llama al presionar el botón.
    """
    if not conectores:
        return None
    v_destino = tk.StringVar(value=conectores[0]["nombre"])
    bar = tk.Frame(parent, bg=PANEL, height=42)
    bar.pack(fill="x")
    bar.pack_propagate(False)
    tk.Frame(parent, bg=BORDER, height=1).pack(fill="x")

    tk.Label(bar, text="ENVIAR RESULTADO A", bg=PANEL, fg=MUTED,
             font=(FUENTE, 8, "bold")).pack(side="left", padx=(18, 10))
    chips = {}

    def pintar():
        for n, chip in chips.items():
            activo = n == v_destino.get()
            chip.configure(bg=acento if activo else CARD, fg="white" if activo else SUBTEXT)

    for c in conectores:
        chip = tk.Label(bar, text=c["nombre"], bg=CARD, fg=SUBTEXT, cursor="hand2",
                        font=(FUENTE, 9, "bold"), padx=14, pady=4)
        chip.pack(side="left", padx=3, pady=8)
        chip.bind("<Button-1>", lambda e, n=c["nombre"]: (v_destino.set(n), pintar()))
        chips[c["nombre"]] = chip
    pintar()

    ttk.Button(bar, text="➜  Enviar", style=f"{prefijo}.Enviar.TButton",
               command=lambda: al_enviar(v_destino.get())).pack(side="right", padx=12, pady=6)
    return v_destino


def barra_estado(parent):
    """Barra inferior de estado. Devuelve una función set_estado(texto, color)."""
    tk.Frame(parent, bg=BORDER, height=1).pack(side="bottom", fill="x")
    bar = tk.Frame(parent, bg=SURFACE, height=26)
    bar.pack(side="bottom", fill="x")
    bar.pack_propagate(False)
    lbl = tk.Label(bar, text="Listo", bg=SURFACE, fg=SUBTEXT, font=(FUENTE, 8), anchor="w")
    lbl.pack(side="left", padx=14)

    def set_estado(texto, color=SUBTEXT):
        lbl.configure(text=texto, fg=color)
    return set_estado


def selector_segmentado(parent, opciones, variable, acento, al_cambiar=None, bg=BG):
    """Control tipo 'pestañas pequeñas': [ Opción1 | Opción2 | ... ]."""
    cont = tk.Frame(parent, bg=BORDER, padx=1, pady=1)
    botones = {}

    def pintar():
        for valor, b in botones.items():
            activo = variable.get() == valor
            b.configure(bg=acento if activo else CARD, fg="white" if activo else SUBTEXT)

    def elegir(valor):
        variable.set(valor)
        pintar()
        if al_cambiar:
            al_cambiar()

    for valor, texto in opciones:
        b = tk.Label(cont, text=texto, bg=CARD, fg=SUBTEXT, cursor="hand2",
                     font=(FUENTE, 9, "bold"), padx=14, pady=5)
        b.pack(side="left", padx=(0, 1))
        b.bind("<Button-1>", lambda e, v=valor: elegir(v))
        botones[valor] = b
    pintar()
    cont.repintar = pintar
    return cont


def panel_con_scroll(parent, bg=PANEL):
    """Frame con scroll vertical. La rueda del mouse funciona sobre cualquier
    tarjeta del panel (y también en Linux, que usa Button-4/5)."""
    outer = tk.Frame(parent, bg=bg)
    canvas = tk.Canvas(outer, bg=bg, highlightthickness=0)
    sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview,
                       style="App.Vertical.TScrollbar")
    canvas.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    inner = tk.Frame(canvas, bg=bg)
    win = canvas.create_window((0, 0), window=inner, anchor="nw")

    canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    def rueda(e):
        if inner.winfo_height() <= canvas.winfo_height():
            return
        if getattr(e, "num", None) == 4:
            paso = -1
        elif getattr(e, "num", None) == 5:
            paso = 1
        else:
            paso = -1 if e.delta > 0 else 1
        canvas.yview_scroll(paso * 2, "units")

    def entrar(_):
        outer.bind_all("<MouseWheel>", rueda)
        outer.bind_all("<Button-4>", rueda)
        outer.bind_all("<Button-5>", rueda)

    def salir(_):
        outer.unbind_all("<MouseWheel>")
        outer.unbind_all("<Button-4>")
        outer.unbind_all("<Button-5>")

    outer.bind("<Enter>", entrar)
    outer.bind("<Leave>", salir)
    return outer, inner


def seccion(parent, texto, acento, bg=PANEL):
    f = tk.Frame(parent, bg=bg)
    f.pack(fill="x", padx=14, pady=(16, 6))
    tk.Label(f, text=texto, bg=bg, fg=acento, font=(FUENTE, 8, "bold")).pack(side="left")
    tk.Frame(f, bg=BORDER, height=1).pack(side="left", fill="x", expand=True, padx=(8, 0))


def _tarjeta(parent):
    card = tk.Frame(parent, bg=CARD, padx=12, pady=9)
    card.pack(fill="x", padx=14, pady=3)
    return card


def tarjeta_slider(parent, etiqueta, variable, lo, hi, acento, al_cambiar, fmt=".2f"):
    card = _tarjeta(parent)
    top = tk.Frame(card, bg=CARD)
    top.pack(fill="x")
    tk.Label(top, text=etiqueta, bg=CARD, fg=TEXT, font=(FUENTE, 9)).pack(side="left")
    val = tk.Label(top, text="", bg=CARD, fg=acento, font=(MONO, 9, "bold"))
    val.pack(side="right")
    ttk.Scale(card, from_=lo, to=hi, variable=variable, orient="horizontal",
              style=f"{_prefijo(acento)}.Horizontal.TScale").pack(fill="x", pady=(6, 0))

    def refrescar(*_):
        try:
            val.configure(text=format(variable.get(), fmt))
        except (tk.TclError, ValueError):
            return
        al_cambiar()
    variable.trace_add("write", refrescar)
    try:
        val.configure(text=format(variable.get(), fmt))
    except (tk.TclError, ValueError):
        pass
    return card


def tarjeta_combo(parent, etiqueta, variable, opciones, al_cambiar):
    card = _tarjeta(parent)
    tk.Label(card, text=etiqueta, bg=CARD, fg=TEXT, font=(FUENTE, 9)).pack(anchor="w")
    cb = ttk.Combobox(card, textvariable=variable, values=opciones, state="readonly",
                      style="App.TCombobox", font=(FUENTE, 9))
    cb.pack(fill="x", pady=(6, 0))
    cb.bind("<<ComboboxSelected>>", lambda e: al_cambiar())
    return card


def tarjeta_radio(parent, etiqueta, variable, opciones, al_cambiar, acento=None):
    card = _tarjeta(parent)
    tk.Label(card, text=etiqueta, bg=CARD, fg=TEXT, font=(FUENTE, 9)).pack(anchor="w", pady=(0, 4))
    fila = tk.Frame(card, bg=CARD)
    fila.pack(fill="x")
    for op in opciones:
        ttk.Radiobutton(fila, text=op, variable=variable, value=op,
                        style=f"{_prefijo(acento)}.TRadiobutton",
                        command=al_cambiar).pack(side="left", padx=(0, 10))
    return card


def lienzo_imagen(parent, mensaje="Abre una imagen para comenzar"):
    """Canvas donde se dibuja la imagen, con mensaje inicial centrado."""
    cv = tk.Canvas(parent, bg=BG, highlightthickness=1, highlightbackground=BORDER)
    cv.mensaje = mensaje

    def placeholder(_=None):
        if not getattr(cv, "tiene_imagen", False):
            cv.delete("all")
            cv.create_text(cv.winfo_width() // 2, cv.winfo_height() // 2, text=mensaje,
                           fill=MUTED, font=(FUENTE, 12))
    cv.bind("<Configure>", placeholder, add="+")
    return cv


def dibujar_en_lienzo(canvas, img):
    """Ajusta la imagen (PIL) al tamaño del canvas y la dibuja centrada."""
    cw = max(canvas.winfo_width(), 50)
    ch = max(canvas.winfo_height(), 50)
    vista = img.copy()
    vista.thumbnail((cw - 24, ch - 24), Image.LANCZOS)
    fondo = Image.new("RGB", vista.size, (11, 14, 20))
    if vista.mode == "RGBA":
        fondo.paste(vista, mask=vista.split()[3])
    else:
        fondo.paste(vista.convert("RGB"))
    canvas.foto = ImageTk.PhotoImage(fondo)   # guardar referencia (si no, Tk la borra)
    canvas.tiene_imagen = True
    canvas.delete("all")
    canvas.create_image(cw // 2, ch // 2, anchor="center", image=canvas.foto)
