"""
Control y formateo centralizado de excepciones.
"""
import traceback
from tkinter import messagebox


def formatear_error(e):
    """Devuelve el detalle del error junto con su traza en texto plano."""
    error_msg = traceback.format_exc()
    return f"{str(e)}\n\n{error_msg}"


def mostrar_error(e):
    """Muestra una ventana emergente con el detalle del error en la interfaz Tkinter."""
    messagebox.showerror("Error", formatear_error(e))

