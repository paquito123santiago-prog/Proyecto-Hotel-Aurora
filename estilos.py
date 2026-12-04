"""Colores, fuentes y piezas reutilizables de la interfaz gráfica (todo dibujado con código)."""
import tkinter as tk
from tkinter import ttk

FUENTE = "Segoe UI"

AZUL_NOCHE = "#0B1F3A"
AZUL_MEDIO = "#17386A"
MORADO = "#5B3F8C"
NARANJA = "#F2994A"
DORADO = "#F5B83D"

FONDO = "#F3F5FA"
BLANCO = "#FFFFFF"
BORDE = "#D9DEE8"
TEXTO = "#1B2A41"
TEXTO_SUAVE = "#6B7A90"

VERDE = "#2E9E6B"
AMBAR = "#E0A100"
ROJO = "#D64545"
AZUL = "#2F80ED"


def fuente(tamano=10, negrita=False):
    return (FUENTE, tamano, "bold") if negrita else (FUENTE, tamano)


def mezclar(color_a, color_b, t):
    """Mezcla dos colores hexadecimales; t va de 0 (color_a) a 1 (color_b)."""
    a = [int(color_a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(color_b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def dibujar_amanecer(lienzo, ancho, alto):
    """Dibuja un cielo al amanecer con estrellas, sol y la silueta de un hotel."""
    ancho = max(ancho, 2)
    alto = max(alto, 2)
    lienzo.delete("all")
    franjas = 48
    for i in range(franjas):
        t = i / (franjas - 1)
        if t < 0.6:
            color = mezclar(AZUL_NOCHE, MORADO, t / 0.6)
        else:
            color = mezclar(MORADO, NARANJA, (t - 0.6) / 0.4)
        lienzo.create_rectangle(0, alto * i / franjas, ancho, alto * (i + 1) / franjas + 1,
                                fill=color, outline=color)
    for k in range(45):
        x = (k * 97 + 31) % ancho
        y = (k * 53 + 11) % max(int(alto * 0.45), 1)
        radio = 1 + (k % 3 == 0)
        lienzo.create_oval(x - radio, y - radio, x + radio, y + radio, fill="#FFFFFF", outline="")
    horizonte = alto * 0.74
    centro_x = ancho * 0.5
    radio_sol = min(ancho, alto) * 0.17
    for factor, mezcla in ((2.1, 0.20), (1.6, 0.40), (1.25, 0.65)):
        r = radio_sol * factor
        lienzo.create_oval(centro_x - r, horizonte - r, centro_x + r, horizonte + r,
                           fill=mezclar(NARANJA, DORADO, mezcla), outline="")
    lienzo.create_oval(centro_x - radio_sol, horizonte - radio_sol,
                       centro_x + radio_sol, horizonte + radio_sol, fill=DORADO, outline="")
    lienzo.create_polygon(0, horizonte, ancho * 0.18, horizonte - alto * 0.10, ancho * 0.34, horizonte,
                          fill=AZUL_MEDIO, outline="")
    lienzo.create_polygon(ancho * 0.66, horizonte, ancho * 0.84, horizonte - alto * 0.13, ancho, horizonte,
                          fill=AZUL_MEDIO, outline="")
    lienzo.create_rectangle(0, horizonte, ancho, alto, fill=AZUL_NOCHE, outline=AZUL_NOCHE)
    ancho_hotel = ancho * 0.22
    alto_hotel = alto * 0.20
    x0 = centro_x - ancho_hotel / 2
    lienzo.create_rectangle(x0, horizonte - alto_hotel, x0 + ancho_hotel, horizonte + 1,
                            fill="#08162B", outline="")
    columnas, filas = 5, 4
    for fila in range(filas):
        for col in range(columnas):
            vx = x0 + ancho_hotel * (0.12 + col * 0.17)
            vy = horizonte - alto_hotel * (0.88 - fila * 0.22)
            color = DORADO if (fila * 3 + col * 5) % 4 else "#2A3F63"
            lienzo.create_rectangle(vx, vy, vx + ancho_hotel * 0.09, vy + alto_hotel * 0.11,
                                    fill=color, outline="")


def configurar_estilos(raiz):
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    estilo.configure("Treeview", background=BLANCO, fieldbackground=BLANCO, foreground=TEXTO,
                     rowheight=30, borderwidth=0, font=fuente(10))
    estilo.configure("Treeview.Heading", background=AZUL_NOCHE, foreground=BLANCO,
                     font=fuente(10, True), relief="flat", padding=(8, 8))
    estilo.map("Treeview", background=[("selected", DORADO)], foreground=[("selected", AZUL_NOCHE)])
    estilo.map("Treeview.Heading", background=[("active", AZUL_MEDIO)])
    estilo.configure("TCombobox", padding=6, fieldbackground=BLANCO, background=BLANCO,
                     arrowcolor=AZUL_NOCHE)
    estilo.configure("TSpinbox", padding=6, fieldbackground=BLANCO, arrowcolor=AZUL_NOCHE)
    estilo.configure("Vertical.TScrollbar", background=BORDE, troughcolor=FONDO, borderwidth=0)


def boton(padre, texto, comando, fondo=DORADO, color_texto=AZUL_NOCHE):
    """Botón plano y grande con cambio de color al pasar el ratón."""
    claro = mezclar(fondo, "#FFFFFF", 0.18)
    boton_ = tk.Button(padre, text=texto, command=comando, bg=fondo, fg=color_texto,
                       activebackground=claro, activeforeground=color_texto, relief="flat", bd=0,
                       padx=18, pady=9, font=fuente(10, True), cursor="hand2")
    boton_.bind("<Enter>", lambda _e: boton_.configure(bg=claro))
    boton_.bind("<Leave>", lambda _e: boton_.configure(bg=fondo))
    return boton_


def etiqueta(padre, texto, tamano=10, negrita=False, color=TEXTO, fondo=BLANCO):
    return tk.Label(padre, text=texto, font=fuente(tamano, negrita), fg=color, bg=fondo, anchor="w")


def campo(padre, ancho=28, oculto=False):
    """Campo de texto con borde que se resalta al escribir."""
    entrada = tk.Entry(padre, width=ancho, font=fuente(11), relief="flat", bd=0, bg=BLANCO, fg=TEXTO,
                       insertbackground=TEXTO, highlightthickness=1, highlightbackground=BORDE,
                       highlightcolor=DORADO, show="\u2022" if oculto else "")
    return entrada


def tarjeta(padre):
    return tk.Frame(padre, bg=BLANCO, highlightthickness=1, highlightbackground=BORDE, bd=0)


def tarjeta_dato(padre, titulo, color):
    """Tarjeta con un número grande. Devuelve (marco, etiqueta_del_valor)."""
    marco = tk.Frame(padre, bg=BLANCO, highlightthickness=1, highlightbackground=BORDE)
    tk.Frame(marco, bg=color, height=5).pack(fill="x")
    etiqueta(marco, titulo, 10, False, TEXTO_SUAVE).pack(anchor="w", padx=16, pady=(12, 0))
    valor = tk.Label(marco, text="\u2014", font=fuente(28, True), fg=color, bg=BLANCO, anchor="w")
    valor.pack(anchor="w", padx=16, pady=(0, 14))
    return marco, valor


def tabla(padre, columnas, alto=8):
    """Tabla con barra de desplazamiento y filas alternadas. columnas: (id, título, ancho, ancla)."""
    marco = tk.Frame(padre, bg=BLANCO)
    arbol = ttk.Treeview(marco, columns=[c[0] for c in columnas], show="headings", height=alto,
                         selectmode="browse")
    for ident, titulo, ancho, ancla in columnas:
        arbol.heading(ident, text=titulo)
        arbol.column(ident, width=ancho, anchor=ancla, stretch=True)
    barra = ttk.Scrollbar(marco, orient="vertical", command=arbol.yview)
    arbol.configure(yscrollcommand=barra.set)
    arbol.pack(side="left", fill="both", expand=True)
    barra.pack(side="right", fill="y")
    arbol.tag_configure("par", background=BLANCO)
    arbol.tag_configure("impar", background="#F7F9FD")
    return marco, arbol


def llenar_tabla(arbol, filas, extra=None):
    """Reemplaza el contenido de la tabla. extra(fila) puede devolver una etiqueta adicional."""
    for item in arbol.get_children():
        arbol.delete(item)
    for posicion, fila in enumerate(filas):
        marcas = ["par" if posicion % 2 == 0 else "impar"]
        if extra is not None:
            marcas.append(extra(fila))
        arbol.insert("", "end", values=tuple(fila), tags=tuple(marcas))
