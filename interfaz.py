"""Ventana principal, pantalla de acceso y menú lateral del sistema del Hotel Aurora."""
import tkinter as tk

import usuarios
from config import NOMBRE_HOTEL
from estilos import (AZUL_MEDIO, AZUL_NOCHE, BLANCO, DORADO, FONDO, ROJO, TEXTO, TEXTO_SUAVE,
                     VERDE, boton, campo, configurar_estilos, dibujar_amanecer, etiqueta, fuente)
from paginas import (PaginaDisponibilidad, PaginaEstancias, PaginaHuespedes, PaginaNuevaReserva,
                     PaginaPanel, PaginaReportes, fecha_larga)
from utilidades import hoy

SECCIONES = [
    ("Panel", PaginaPanel),
    ("Huéspedes", PaginaHuespedes),
    ("Disponibilidad", PaginaDisponibilidad),
    ("Nueva reserva", PaginaNuevaReserva),
    ("Estancias y cobros", PaginaEstancias),
    ("Reportes", PaginaReportes),
]


class PantallaAcceso(tk.Frame):
    """Pantalla de inicio de sesión con un cielo al amanecer dibujado con código."""

    def __init__(self, app):
        super().__init__(app, bg=BLANCO)
        self.app = app
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        self.cielo = tk.Canvas(self, highlightthickness=0, bg=AZUL_NOCHE)
        self.cielo.grid(row=0, column=0, sticky="nsew")
        self.cielo.bind("<Configure>", self.dibujar_cielo)

        derecha = tk.Frame(self, bg=BLANCO)
        derecha.grid(row=0, column=1, sticky="nsew")
        formulario = tk.Frame(derecha, bg=BLANCO)
        formulario.place(relx=0.5, rely=0.5, anchor="center")
        etiqueta(formulario, "Bienvenida", 26, True).pack(anchor="w")
        etiqueta(formulario, "Inicia sesión para abrir el sistema de recepción.", 10, False,
                 TEXTO_SUAVE).pack(anchor="w", pady=(2, 26))
        etiqueta(formulario, "Usuario", 9, True, TEXTO_SUAVE).pack(anchor="w", pady=(0, 2))
        self.usuario = campo(formulario, 30)
        self.usuario.pack(ipady=8)
        etiqueta(formulario, "Contraseña", 9, True, TEXTO_SUAVE).pack(anchor="w", pady=(16, 2))
        self.contrasena = campo(formulario, 30, oculto=True)
        self.contrasena.pack(ipady=8)
        self.mensaje = tk.Label(formulario, text="", bg=BLANCO, fg=ROJO, font=fuente(9),
                                wraplength=300, justify="left", anchor="w")
        self.mensaje.pack(anchor="w", pady=(10, 0))
        boton(formulario, "Ingresar", self.ingresar).pack(fill="x", pady=(14, 0))
        self.usuario.focus_set()
        self.usuario.bind("<Return>", lambda _e: self.contrasena.focus_set())
        self.contrasena.bind("<Return>", self.ingresar)

    def dibujar_cielo(self, evento=None):
        ancho = self.cielo.winfo_width()
        alto = self.cielo.winfo_height()
        dibujar_amanecer(self.cielo, ancho, alto)
        self.cielo.create_text(ancho * 0.08, alto * 0.14, text=NOMBRE_HOTEL.upper(), anchor="w",
                               fill="#FFFFFF", font=fuente(30, True))
        self.cielo.create_text(ancho * 0.08, alto * 0.14 + 40, text="Sistema de reservas y recepción",
                               anchor="w", fill="#FFE9B8", font=fuente(13))

    def ingresar(self, _evento=None):
        usuario = self.usuario.get().strip()
        contrasena = self.contrasena.get().strip()
        ok, mensaje = usuarios.iniciar_sesion(usuario, contrasena)
        if ok:
            self.app.mostrar_principal(usuario)
        else:
            self.mensaje.config(text=mensaje)
            self.contrasena.delete(0, "end")


class AplicacionHotel(tk.Tk):
    """Ventana principal: muestra el acceso y, después, el menú lateral con las secciones."""

    def __init__(self, conexion):
        super().__init__()
        self.conexion = conexion
        self.title(NOMBRE_HOTEL + " · Sistema de reservas")
        self.geometry("1220x760")
        self.minsize(1080, 680)
        self.configure(bg=FONDO)
        configurar_estilos(self)
        self.pantalla = None
        self.paginas = {}
        self.items_menu = {}
        self.aviso_widget = None
        self.aviso_tarea = None
        self.mostrar_acceso()

    def limpiar(self):
        if self.pantalla is not None:
            self.pantalla.destroy()
        self.pantalla = None
        self.paginas = {}
        self.items_menu = {}
        self.aviso_widget = None

    def mostrar_acceso(self):
        self.limpiar()
        self.pantalla = PantallaAcceso(self)
        self.pantalla.pack(fill="both", expand=True)

    def mostrar_principal(self, usuario):
        self.limpiar()
        self.pantalla = tk.Frame(self, bg=FONDO)
        self.pantalla.pack(fill="both", expand=True)
        self.pantalla.grid_columnconfigure(1, weight=1)
        self.pantalla.grid_rowconfigure(0, weight=1)
        self.construir_menu(usuario)

        self.contenido = tk.Frame(self.pantalla, bg=FONDO)
        self.contenido.grid(row=0, column=1, sticky="nsew")
        self.contenido.grid_columnconfigure(0, weight=1)
        self.contenido.grid_rowconfigure(1, weight=1)
        encabezado = tk.Frame(self.contenido, bg=FONDO)
        encabezado.grid(row=0, column=0, sticky="ew", padx=28, pady=(20, 10))
        self.titulo = tk.Label(encabezado, text="", bg=FONDO, fg=TEXTO, font=fuente(20, True))
        self.titulo.pack(side="left")
        tk.Label(encabezado, text=fecha_larga(hoy()), bg=FONDO, fg=TEXTO_SUAVE,
                 font=fuente(10)).pack(side="right")
        self.contenedor = tk.Frame(self.contenido, bg=FONDO)
        self.contenedor.grid(row=1, column=0, sticky="nsew", padx=28, pady=(0, 24))
        self.contenedor.grid_columnconfigure(0, weight=1)
        self.contenedor.grid_rowconfigure(0, weight=1)

        for nombre, clase in SECCIONES:
            pagina = clase(self)
            pagina.grid(row=0, column=0, sticky="nsew")
            self.paginas[nombre] = pagina
        self.ir_a("Panel")

    def construir_menu(self, usuario):
        menu = tk.Frame(self.pantalla, bg=AZUL_NOCHE, width=250)
        menu.grid(row=0, column=0, sticky="ns")
        menu.pack_propagate(False)
        logo = tk.Canvas(menu, height=150, highlightthickness=0, bg=AZUL_NOCHE)
        logo.pack(fill="x")
        logo.bind("<Configure>", lambda e: self.dibujar_logo(logo))
        tk.Label(menu, text="MENÚ", bg=AZUL_NOCHE, fg="#7F93B5", font=fuente(8, True)).pack(
            anchor="w", padx=24, pady=(18, 6))
        for nombre, _clase in SECCIONES:
            self.crear_item(menu, nombre, lambda n=nombre: self.ir_a(n))
        relleno = tk.Frame(menu, bg=AZUL_NOCHE)
        relleno.pack(fill="both", expand=True)
        tk.Label(menu, text="Sesión de " + usuario, bg=AZUL_NOCHE, fg="#B8C6E0",
                 font=fuente(9)).pack(anchor="w", padx=24, pady=(0, 6))
        boton(menu, "Cerrar sesión", self.mostrar_acceso, AZUL_MEDIO, "#FFFFFF").pack(
            fill="x", padx=20, pady=(0, 20))

    def dibujar_logo(self, lienzo):
        ancho = lienzo.winfo_width()
        alto = lienzo.winfo_height()
        dibujar_amanecer(lienzo, ancho, alto)
        lienzo.create_text(ancho / 2, alto - 16, text=NOMBRE_HOTEL.upper(), fill="#FFFFFF",
                           font=fuente(11, True))

    def crear_item(self, menu, nombre, comando):
        fila = tk.Frame(menu, bg=AZUL_NOCHE, cursor="hand2")
        fila.pack(fill="x")
        barra = tk.Frame(fila, bg=AZUL_NOCHE, width=5)
        barra.pack(side="left", fill="y")
        texto = tk.Label(fila, text=nombre, bg=AZUL_NOCHE, fg="#DCE5F5", font=fuente(11),
                         anchor="w", padx=20, pady=11)
        texto.pack(side="left", fill="x", expand=True)
        for pieza in (fila, texto, barra):
            pieza.bind("<Button-1>", lambda _e: comando())
        texto.bind("<Enter>", lambda _e: self.resaltar(nombre, True))
        texto.bind("<Leave>", lambda _e: self.resaltar(nombre, False))
        self.items_menu[nombre] = (fila, barra, texto)

    def resaltar(self, nombre, pasando):
        if nombre == self.seccion_actual():
            return
        color = AZUL_MEDIO if pasando else AZUL_NOCHE
        fila, barra, texto = self.items_menu[nombre]
        fila.config(bg=color)
        texto.config(bg=color)

    def seccion_actual(self):
        return getattr(self, "actual", None)

    def ir_a(self, nombre):
        self.actual = nombre
        for clave, (fila, barra, texto) in self.items_menu.items():
            activa = clave == nombre
            color = AZUL_MEDIO if activa else AZUL_NOCHE
            fila.config(bg=color)
            texto.config(bg=color, fg="#FFFFFF" if activa else "#DCE5F5")
            barra.config(bg=DORADO if activa else color)
        pagina = self.paginas[nombre]
        self.titulo.config(text=pagina.titulo)
        pagina.actualizar()
        pagina.tkraise()

    def aviso(self, texto, ok=True):
        """Muestra un mensaje flotante de color verde (éxito) o rojo (error) durante unos segundos."""
        if self.aviso_tarea is not None:
            self.after_cancel(self.aviso_tarea)
        if self.aviso_widget is not None:
            self.aviso_widget.destroy()
        self.aviso_widget = tk.Label(self.contenido, text=texto, bg=VERDE if ok else ROJO, fg="#FFFFFF",
                                     font=fuente(10, True), padx=20, pady=12)
        self.aviso_widget.place(relx=1.0, x=-28, y=22, anchor="ne")
        self.aviso_widget.lift()
        self.aviso_tarea = self.after(4500, self.quitar_aviso)

    def quitar_aviso(self):
        if self.aviso_widget is not None:
            self.aviso_widget.destroy()
        self.aviso_widget = None
        self.aviso_tarea = None
