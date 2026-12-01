"""
Paquete de Vistas (Pestañas independientes como Frames de Tkinter).
"""
from ui.views.prospectos_view import ProspectosView
from ui.views.clientes_view import ClientesView
from ui.views.ventas_view import VentasView
from ui.views.cursos_view import CursosView
from ui.views.usuarios_view import UsuariosView
from ui.views.dashboard_view import DashboardView
from ui.views.clasificaciones_view import ClasificacionesView
from ui.views.papelera_view import PapeleraView

__all__ = [
    'ProspectosView',
    'ClientesView',
    'VentasView',
    'CursosView',
    'UsuariosView',
    'DashboardView',
    'ClasificacionesView',
    'PapeleraView',
]

