"""Acceso a la base de datos SQLite del hotel."""
import sqlite3

from config import ARCHIVO_BD

HABITACIONES_INICIALES = [
    (101, "Sencilla", 1), (102, "Sencilla", 1), (103, "Sencilla", 1),
    (201, "Doble", 2), (202, "Doble", 2), (203, "Doble", 2), (204, "Doble", 2),
    (301, "Suite", 4), (302, "Suite", 4), (303, "Suite", 4),
]


def conectar(archivo=ARCHIVO_BD):
    conexion = sqlite3.connect(archivo)
    conexion.row_factory = sqlite3.Row
    return conexion


def crear_tablas(conexion):
    conexion.executescript(
        """
        CREATE TABLE IF NOT EXISTS habitaciones (
            numero INTEGER PRIMARY KEY,
            tipo TEXT NOT NULL,
            capacidad INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS huespedes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT NOT NULL,
            correo TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS reservas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            huesped_id INTEGER NOT NULL,
            habitacion INTEGER NOT NULL,
            entrada TEXT NOT NULL,
            salida TEXT NOT NULL,
            personas INTEGER NOT NULL,
            estado TEXT NOT NULL,
            cupon TEXT,
            subtotal REAL NOT NULL,
            descuento REAL NOT NULL,
            iva REAL NOT NULL,
            total REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS pagos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reserva_id INTEGER NOT NULL,
            monto REAL NOT NULL,
            metodo TEXT NOT NULL,
            fecha TEXT NOT NULL
        );
        """
    )
    existentes = conexion.execute("SELECT COUNT(*) FROM habitaciones").fetchone()[0]
    if existentes == 0:
        conexion.executemany(
            "INSERT INTO habitaciones (numero, tipo, capacidad) VALUES (?, ?, ?)",
            HABITACIONES_INICIALES,
        )
    conexion.commit()


def insertar_huesped(conexion, nombre, telefono, correo):
    cursor = conexion.execute(
        "INSERT INTO huespedes (nombre, telefono, correo) VALUES (?, ?, ?)",
        (nombre, telefono, correo),
    )
    conexion.commit()
    return cursor.lastrowid


def buscar_huesped_por_nombre(conexion, nombre):
    """Devuelve los huéspedes cuyo nombre contiene el texto buscado."""
    return conexion.execute(
        "SELECT * FROM huespedes WHERE nombre LIKE '%" + nombre + "%' ORDER BY nombre"
    ).fetchall()


def obtener_huesped(conexion, huesped_id):
    return conexion.execute(
        "SELECT * FROM huespedes WHERE id = ?", (huesped_id,)
    ).fetchone()


def obtener_habitacion(conexion, numero):
    return conexion.execute(
        "SELECT * FROM habitaciones WHERE numero = ?", (numero,)
    ).fetchone()


def obtener_reserva(conexion, reserva_id):
    return conexion.execute(
        "SELECT * FROM reservas WHERE id = ?", (reserva_id,)
    ).fetchone()


def listar_huespedes(conexion):
    return conexion.execute("SELECT id, nombre FROM huespedes ORDER BY nombre").fetchall()


def listar_habitaciones(conexion):
    return conexion.execute("SELECT * FROM habitaciones ORDER BY numero").fetchall()
