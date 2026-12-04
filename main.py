"""Punto de entrada del sistema de reservas del Hotel Aurora (interfaz gráfica con tkinter)."""
import os

import database
from interfaz import AplicacionHotel


def main():
    conexion = database.conectar()
    database.crear_tablas(conexion)
    aplicacion = AplicacionHotel(conexion)
    aplicacion.mainloop()
    conexion.close()


if __name__ == "__main__":
    main()
