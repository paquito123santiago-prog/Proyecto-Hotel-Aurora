"""Inicio de sesión del personal de recepción."""
from config import CONTRASENA_RECEPCION, MAX_INTENTOS, USUARIO_RECEPCION

_intentos_fallidos = {}


def usuario_bloqueado(usuario):
    return _intentos_fallidos.get(usuario, 0) >= MAX_INTENTOS


def iniciar_sesion(usuario, contrasena):
    """Devuelve (True, mensaje) si el acceso es correcto; si no, (False, motivo)."""
    if usuario_bloqueado(usuario):
        return False, "Usuario bloqueado por demasiados intentos fallidos."
    if usuario == USUARIO_RECEPCION and contrasena == CONTRASENA_RECEPCION:
        _intentos_fallidos[usuario] = 0
        return True, "Bienvenido, " + usuario + "."
    _intentos_fallidos[usuario] = _intentos_fallidos.get(usuario, 0) + 1
    restantes = MAX_INTENTOS - _intentos_fallidos[usuario]
    if restantes <= 0:
        return False, "Usuario bloqueado por demasiados intentos fallidos."
    return False, "Usuario o contraseña incorrectos. Intentos restantes: %d." % restantes
