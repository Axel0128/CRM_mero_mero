"""
Control y formateo centralizado de excepciones.
"""
import traceback

try:
    from tkinter import messagebox
except ImportError:
    messagebox = None


def formatear_error(e):
    """Devuelve el detalle del error junto con su traza en texto plano."""
    error_msg = traceback.format_exc()
    return f"{str(e)}\n\n{error_msg}"


def mostrar_error(e):
    """Muestra una ventana emergente con el detalle del error en la interfaz Tkinter (o imprime en consola web)."""
    detalle = formatear_error(e)
    if messagebox is not None:
        messagebox.showerror("Error", detalle)
    else:
        print(f"Error: {detalle}")

