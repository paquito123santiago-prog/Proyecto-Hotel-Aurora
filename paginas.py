"""Pantallas internas del sistema: una clase por sección del menú lateral."""
import tkinter as tk
from datetime import datetime, timedelta
from tkinter import messagebox, ttk

import database
import reportes
import reservas
import tarifas
from config import CANCELADA, CONFIRMADA, EN_CURSO, FINALIZADA
from estilos import (AMBAR, AZUL, AZUL_NOCHE, BLANCO, BORDE, FONDO, ROJO, TEXTO,
                     TEXTO_SUAVE, VERDE, boton, campo, dibujar_amanecer, etiqueta, fuente,
                     llenar_tabla, tabla, tarjeta, tarjeta_dato)
from utilidades import (correo_valido, formatear_moneda, hoy, leer_fecha,
                        telefono_valido)

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def fecha_larga(fecha):
    return "%s %d de %s de %d" % (DIAS[fecha.weekday()].capitalize(), fecha.day,
                                  MESES[fecha.month - 1], fecha.year)


class Pagina(tk.Frame):
    """Base de las pantallas: guarda la aplicación y la conexión a la base de datos."""

    titulo = ""

    def __init__(self, app):
        super().__init__(app.contenedor, bg=FONDO)
        self.app = app
        self.conexion = app.conexion
        self.construir()

    def construir(self):
        pass

    def actualizar(self):
        pass

    def campo_fecha(self, padre, texto, fila, columna, desplazamiento):
        """Crea una etiqueta y un campo de fecha con un valor inicial. Devuelve el campo."""
        etiqueta(padre, texto, 9, True, TEXTO_SUAVE).grid(row=fila, column=columna, sticky="w",
                                                           padx=(0, 12), pady=(10, 2))
        entrada = campo(padre, 16)
        entrada.insert(0, (hoy() + timedelta(days=desplazamiento)).isoformat())
        entrada.grid(row=fila + 1, column=columna, sticky="w", padx=(0, 12), ipady=6)
        return entrada

    def leer_fechas(self, entrada, salida):
        """Lee y valida dos campos de fecha. Devuelve (entrada, salida) o None si hay error."""
        fecha_entrada = leer_fecha(entrada.get())
        fecha_salida = leer_fecha(salida.get())
        if fecha_entrada is None or fecha_salida is None:
            self.app.aviso("Escribe las fechas con el formato AAAA-MM-DD.", False)
            return None
        ok, motivo = reservas.validar_fechas(fecha_entrada, fecha_salida)
        if not ok:
            self.app.aviso(motivo, False)
            return None
        return fecha_entrada, fecha_salida

    def leer_personas(self, spin):
        try:
            personas = int(spin.get())
        except ValueError:
            self.app.aviso("El número de huéspedes debe ser un entero.", False)
            return None
        if personas < 1:
            self.app.aviso("Debe haber al menos un huésped.", False)
            return None
        return personas


class PaginaPanel(Pagina):
    titulo = "Panel del día"

    def construir(self):
        self.banner = tk.Canvas(self, height=150, highlightthickness=0, bg=AZUL_NOCHE)
        self.banner.pack(fill="x")
        self.banner.bind("<Configure>", self.dibujar_banner)

        fila = tk.Frame(self, bg=FONDO)
        fila.pack(fill="x", pady=(18, 0))
        self.valores = {}
        datos = [("ocupacion", "Ocupación de hoy", AZUL), ("ocupadas", "Habitaciones ocupadas", ROJO),
                 ("llegadas", "Llegadas de hoy", AMBAR), ("en_curso", "Estancias en curso", VERDE)]
        for columna, (clave, titulo, color) in enumerate(datos):
            fila.grid_columnconfigure(columna, weight=1, uniform="tarjetas")
            marco, valor = tarjeta_dato(fila, titulo, color)
            marco.grid(row=0, column=columna, sticky="nsew", padx=(0 if columna == 0 else 8, 0))
            self.valores[clave] = valor

        etiqueta(self, "Mapa de habitaciones de hoy", 13, True, TEXTO, FONDO).pack(anchor="w", pady=(20, 6))
        self.mapa = tk.Frame(self, bg=FONDO)
        self.mapa.pack(fill="x")
        leyenda = tk.Frame(self, bg=FONDO)
        leyenda.pack(anchor="w", pady=(10, 0))
        for color, texto in ((VERDE, "Libre"), (AMBAR, "Reservada hoy"), (ROJO, "Ocupada")):
            tk.Frame(leyenda, bg=color, width=14, height=14).pack(side="left", padx=(0, 6))
            etiqueta(leyenda, texto, 9, False, TEXTO_SUAVE, FONDO).pack(side="left", padx=(0, 18))

    def dibujar_banner(self, evento=None):
        ancho = self.banner.winfo_width()
        alto = self.banner.winfo_height()
        dibujar_amanecer(self.banner, ancho, alto)
        hora = datetime.now().hour
        saludo = "Buenos días" if hora < 12 else ("Buenas tardes" if hora < 20 else "Buenas noches")
        self.banner.create_text(28, 44, text=saludo + ", recepción", anchor="w", fill="#FFFFFF",
                                font=fuente(22, True))
        self.banner.create_text(28, 78, text=fecha_larga(hoy()), anchor="w", fill="#FFE9B8",
                                font=fuente(11))

    def actualizar(self):
        resumen = reportes.resumen_del_dia(self.conexion, hoy())
        self.valores["ocupacion"].config(text="%.0f %%" % resumen["porcentaje"])
        self.valores["ocupadas"].config(text="%d de %d" % (resumen["ocupadas"], resumen["total"]))
        self.valores["llegadas"].config(text=str(resumen["llegadas"]))
        self.valores["en_curso"].config(text=str(resumen["en_curso"]))
        for hijo in self.mapa.winfo_children():
            hijo.destroy()
        habitaciones = reportes.estado_habitaciones(self.conexion, hoy())
        for posicion, hab in enumerate(habitaciones):
            if hab["estado"] == EN_CURSO:
                color, texto = ROJO, "Ocupada"
            elif hab["estado"] == CONFIRMADA:
                color, texto = AMBAR, "Reservada"
            else:
                color, texto = VERDE, "Libre"
            self.mapa.grid_columnconfigure(posicion % 5, weight=1, uniform="habitaciones")
            casilla = tk.Frame(self.mapa, bg=color, padx=12, pady=10)
            casilla.grid(row=posicion // 5, column=posicion % 5, sticky="nsew", padx=5, pady=5)
            tk.Label(casilla, text=str(hab["numero"]), bg=color, fg="#FFFFFF",
                     font=fuente(18, True), anchor="w").pack(anchor="w")
            tk.Label(casilla, text="%s · %d pers." % (hab["tipo"], hab["capacidad"]), bg=color,
                     fg="#FFFFFF", font=fuente(9), anchor="w").pack(anchor="w")
            tk.Label(casilla, text=texto.upper(), bg=color, fg="#FFFFFF",
                     font=fuente(8, True), anchor="w").pack(anchor="w", pady=(4, 0))


class PaginaHuespedes(Pagina):
    titulo = "Huéspedes"

    def construir(self):
        izquierda = tarjeta(self)
        izquierda.pack(side="left", fill="y", padx=(0, 16))
        etiqueta(izquierda, "Registrar huésped", 14, True).pack(anchor="w", padx=22, pady=(20, 4))
        etiqueta(izquierda, "Teléfono de 10 dígitos y correo válido.", 9, False, TEXTO_SUAVE).pack(
            anchor="w", padx=22)
        self.entradas = {}
        for clave, texto in (("nombre", "Nombre completo"), ("telefono", "Teléfono"),
                             ("correo", "Correo electrónico")):
            etiqueta(izquierda, texto, 9, True, TEXTO_SUAVE).pack(anchor="w", padx=22, pady=(14, 2))
            entrada = campo(izquierda, 30)
            entrada.pack(padx=22, ipady=6)
            self.entradas[clave] = entrada
        boton(izquierda, "Registrar huésped", self.registrar).pack(padx=22, pady=22, fill="x")

        derecha = tarjeta(self)
        derecha.pack(side="left", fill="both", expand=True)
        etiqueta(derecha, "Buscar huésped", 14, True).pack(anchor="w", padx=22, pady=(20, 8))
        barra = tk.Frame(derecha, bg=BLANCO)
        barra.pack(fill="x", padx=22)
        self.busqueda = campo(barra, 30)
        self.busqueda.pack(side="left", ipady=6)
        self.busqueda.bind("<Return>", lambda _e: self.buscar())
        boton(barra, "Buscar", self.buscar, AZUL, "#FFFFFF").pack(side="left", padx=10)
        self.conteo = etiqueta(derecha, "", 9, False, TEXTO_SUAVE)
        self.conteo.pack(anchor="w", padx=22, pady=(8, 4))
        marco, self.arbol = tabla(derecha, [("id", "Id", 60, "center"), ("nombre", "Nombre", 220, "w"),
                                            ("telefono", "Teléfono", 120, "center"),
                                            ("correo", "Correo", 220, "w")], 14)
        marco.pack(fill="both", expand=True, padx=22, pady=(0, 20))

    def registrar(self):
        nombre = self.entradas["nombre"].get().strip()
        telefono = self.entradas["telefono"].get().strip()
        correo = self.entradas["correo"].get().strip()
        if not nombre:
            self.app.aviso("El nombre no puede ir vacío.", False)
        elif not telefono_valido(telefono):
            self.app.aviso("El teléfono debe tener 10 dígitos.", False)
        elif not correo_valido(correo):
            self.app.aviso("El correo no tiene un formato válido.", False)
        else:
            huesped_id = database.insertar_huesped(self.conexion, nombre, telefono, correo)
            for entrada in self.entradas.values():
                entrada.delete(0, "end")
            self.app.aviso("Huésped registrado con id %d." % huesped_id, True)
            self.buscar()

    def buscar(self):
        filas = database.buscar_huesped_por_nombre(self.conexion, self.busqueda.get().strip())
        llenar_tabla(self.arbol, [(f["id"], f["nombre"], f["telefono"], f["correo"]) for f in filas])
        self.conteo.config(text="%d huésped(es) encontrados" % len(filas))

    def actualizar(self):
        self.buscar()


class PaginaDisponibilidad(Pagina):
    titulo = "Disponibilidad"

    def construir(self):
        formulario = tarjeta(self)
        formulario.pack(fill="x")
        etiqueta(formulario, "Consultar habitaciones libres", 14, True).grid(
            row=0, column=0, columnspan=4, sticky="w", padx=22, pady=(18, 0))
        interior = tk.Frame(formulario, bg=BLANCO)
        interior.grid(row=1, column=0, sticky="w", padx=22, pady=(0, 18))
        self.entrada = self.campo_fecha(interior, "Fecha de entrada", 0, 0, 0)
        self.salida = self.campo_fecha(interior, "Fecha de salida", 0, 1, 1)
        etiqueta(interior, "Huéspedes", 9, True, TEXTO_SUAVE).grid(row=0, column=2, sticky="w",
                                                                  padx=(0, 12), pady=(10, 2))
        self.personas = ttk.Spinbox(interior, from_=1, to=6, width=6, font=fuente(11))
        self.personas.set(2)
        self.personas.grid(row=1, column=2, sticky="w", padx=(0, 16), ipady=4)
        boton(interior, "Buscar habitaciones", self.buscar).grid(row=1, column=3, padx=(8, 0))

        self.resumen = etiqueta(self, "", 10, False, TEXTO_SUAVE, FONDO)
        self.resumen.pack(anchor="w", pady=(14, 6))
        tarjeta_tabla = tarjeta(self)
        tarjeta_tabla.pack(fill="both", expand=True)
        marco, self.arbol = tabla(tarjeta_tabla, [("numero", "Habitación", 90, "center"),
                                                   ("tipo", "Tipo", 130, "w"),
                                                   ("capacidad", "Capacidad", 100, "center"),
                                                   ("precio", "Precio por noche", 150, "e"),
                                                   ("estimado", "Subtotal estimado", 160, "e")], 12)
        marco.pack(fill="both", expand=True, padx=2, pady=2)

    def buscar(self):
        fechas = self.leer_fechas(self.entrada, self.salida)
        personas = self.leer_personas(self.personas)
        if fechas is None or personas is None:
            return
        entrada, salida = fechas
        noches = tarifas.calcular_noches(entrada, salida)
        libres = reservas.habitaciones_disponibles(self.conexion, entrada, salida, personas)
        filas = []
        for hab in libres:
            precio = tarifas.TARIFAS_POR_NOCHE[hab["tipo"]]
            filas.append((hab["numero"], hab["tipo"], hab["capacidad"], formatear_moneda(precio),
                          formatear_moneda(precio * noches)))
        llenar_tabla(self.arbol, filas)
        if filas:
            self.resumen.config(text="%d habitación(es) libre(s) · %d noche(s) · %d huésped(es)"
                                % (len(filas), noches, personas))
        else:
            self.resumen.config(text="No hay habitaciones disponibles.")


class PaginaNuevaReserva(Pagina):
    titulo = "Nueva reserva"

    def construir(self):
        self.mapa_huespedes = {}
        self.mapa_habitaciones = {}
        izquierda = tarjeta(self)
        izquierda.pack(side="left", fill="y", padx=(0, 16))
        etiqueta(izquierda, "Datos de la reserva", 14, True).pack(anchor="w", padx=22, pady=(18, 0))
        formulario = tk.Frame(izquierda, bg=BLANCO)
        formulario.pack(padx=22, pady=(0, 10))
        etiqueta(formulario, "Huésped", 9, True, TEXTO_SUAVE).grid(row=0, column=0, sticky="w", pady=(10, 2))
        self.combo_huesped = ttk.Combobox(formulario, state="readonly", width=34, font=fuente(11))
        self.combo_huesped.grid(row=1, column=0, columnspan=2, sticky="w", ipady=3)
        etiqueta(formulario, "Habitación", 9, True, TEXTO_SUAVE).grid(row=2, column=0, sticky="w", pady=(10, 2))
        self.combo_habitacion = ttk.Combobox(formulario, state="readonly", width=34, font=fuente(11))
        self.combo_habitacion.grid(row=3, column=0, columnspan=2, sticky="w", ipady=3)
        self.entrada = self.campo_fecha(formulario, "Fecha de entrada", 4, 0, 0)
        self.salida = self.campo_fecha(formulario, "Fecha de salida", 4, 1, 1)
        etiqueta(formulario, "Huéspedes", 9, True, TEXTO_SUAVE).grid(row=6, column=0, sticky="w", pady=(10, 2))
        self.personas = ttk.Spinbox(formulario, from_=1, to=8, width=8, font=fuente(11))
        self.personas.set(2)
        self.personas.grid(row=7, column=0, sticky="w", ipady=4)
        etiqueta(formulario, "Cupón (opcional)", 9, True, TEXTO_SUAVE).grid(row=6, column=1, sticky="w", pady=(10, 2))
        self.cupon = campo(formulario, 16)
        self.cupon.grid(row=7, column=1, sticky="w", ipady=6)
        botones = tk.Frame(izquierda, bg=BLANCO)
        botones.pack(fill="x", padx=22, pady=(8, 20))
        boton(botones, "Calcular precio", self.calcular, AZUL, "#FFFFFF").pack(side="left")
        boton(botones, "Crear reserva", self.crear).pack(side="left", padx=10)

        derecha = tarjeta(self)
        derecha.pack(side="left", fill="both", expand=True)
        etiqueta(derecha, "Resumen del precio", 14, True).pack(anchor="w", padx=22, pady=(18, 10))
        self.lineas = {}
        for clave, texto in (("noches", "Noches"), ("subtotal", "Subtotal"), ("descuento", "Descuento"),
                             ("iva", "IVA (16 %)")):
            fila = tk.Frame(derecha, bg=BLANCO)
            fila.pack(fill="x", padx=22, pady=4)
            etiqueta(fila, texto, 11, False, TEXTO_SUAVE).pack(side="left")
            valor = etiqueta(fila, "\u2014", 11, True)
            valor.pack(side="right")
            self.lineas[clave] = valor
        tk.Frame(derecha, bg=BORDE, height=1).pack(fill="x", padx=22, pady=12)
        fila_total = tk.Frame(derecha, bg=BLANCO)
        fila_total.pack(fill="x", padx=22)
        etiqueta(fila_total, "Total", 13, True).pack(side="left")
        self.total = tk.Label(fila_total, text="\u2014", font=fuente(26, True), fg=VERDE, bg=BLANCO)
        self.total.pack(side="right")
        self.nota = etiqueta(derecha, "", 9, False, TEXTO_SUAVE)
        self.nota.pack(anchor="w", padx=22, pady=(14, 0))

    def actualizar(self):
        self.mapa_huespedes = {"%d · %s" % (h["id"], h["nombre"]): h["id"]
                               for h in database.listar_huespedes(self.conexion)}
        self.combo_huesped["values"] = list(self.mapa_huespedes)
        self.mapa_habitaciones = {}
        for hab in database.listar_habitaciones(self.conexion):
            texto = "%d · %s · capacidad %d · %s por noche" % (
                hab["numero"], hab["tipo"], hab["capacidad"],
                formatear_moneda(tarifas.TARIFAS_POR_NOCHE[hab["tipo"]]))
            self.mapa_habitaciones[texto] = hab["numero"]
        self.combo_habitacion["values"] = list(self.mapa_habitaciones)

    def datos_formulario(self):
        """Valida el formulario. Devuelve un diccionario o None si falta algo."""
        huesped = self.mapa_huespedes.get(self.combo_huesped.get())
        numero = self.mapa_habitaciones.get(self.combo_habitacion.get())
        if huesped is None:
            self.app.aviso("Elige un huésped (regístralo antes si es nuevo).", False)
            return None
        if numero is None:
            self.app.aviso("Elige una habitación.", False)
            return None
        fechas = self.leer_fechas(self.entrada, self.salida)
        personas = self.leer_personas(self.personas)
        if fechas is None or personas is None:
            return None
        return {"huesped": huesped, "numero": numero, "entrada": fechas[0], "salida": fechas[1],
                "personas": personas, "cupon": self.cupon.get().strip() or None}

    def calcular(self):
        datos = self.datos_formulario()
        if datos is None:
            return None
        habitacion = database.obtener_habitacion(self.conexion, datos["numero"])
        noches = tarifas.calcular_noches(datos["entrada"], datos["salida"])
        desglose = tarifas.calcular_total(habitacion["tipo"], noches, datos["cupon"])
        self.lineas["noches"].config(text=str(noches))
        self.lineas["subtotal"].config(text=formatear_moneda(desglose["subtotal"]))
        self.lineas["descuento"].config(text="\u2212 " + formatear_moneda(desglose["descuento"]))
        self.lineas["iva"].config(text=formatear_moneda(desglose["iva"]))
        self.total.config(text=formatear_moneda(desglose["total"]))
        if datos["cupon"] and datos["cupon"].upper() not in tarifas.CUPONES:
            self.nota.config(text="El cupón no existe: no se aplicó descuento.")
        else:
            self.nota.config(text="")
        return datos

    def crear(self):
        datos = self.calcular()
        if datos is None:
            return
        ok, mensaje, reserva_id = reservas.crear_reserva(
            self.conexion, datos["huesped"], datos["numero"], datos["entrada"], datos["salida"],
            datos["personas"], datos["cupon"])
        if ok:
            self.app.aviso("Reserva #%d creada · total %s" % (reserva_id, self.total.cget("text")), True)
            self.cupon.delete(0, "end")
        else:
            self.app.aviso(mensaje, False)


class PaginaEstancias(Pagina):
    titulo = "Estancias y cobros"
    ESTADOS = ["TODAS", CONFIRMADA, EN_CURSO, FINALIZADA, CANCELADA]

    def construir(self):
        barra = tk.Frame(self, bg=FONDO)
        barra.pack(fill="x")
        etiqueta(barra, "Estado:", 10, True, TEXTO, FONDO).pack(side="left")
        self.filtro = ttk.Combobox(barra, state="readonly", values=self.ESTADOS, width=16, font=fuente(11))
        self.filtro.set("TODAS")
        self.filtro.pack(side="left", padx=10, ipady=3)
        self.filtro.bind("<<ComboboxSelected>>", lambda _e: self.actualizar())
        boton(barra, "Actualizar", self.actualizar, AZUL, "#FFFFFF").pack(side="left")

        contenedor = tarjeta(self)
        contenedor.pack(fill="both", expand=True, pady=12)
        marco, self.arbol = tabla(contenedor, [
            ("id", "Reserva", 70, "center"), ("huesped", "Huésped", 190, "w"),
            ("habitacion", "Hab.", 60, "center"), ("entrada", "Entrada", 100, "center"),
            ("salida", "Salida", 100, "center"), ("estado", "Estado", 110, "center"),
            ("total", "Total", 110, "e"), ("saldo", "Saldo", 110, "e")], 11)
        marco.pack(fill="both", expand=True, padx=2, pady=2)
        self.arbol.tag_configure(CONFIRMADA, foreground=AZUL)
        self.arbol.tag_configure(EN_CURSO, foreground=VERDE)
        self.arbol.tag_configure(FINALIZADA, foreground=TEXTO_SUAVE)
        self.arbol.tag_configure(CANCELADA, foreground=ROJO)

        acciones = tarjeta(self)
        acciones.pack(fill="x")
        interior = tk.Frame(acciones, bg=BLANCO)
        interior.pack(fill="x", padx=18, pady=14)
        boton(interior, "Check-in", self.check_in, VERDE, "#FFFFFF").pack(side="left")
        boton(interior, "Check-out", self.check_out, AZUL, "#FFFFFF").pack(side="left", padx=8)
        boton(interior, "Cancelar reserva", self.cancelar, ROJO, "#FFFFFF").pack(side="left")
        boton(interior, "Registrar pago", self.pagar).pack(side="right")
        self.metodo = ttk.Combobox(interior, state="readonly", width=14, font=fuente(11),
                                   values=["efectivo", "tarjeta", "transferencia"])
        self.metodo.set("efectivo")
        self.metodo.pack(side="right", padx=8, ipady=3)
        self.monto = campo(interior, 12)
        self.monto.pack(side="right", ipady=6)
        etiqueta(interior, "Monto $", 10, True, TEXTO_SUAVE).pack(side="right", padx=(0, 6))

    def actualizar(self):
        estado = self.filtro.get()
        filas = reportes.reservas_con_saldo(self.conexion, None if estado == "TODAS" else estado)
        llenar_tabla(self.arbol, [(f["id"], f["nombre"], f["habitacion"], f["entrada"], f["salida"],
                                   f["estado"], formatear_moneda(f["total"]),
                                   formatear_moneda(f["saldo"])) for f in filas],
                     extra=lambda fila: fila[5])

    def reserva_elegida(self):
        seleccion = self.arbol.selection()
        if not seleccion:
            self.app.aviso("Elige una reserva de la tabla.", False)
            return None
        return int(self.arbol.item(seleccion[0])["values"][0])

    def terminar(self, resultado, reserva_id=None):
        """Muestra el resultado de una acción, recarga la tabla y conserva la reserva elegida."""
        ok, mensaje = resultado
        self.app.aviso(mensaje, ok)
        self.actualizar()
        for item in self.arbol.get_children():
            if reserva_id is not None and int(self.arbol.item(item)["values"][0]) == reserva_id:
                self.arbol.selection_set(item)
                self.arbol.see(item)

    def check_in(self):
        reserva_id = self.reserva_elegida()
        if reserva_id is not None:
            self.terminar(reservas.hacer_check_in(self.conexion, reserva_id), reserva_id)

    def check_out(self):
        reserva_id = self.reserva_elegida()
        if reserva_id is not None and messagebox.askyesno("Check-out", "¿Cerrar la estancia de la reserva #%d?" % reserva_id):
            self.terminar(reservas.hacer_check_out(self.conexion, reserva_id), reserva_id)

    def cancelar(self):
        reserva_id = self.reserva_elegida()
        if reserva_id is not None and messagebox.askyesno("Cancelar", "¿Cancelar la reserva #%d?" % reserva_id):
            self.terminar(reservas.cancelar_reserva(self.conexion, reserva_id), reserva_id)

    def pagar(self):
        reserva_id = self.reserva_elegida()
        if reserva_id is None:
            return
        try:
            monto = float(self.monto.get().strip())
        except ValueError:
            self.app.aviso("El monto no es válido.", False)
            return
        resultado = reservas.registrar_pago(self.conexion, reserva_id, monto, self.metodo.get())
        if resultado[0]:
            self.monto.delete(0, "end")
        self.terminar(resultado, reserva_id)


class PaginaReportes(Pagina):
    titulo = "Reporte de ocupación"

    def construir(self):
        self.datos = []
        formulario = tarjeta(self)
        formulario.pack(fill="x")
        interior = tk.Frame(formulario, bg=BLANCO)
        interior.pack(anchor="w", padx=22, pady=(8, 16))
        self.inicio = self.campo_fecha(interior, "Desde", 0, 0, 0)
        self.fin = self.campo_fecha(interior, "Hasta", 0, 1, 6)
        boton(interior, "Generar reporte", self.generar).grid(row=1, column=2, padx=(10, 0))

        grafica = tarjeta(self)
        grafica.pack(fill="both", expand=True, pady=(14, 0))
        self.lienzo = tk.Canvas(grafica, bg=BLANCO, highlightthickness=0, height=260)
        self.lienzo.pack(fill="both", expand=True, padx=10, pady=10)
        self.lienzo.bind("<Configure>", self.dibujar)
        marco, self.arbol = tabla(grafica, [("fecha", "Fecha", 120, "center"),
                                            ("ocupadas", "Ocupadas", 100, "center"),
                                            ("total", "Habitaciones", 110, "center"),
                                            ("porcentaje", "Ocupación", 110, "center")], 4)
        marco.pack(fill="x", padx=10, pady=(0, 10))

    def actualizar(self):
        self.generar()

    def generar(self):
        inicio = leer_fecha(self.inicio.get())
        fin = leer_fecha(self.fin.get())
        if inicio is None or fin is None:
            self.app.aviso("Escribe las fechas con el formato AAAA-MM-DD.", False)
            return
        if fin < inicio or fin - inicio > timedelta(days=31):
            self.app.aviso("El rango debe ser de 0 a 31 días y la fecha final no puede ser anterior.", False)
            return
        self.datos = reportes.ocupacion_por_rango(self.conexion, inicio, fin)
        llenar_tabla(self.arbol, [(d["fecha"], d["ocupadas"], d["total"], "%.1f %%" % d["porcentaje"])
                                  for d in self.datos])
        self.dibujar()

    def dibujar(self, evento=None):
        lienzo = self.lienzo
        ancho = lienzo.winfo_width()
        alto = lienzo.winfo_height()
        lienzo.delete("all")
        if ancho < 120 or alto < 100:
            return
        izquierda, derecha, arriba, abajo = 48, 16, 16, 34
        area_ancho = ancho - izquierda - derecha
        area_alto = alto - arriba - abajo
        for porcentaje in (0, 25, 50, 75, 100):
            y = arriba + area_alto * (1 - porcentaje / 100.0)
            lienzo.create_line(izquierda, y, ancho - derecha, y, fill=BORDE)
            lienzo.create_text(izquierda - 8, y, text="%d %%" % porcentaje, anchor="e",
                               fill=TEXTO_SUAVE, font=fuente(8))
        if not self.datos:
            lienzo.create_text(ancho / 2, alto / 2, text="Genera un reporte para ver la gráfica",
                               fill=TEXTO_SUAVE, font=fuente(11))
            return
        paso = area_ancho / len(self.datos)
        ancho_barra = min(paso * 0.62, 46)
        for posicion, dato in enumerate(self.datos):
            centro = izquierda + paso * (posicion + 0.5)
            altura = area_alto * dato["porcentaje"] / 100.0
            color = VERDE if dato["porcentaje"] < 50 else (AMBAR if dato["porcentaje"] < 80 else ROJO)
            base = arriba + area_alto
            lienzo.create_rectangle(centro - ancho_barra / 2, base - altura, centro + ancho_barra / 2,
                                    base, fill=color, outline="")
            if dato["porcentaje"] > 0:
                lienzo.create_text(centro, base - altura - 8, text="%.0f" % dato["porcentaje"],
                                   fill=TEXTO, font=fuente(8, True))
            if len(self.datos) <= 16 or posicion % 2 == 0:
                lienzo.create_text(centro, base + 14, text=dato["fecha"][5:], fill=TEXTO_SUAVE,
                                   font=fuente(8))
