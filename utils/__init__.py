"""
Paquete de utilidades y manejo de errores.
"""
from utils.helpers import resource_path, calcular_edad_desde_fecha, formatear_tipo_seccion, validar_email
from utils.error_handler import mostrar_error, formatear_error

__all__ = [
    'resource_path',
    'calcular_edad_desde_fecha',
    'formatear_tipo_seccion',
    'validar_email',
    'mostrar_error',
    'formatear_error',
]

