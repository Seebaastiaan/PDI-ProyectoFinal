"""Abre la aplicación real (FinalApp/main.py), carga los 5 mapas 2021-2025 en «Niveles de color»,
recorre las vistas y toma capturas de la ventana con `screencapture` (macOS).

Requiere permiso de «Grabación de pantalla» para la terminal.
Ejecutar desde la raíz del repo:  python evidencias/capturar_interfaz.py
"""
import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, ttk

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(RAIZ, "FinalApp")
OUT = os.path.join(RAIZ, "evidencias", "capturas_interfaz")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, APP)
os.chdir(APP)
import main as M  # noqa: E402
import tema as T  # noqa: E402

RUTAS = [os.path.join(APP, f"Temperatura_Golfo_{a}.png") for a in range(2021, 2026)]


def widgets(w):
    yield w
    for h in w.winfo_children():
        yield from widgets(h)


def buscar(root, texto, visible=True):
    root.update()
    for w in widgets(root):
        try:
            t = w.cget("text")
        except tk.TclError:
            continue
        if isinstance(t, str) and texto in t and (not visible or w.winfo_ismapped()):
            return w
    raise LookupError(texto)


def pulsar(w):
    if isinstance(w, (ttk.Button, tk.Button)):
        w.invoke()
    else:
        w.event_generate("<Button-1>", x=2, y=2)
        w.event_generate("<ButtonRelease-1>", x=2, y=2)


def main():
    root = tk.Tk()
    root.title("Análisis de Cambio Climático · PDI")
    root.geometry("1450x880+20+40")
    root.configure(bg=T.BG)
    root.attributes("-topmost", True)   # la ventana debe quedar al frente para la captura
    T.configurar_estilos()
    conectores = [{"nombre": m.NOMBRE, "api": None, "tab": None, "mostrar": None} for m, _ in M.MODULOS]
    nb = ttk.Notebook(root, style="App.TNotebook")
    nb.pack(fill="both", expand=True)
    for (modulo, titulo), c in zip(M.MODULOS, conectores):
        tab = tk.Frame(nb, bg=T.BG)
        api = modulo.crear_ventana(tab, conectores=[o for o in conectores if o is not c])
        api["frame"].pack(fill="both", expand=True)
        nb.add(tab, text=f"   {titulo}   ")
        c["api"], c["tab"] = api, tab
    for c in conectores:
        c["mostrar"] = (lambda t=c["tab"]: nb.select(t))

    cola = list(RUTAS)
    filedialog.askopenfilename = lambda **kw: cola.pop(0) if cola else ""

    def captura(nombre):
        root.lift(); root.focus_force()
        root.update(); root.update_idletasks()
        x, y = root.winfo_rootx(), root.winfo_rooty()
        w, h = root.winfo_width(), root.winfo_height()
        ruta = os.path.join(OUT, nombre)
        subprocess.run(["screencapture", "-x", "-R", f"{x},{y},{w},{h}", ruta], check=True)
        print("captura:", ruta)

    pasos = []

    def paso(f):
        pasos.append(f)
        return f

    @paso
    def p0():
        nb.select(0)
        conectores[0]["api"]["set_image"](__import__("PIL.Image").Image.open(RUTAS[0]))
    pasos.append(lambda: captura("01_pestana_PDI.png"))

    @paso
    def p1():
        nb.select(1)
        for _ in RUTAS:
            pulsar(buscar(root, "Añadir"))
    pasos.append(lambda: captura("02_niveles_segmentada.png"))

    @paso
    def p2():
        pulsar(buscar(root, "Original"))
    pasos.append(lambda: captura("03_niveles_original.png"))

    @paso
    def p3():
        pulsar(buscar(root, "Resaltar"))
        tabla = next(w for w in widgets(root) if isinstance(w, ttk.Treeview) and w.winfo_ismapped())
        filas = tabla.get_children()
        tabla.selection_set(filas[5])          # nivel 6 (IST)
        tabla.event_generate("<<TreeviewSelect>>")
    pasos.append(lambda: captura("04_niveles_resaltar.png"))

    @paso
    def p4():
        chip = next(w for w in widgets(root) if isinstance(w, tk.Label) and w.winfo_ismapped()
                    and w.cget("text") == "Comparación")
        pulsar(chip)
        pulsar(buscar(root, "Enviar"))
    pasos.append(lambda: captura("05_comparacion_evolucion.png"))

    @paso
    def p5():
        pulsar(buscar(root, "Escala de colores"))
    pasos.append(lambda: captura("06_comparacion_escala.png"))

    @paso
    def p6():
        pulsar(buscar(root, "Cambio de temperatura"))
    pasos.append(lambda: captura("07_comparacion_temperatura.png"))

    def siguiente():
        if pasos:
            try:
                pasos.pop(0)()
            except Exception as e:  # se reporta y se sigue
                print("ERROR en paso:", repr(e))
            root.after(1200, siguiente)
        else:
            root.destroy()

    root.after(1500, siguiente)
    root.mainloop()


if __name__ == "__main__":
    main()
