"""
Funciones auxiliares de uso general (rutas de recursos, fechas, validaciones y formato).
"""
import os
import re
import sys
from datetime import datetime


def resource_path(relative_path):
    """Obtiene la ruta absoluta al recurso, funciona en código fuente y en el .exe de PyInstaller."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    candidate = os.path.join(base_path, relative_path)
    if os.path.exists(candidate):
        return candidate

    # Fallback por si se solicita solo el nombre del archivo y está en assets/
    assets_candidate = os.path.join(base_path, "assets", os.path.basename(relative_path))
    if os.path.exists(assets_candidate):
        return assets_candidate

    return candidate


def calcular_edad_desde_fecha(dia, mes, anio):
    """Calcula la edad en años cumplidos a partir de día, mes y año."""
    if str(dia) in ('Día', '') or str(mes) in ('Mes', '') or str(anio) in ('Año', ''):
        return None
    try:
        f_nac = datetime.strptime(f"{int(dia):02d}/{int(mes):02d}/{int(anio)}", "%d/%m/%Y")
        hoy = datetime.now()
        edad = hoy.year - f_nac.year - ((hoy.month, hoy.day) < (f_nac.month, f_nac.day))
        return edad if edad >= 0 else None
    except ValueError:
        return None


def formatear_tipo_seccion(tipo, numero_seccion=None, nombre_seccion=None):
    """Formatea el tipo de prospecto/cliente junto con su sección AMPI si aplica."""
    tipo_limpio = tipo or 'Sin tipo'
    if tipo_limpio in ('Afiliado', 'Asociado') and numero_seccion:
        if nombre_seccion:
            return f"{tipo_limpio} ({numero_seccion} - {nombre_seccion})"
        return f"{tipo_limpio} ({numero_seccion})"
    return tipo_limpio


def validar_email(email):
    """Valida el formato básico de un correo electrónico."""
    if not email:
        return False
    return bool(re.match(r"[^@]+@[^@]+\.[^@]+", str(email).strip()))

