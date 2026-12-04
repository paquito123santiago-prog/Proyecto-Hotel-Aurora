"""Funciones de apoyo: validaciones y formato de datos."""
import re
from datetime import date, datetime


def leer_fecha(texto):
    """Convierte un texto AAAA-MM-DD en fecha. Devuelve None si no es válido."""
    try:
        return datetime.strptime(texto.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def correo_valido(correo):
    """Revisa que el correo tenga el formato usuario@dominio.ext."""
    return re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", correo.strip()) is not None


def telefono_valido(telefono):
    """El teléfono debe tener exactamente 10 dígitos."""
    return re.fullmatch(r"\d{10}", telefono.strip()) is not None


def formatear_moneda(monto):
    """Muestra un monto en pesos mexicanos, por ejemplo $1,160.00."""
    return "${:,.2f}".format(monto)


def formatear_moneda_usd(monto, tipo_cambio):
    """Muestra un monto convertido a dólares."""
    return "US${:,.2f}".format(monto / tipo_cambio)


def hoy():
    """Fecha actual del sistema."""
    return date.today()
