"""Configuración general del sistema de reservas del Hotel Aurora."""

NOMBRE_HOTEL = "Hotel Aurora"
ARCHIVO_BD = "hotel.db"

# Parámetros de negocio
IVA = 0.16
MIN_NOCHES = 1
MAX_NOCHES = 30
MIN_COBRO = 10.0
DESCUENTO_MAXIMO = 0.30
HORAS_PENALIZACION = 24
MAX_INTENTOS = 3

# Cuenta de recepción
USUARIO_RECEPCION = "recepcion"
CONTRASENA_RECEPCION = "Hotel2026!"

# Estados válidos de una reserva
CONFIRMADA = "CONFIRMADA"
EN_CURSO = "EN_CURSO"
FINALIZADA = "FINALIZADA"
CANCELADA = "CANCELADA"
