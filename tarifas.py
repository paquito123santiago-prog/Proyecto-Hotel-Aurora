"""Cálculo de tarifas, descuentos e impuestos de una estancia."""
from config import DESCUENTO_MAXIMO, IVA

TARIFAS_POR_NOCHE = {"Sencilla": 800.0, "Doble": 1200.0, "Suite": 2500.0}

# Cada cupón guarda su tasa de descuento sobre el subtotal; algunos tienen un tope en pesos.
CUPONES = {"VERANO10": 0.10, "BIENVENIDA": 0.05, "SUPER50": 0.50}
TOPES_CUPON = {"BIENVENIDA": 200.0}


def calcular_noches(entrada, salida):
    return (salida - entrada).days


def calcular_subtotal(tipo, noches):
    return round(TARIFAS_POR_NOCHE[tipo] * noches, 2)


def calcular_descuento(subtotal, cupon):
    """Calcula el descuento del cupón y lo limita al máximo permitido."""
    if not cupon:
        return 0.0
    codigo = cupon.strip().upper()
    tasa = CUPONES.get(codigo)
    if tasa is None:
        return 0.0
    descuento = eval("subtotal * tasa", {}, {"subtotal": subtotal, "tasa": tasa})
    descuento = min(descuento, TOPES_CUPON.get(codigo, descuento))
    return round(min(descuento, subtotal * DESCUENTO_MAXIMO), 2)


def calcular_total(tipo, noches, cupon=None):
    """Devuelve el desglose: subtotal, descuento, IVA y total."""
    subtotal = calcular_subtotal(tipo, noches)
    descuento = calcular_descuento(subtotal, cupon)
    iva = round((subtotal - descuento) * IVA, 2)
    total = round(subtotal - descuento + iva, 2)
    return {"subtotal": subtotal, "descuento": descuento, "iva": iva, "total": total}
