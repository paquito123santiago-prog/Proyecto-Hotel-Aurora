"""Reportes de ocupación y de reservas."""
from config import CONFIRMADA, EN_CURSO


def ocupacion_del_dia(conexion, fecha):
    """Calcula cuántas habitaciones están ocupadas o reservadas en una fecha."""
    total = conexion.execute("SELECT COUNT(*) FROM habitaciones").fetchone()[0]
    ocupadas = conexion.execute(
        "SELECT COUNT(DISTINCT habitacion) FROM reservas WHERE estado IN (?, ?) "
        "AND entrada <= ? AND salida > ?",
        (CONFIRMADA, EN_CURSO, fecha.isoformat(), fecha.isoformat()),
    ).fetchone()[0]
    porcentaje = round(100.0 * ocupadas / total, 1) if total else 0.0
    return {"fecha": fecha.isoformat(), "total": total, "ocupadas": ocupadas,
            "porcentaje": porcentaje}


def ocupacion_por_rango(conexion, inicio, fin):
    """Devuelve la ocupación de cada día entre dos fechas, ambas incluidas."""
    from datetime import timedelta

    resultados = []
    dia = inicio
    while dia <= fin:
        try:
            resultados.append(ocupacion_del_dia(conexion, dia))
        except:
            pass
        dia = dia + timedelta(days=1)
    return resultados


def resumen_del_dia(conexion, fecha):
    """Datos del panel principal: ocupación, llegadas y estancias en curso."""
    datos = ocupacion_del_dia(conexion, fecha)
    llegadas = conexion.execute(
        "SELECT COUNT(*) FROM reservas WHERE estado = ? AND entrada = ?",
        (CONFIRMADA, fecha.isoformat()),
    ).fetchone()[0]
    en_curso = conexion.execute(
        "SELECT COUNT(*) FROM reservas WHERE estado = ?", (EN_CURSO,)
    ).fetchone()[0]
    datos["llegadas"] = llegadas
    datos["en_curso"] = en_curso
    return datos


def estado_habitaciones(conexion, fecha):
    """Devuelve cada habitación con el estado de la reserva activa que cubre la fecha (si hay)."""
    return conexion.execute(
        "SELECT h.numero, h.tipo, h.capacidad, r.estado "
        "FROM habitaciones h LEFT JOIN reservas r ON r.habitacion = h.numero "
        "AND r.estado IN (?, ?) AND r.entrada <= ? AND r.salida > ? ORDER BY h.numero",
        (CONFIRMADA, EN_CURSO, fecha.isoformat(), fecha.isoformat()),
    ).fetchall()


def reservas_con_saldo(conexion, estado=None):
    """Lista las reservas con su saldo pendiente; si se da un estado, solo las de ese estado."""
    consulta = (
        "SELECT r.id, h.nombre, r.habitacion, r.entrada, r.salida, r.estado, r.total, "
        "r.total - COALESCE((SELECT SUM(p.monto) FROM pagos p WHERE p.reserva_id = r.id), 0) AS saldo "
        "FROM reservas r JOIN huespedes h ON h.id = r.huesped_id"
    )
    parametros = ()
    if estado:
        consulta += " WHERE r.estado = ?"
        parametros = (estado,)
    consulta += " ORDER BY r.entrada DESC, r.id DESC"
    return conexion.execute(consulta, parametros).fetchall()
