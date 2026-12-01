"""
Capa de Servicios de Negocio (0% Tkinter).
Lista para ser consumida tanto por la interfaz Tkinter como por una aplicación web Flask.
"""
from services.auth_service import AuthService
from services.prospectos_service import ProspectosService
from services.clientes_service import ClientesService
from services.ventas_service import VentasService
from services.cursos_service import CursosService
from services.usuarios_service import UsuariosService
from services.dashboard_service import DashboardService

__all__ = [
    'AuthService',
    'ProspectosService',
    'ClientesService',
    'VentasService',
    'CursosService',
    'UsuariosService',
    'DashboardService',
]

