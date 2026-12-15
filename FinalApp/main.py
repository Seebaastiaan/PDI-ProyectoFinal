# =============================================================================
#  main.py  ·  Una sola ventana con tres pestañas principales
# =============================================================================
import tkinter as tk
from tkinter import ttk

import tema as T
import visualizador_pdi
import visualizador_niveles
import visualizador_comparacion

MODULOS = [
    (visualizador_pdi,          "PDI"),
    (visualizador_niveles,      "Niveles de color"),
    (visualizador_comparacion,  "Comparación"),
]


def main():
    root = tk.Tk()
    root.title("Análisis de Cambio Climático · PDI")
    root.geometry("1450x880")
    root.minsize(1200, 700)
    root.configure(bg=T.BG)
    T.configurar_estilos()

    conectores = [{"nombre": m.NOMBRE, "api": None, "tab": None, "mostrar": None}
                  for m, _ in MODULOS]

    nb = ttk.Notebook(root, style="App.TNotebook")
    nb.pack(fill="both", expand=True)

    for (modulo, titulo), conector in zip(MODULOS, conectores):
        tab = tk.Frame(nb, bg=T.BG)
        otros = [c for c in conectores if c is not conector]
        api = modulo.crear_ventana(tab, conectores=otros)
        api["frame"].pack(fill="both", expand=True)
        nb.add(tab, text=f"   {titulo}   ")
        conector["api"] = api
        conector["tab"] = tab

    for c in conectores:
        c["mostrar"] = (lambda t=c["tab"]: nb.select(t))

    root.mainloop()


if __name__ == "__main__":
    main()