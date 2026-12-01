"""
Punto de entrada principal para arrancar la aplicación de escritorio CRM CCIE-AMPI.
"""
import sys
import tkinter as tk

from database import DatabaseManager
from services import (
    AuthService,
    ProspectosService,
    ClientesService,
    VentasService,
    CursosService,
    UsuariosService,
    DashboardService,
)
from ui import LoginWindow, MainWindow
from utils.helpers import resource_path
from utils.error_handler import mostrar_error


class MainApp:
    def __init__(self):
        try:
            self.db = DatabaseManager()

            # Inicialización de servicios de negocio (0% Tkinter)
            self.auth = AuthService(self.db)
            self.prospectos_service = ProspectosService(self.db)
            self.clientes_service = ClientesService(self.db)
            self.ventas_service = VentasService(self.db)
            self.cursos_service = CursosService(self.db)
            self.usuarios_service = UsuariosService(self.db)
            self.dashboard_service = DashboardService(self.db)

            self.root = tk.Tk()
            try:
                self.root.iconbitmap(default=resource_path("assets/logo_ccie.ico"))
            except Exception:
                pass

            self.main_window = None
            self.login_window = LoginWindow(self.root, self.auth, self)
            self.root.mainloop()
        except Exception as e:
            mostrar_error(e)
            sys.exit(1)

    def create_main_window(self):
        self.main_window = MainWindow(
            root=self.root,
            auth_service=self.auth,
            prospectos_service=self.prospectos_service,
            clientes_service=self.clientes_service,
            ventas_service=self.ventas_service,
            cursos_service=self.cursos_service,
            usuarios_service=self.usuarios_service,
            dashboard_service=self.dashboard_service
        )


if __name__ == "__main__":
    try:
        app = MainApp()
    except Exception as e:
        mostrar_error(e)
        sys.exit(1)

