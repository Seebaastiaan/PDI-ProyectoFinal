# Prompt de construcción 1: Base: tema visual y ventana principal

| | |
|---|---|
| **Fuente** | `FinalApp/PROMPTS.md`, sección «Prompt 1» (fecha no registrada en el diario) |
| **Fase** | Construcción de la aplicación |
| **Produce** | `tema.py`, `main.py` |
| **Estructura** | rol → contexto → tarea → especificación matemática → restricciones → criterios de aceptación → formato de salida |

## Prompt (texto literal)

```text
# TAREA
Implementa tema.py y main.py.

## tema.py
Paleta oscura (constantes):
BG #0B0E14, SURFACE #11151F, PANEL #161B27, CARD #1C2230, CARD_HI #232A3B,
BORDER #2A3142, TEXT #E6EAF2, SUBTEXT #8A93A6, MUTED #5B6478, OK #3DDC97, WARN #F5A524.
FUENTE = "Segoe UI", MONO = "Consolas".

Funciones (cada una devuelve el widget creado):
- configurar_estilos(acento): registra UNA sola vez los estilos ttk (Notebook, Treeview,
  Combobox, Scale, Radiobutton) usando un flag global.
- estilo_botones(prefijo, acento, hover): estilos "<prefijo>.Primario.TButton" y
  "<prefijo>.Secundario.TButton".
- encabezado(parent, titulo, subtitulo, acento) → devuelve el frame derecho para poner botones.
- barra_conexion(parent, conectores, acento, prefijo, al_enviar): un botón "Enviar → <nombre>"
  por cada visualizador conectado.
- barra_estado(parent) → devuelve set_estado(texto, color=SUBTEXT).
- selector_segmentado(parent, opciones[(valor, texto)], variable, acento, al_cambiar, bg):
  control tipo pestañas pequeñas; expone .repintar().
- panel_con_scroll(parent) → (exterior, interior) con Canvas + Scrollbar + rueda del ratón.
- seccion(parent, texto, acento), tarjeta_slider(parent, etiqueta, var, lo, hi, acento,
  al_cambiar, fmt), tarjeta_combo(...), tarjeta_radio(...).
- lienzo_imagen(parent, mensaje) y dibujar_en_lienzo(canvas, pil_img): escala la imagen
  manteniendo la relación de aspecto: s = min(W_c / W_i, H_c / H_i), la centra y guarda
  la referencia PhotoImage para que el recolector de basura no la borre.

## main.py
- Tk 1450×880 (mínimo 1200×700), título "Análisis de Cambio Climático · PDI".
- MODULOS = [(visualizador_pdi,"PDI"), (visualizador_niveles,"Niveles de color"),
  (visualizador_comparacion,"Comparación")].
- Contrato de cada módulo: crear_ventana(master, conectores) → dict API con las claves
  {"nombre", "frame", "get_image", "set_image"} y, opcionalmente,
  {"set_resultados", "get_resultados"}.
- Cada módulo recibe la lista de los OTROS conectores
  {"nombre", "api", "tab", "mostrar"}; "mostrar" selecciona su pestaña (nb.select).

# CRITERIOS DE ACEPTACIÓN
- Los estilos no se registran dos veces.
- Se puede añadir un módulo nuevo agregando una sola tupla a MODULOS.
- Mientras no existan los visualizadores, entrega módulos stub que cumplan el contrato
  para poder ejecutar main.py.
```

## Pipeline

```
tema.py (paleta, estilos ttk, componentes) ─┐
                                            ├─► main.py: Tk 1450×880 → ttk.Notebook
MODULOS = [(pdi,"PDI"), (niveles,...), (comparacion,...)] ─┘      │
                                     crear_ventana(master, conectores) → API {nombre, frame, get_image, set_image, ...}
```

## Resultado / evidencia

`main.py` crea una ventana con tres pestañas a partir de la lista `MODULOS`. Cada módulo recibe los conectores de los otros dos («ENVIAR RESULTADO A»). Captura de la aplicación real, abierta con `evidencias/capturar_interfaz.py`:

![Pestaña PDI](../evidencias/capturas_interfaz/01_pestana_PDI.png)

## Feedback recibido y corrección

En `FinalApp/LEEME.md` («Cambios respecto a la versión anterior»): «Interfaz nueva y unificada…». Además, **se quitaron `bus.py`, que no se usaba, y los visualizadores de ejemplo B y C**, que eran plantillas. El Canny de C ya existía en PDI.

*Observación (corregida):* la sección «Cómo ejecutar» del `LEEME.md` decía «Se abren dos ventanas conectadas», pero `main.py` abre una sola ventana con tres pestañas. Ya se actualizó el `LEEME.md`.
