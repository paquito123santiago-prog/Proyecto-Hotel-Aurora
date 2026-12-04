"""Operaciones sobre reservas: disponibilidad, alta, cancelación, check-in, check-out y pagos."""
from config import (CANCELADA, CONFIRMADA, EN_CURSO, FINALIZADA, MAX_NOCHES,
                    MIN_COBRO, MIN_NOCHES)
from database import obtener_habitacion, obtener_huesped, obtener_reserva
from tarifas import calcular_noches, calcular_total
from utilidades import hoy


def validar_fechas(entrada, salida):
    """Comprueba que la salida sea posterior a la entrada y la estancia esté en el rango permitido."""
    if salida <= entrada:
        return False, "La fecha de salida debe ser posterior a la de entrada."
    noches = calcular_noches(entrada, salida)
    if noches < MIN_NOCHES or noches > MAX_NOCHES:
        return False, "La estancia debe ser de %d a %d noches." % (MIN_NOCHES, MAX_NOCHES)
    return True, ""


def habitacion_libre(conexion, numero, entrada, salida):
    """Una habitación está libre si no tiene reservas activas que se traslapen con las fechas."""
    traslapes = conexion.execute(
        "SELECT COUNT(*) FROM reservas WHERE habitacion = ? AND estado IN (?, ?) "
        "AND entrada < ? AND salida > ?",
        (numero, CONFIRMADA, EN_CURSO, salida.isoformat(), entrada.isoformat()),
    ).fetchone()[0]
    return traslapes == 0


def habitaciones_disponibles(conexion, entrada, salida, personas):
    """Lista las habitaciones libres en las fechas con capacidad suficiente."""
    filas = conexion.execute(
        "SELECT * FROM habitaciones WHERE capacidad >= ? ORDER BY numero", (personas,)
    ).fetchall()
    return [f for f in filas if habitacion_libre(conexion, f["numero"], entrada, salida)]


def crear_reserva(conexion, huesped_id, numero, entrada, salida, personas, cupon=None):
    """Crea una reserva confirmada y devuelve (ok, mensaje, reserva_id)."""
    ok, motivo = validar_fechas(entrada, salida)
    if not ok:
        return False, motivo, None
    if obtener_huesped(conexion, huesped_id) is None:
        return False, "El huésped no existe.", None
    habitacion = obtener_habitacion(conexion, numero)
    if habitacion is None:
        return False, "La habitación no existe.", None
    if personas < 1:
        return False, "Debe haber al menos un huésped.", None
    if not habitacion_libre(conexion, numero, entrada, salida):
        return False, "La habitación ya está reservada en esas fechas.", None
    noches = calcular_noches(entrada, salida)
    desglose = calcular_total(habitacion["tipo"], noches, cupon)
    cursor = conexion.execute(
        "INSERT INTO reservas (huesped_id, habitacion, entrada, salida, personas, estado, "
        "cupon, subtotal, descuento, iva, total) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (huesped_id, numero, entrada.isoformat(), salida.isoformat(), personas, CONFIRMADA,
         cupon, desglose["subtotal"], desglose["descuento"], desglose["iva"], desglose["total"]),
    )
    conexion.commit()
    return True, "Reserva creada.", cursor.lastrowid


def cancelar_reserva(conexion, reserva_id):
    """Cancela una reserva confirmada."""
    reserva = obtener_reserva(conexion, reserva_id)
    if reserva is None:
        return False, "La reserva no existe."
    if reserva["estado"] != CONFIRMADA:
        return False, "Solo se pueden cancelar reservas confirmadas."
    conexion.execute("UPDATE reservas SET estado = ? WHERE id = ?", (CANCELADA, reserva_id))
    conexion.commit()
    return True, "Reserva cancelada."


def hacer_check_in(conexion, reserva_id, fecha_actual=None):
    """Registra la llegada del huésped si la reserva está confirmada y la fecha es válida."""
    fecha_actual = fecha_actual or hoy()
    reserva = obtener_reserva(conexion, reserva_id)
    if reserva is None:
        return False, "La reserva no existe."
    if reserva["estado"] != CONFIRMADA:
        return False, "Solo se puede hacer check-in de reservas confirmadas."
    if not (reserva["entrada"] <= fecha_actual.isoformat() < reserva["salida"]):
        return False, "El check-in solo es posible entre la fecha de entrada y la de salida."
    conexion.execute("UPDATE reservas SET estado = ? WHERE id = ?", (EN_CURSO, reserva_id))
    conexion.commit()
    return True, "Check-in realizado."


def saldo_pendiente(conexion, reserva_id):
    reserva = obtener_reserva(conexion, reserva_id)
    pagado = conexion.execute(
        "SELECT COALESCE(SUM(monto), 0) FROM pagos WHERE reserva_id = ?", (reserva_id,)
    ).fetchone()[0]
    return round(reserva["total"] - pagado, 2)


def registrar_pago(conexion, reserva_id, monto, metodo, fecha_actual=None):
    """Registra un cobro sobre una reserva."""
    fecha_actual = fecha_actual or hoy()
    reserva = obtener_reserva(conexion, reserva_id)
    if reserva is None:
        return False, "La reserva no existe."
    if reserva["estado"] in (CANCELADA, FINALIZADA):
        return False, "No se puede cobrar una reserva cancelada o finalizada."
    saldo = saldo_pendiente(conexion, reserva_id)
    if monto > saldo:
        return False, "El cobro no puede ser mayor al saldo pendiente (%.2f)." % saldo
    if monto < MIN_COBRO and monto != saldo:
        return False, "Ningún cobro puede ser menor a %d pesos." % MIN_COBRO
    if monto <= 0:
        return False, "El monto debe ser positivo."
    conexion.execute(
        "INSERT INTO pagos (reserva_id, monto, metodo, fecha) VALUES (?, ?, ?, ?)",
        (reserva_id, monto, metodo, fecha_actual.isoformat()),
    )
    conexion.commit()
    return True, "Pago registrado."


def hacer_check_out(conexion, reserva_id):
    """Cierra la estancia si ya no hay saldo pendiente."""
    reserva = obtener_reserva(conexion, reserva_id)
    if reserva is None:
        return False, "La reserva no existe."
    if reserva["estado"] != EN_CURSO:
        return False, "Solo se puede hacer check-out de estancias en curso."
    saldo = saldo_pendiente(conexion, reserva_id)
    if saldo > 0:
        return False, "No se puede hacer check-out: saldo pendiente de %.2f." % saldo
    conexion.execute("UPDATE reservas SET estado = ? WHERE id = ?", (FINALIZADA, reserva_id))
    conexion.commit()
    return True, "Check-out realizado."
