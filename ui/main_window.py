"""
Ventana principal del sistema CRM, navegación superior y montaje de pestañas por rol.
"""
from datetime import datetime
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from config import COLORS
from ui.views import (
    ProspectosView,
    ClientesView,
    VentasView,
    CursosView,
    UsuariosView,
    DashboardView,
    ClasificacionesView,
    PapeleraView,
)
from ui.dialogs import abrir_modal_agenda_hoy, abrir_modal_nueva_venta
from utils.helpers import resource_path
from utils.error_handler import mostrar_error


class MainWindow:
    def __init__(
        self,
        root,
        auth_service,
        prospectos_service,
        clientes_service,
        ventas_service,
        cursos_service,
        usuarios_service,
        dashboard_service
    ):
        self.root = root
        self.auth = auth_service
        self.prospectos_service = prospectos_service
        self.clientes_service = clientes_service
        self.ventas_service = ventas_service
        self.cursos_service = cursos_service
        self.usuarios_service = usuarios_service
        self.dashboard_service = dashboard_service

        self.views = []
        self.prospectos_view = None
        self.clientes_view = None
        self.ventas_view = None

        self.build_window()

    def build_window(self):
        try:
            self.window = tk.Toplevel()
            self.window.title(f"CCIE CRM - {self.auth.get_current_user()['nombre']}")
            self.window.state('zoomed')
            self.window.configure(bg=COLORS['background'])
            self.window.protocol("WM_DELETE_WINDOW", self.cerrar_app)

            try:
                self.window.iconbitmap(resource_path("assets/logo_ccie.ico"))
            except Exception:
                pass

            self.window.focus_force()

            self.style = ttk.Style()
            self.style.theme_use('clam')
            self.style.configure('TFrame', background=COLORS['background'])
            self.style.configure('TLabel', background=COLORS['background'], font=('Segoe UI', 10))
            self.style.configure('TButton', font=('Segoe UI', 10))
            self.style.configure('Treeview', font=('Segoe UI', 10), rowheight=28)
            self.style.configure('Treeview.Heading', font=('Segoe UI', 11, 'bold'))

            def acelerar_scroll_horizontal(event):
                velocidad = 4
                if event.delta:
                    try:
                        event.widget.xview_scroll(int(-1 * (event.delta / 120) * velocidad), "units")
                    except Exception:
                        pass

            self.window.bind_class("Treeview", "<Shift-MouseWheel>", acelerar_scroll_horizontal)

            def foco_siguiente(event):
                event.widget.tk_focusNext().focus_set()
                return "break"

            def foco_anterior(event):
                event.widget.tk_focusPrev().focus_set()
                return "break"

            for clase in ('Entry', 'TEntry', 'TCombobox'):
                self.window.bind_class(clase, '<Down>', foco_siguiente)
                self.window.bind_class(clase, '<Up>', foco_anterior)

            self.create_menu()

            self.notebook = ttk.Notebook(self.window)
            self.notebook.pack(expand=True, fill='both', padx=15, pady=15)

            if self.auth.is_admin():
                self.create_admin_tabs()
            elif self.auth.is_executive():
                self.create_executive_tabs()
            elif self.auth.is_advisor():
                self.create_advisor_tabs()

            self.status_bar = tk.Label(
                self.window,
                text=(
                    f"👤 Usuario: {self.auth.get_current_user()['nombre']} | "
                    f"Perfil: {self.auth.current_user_profile} | "
                    f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
                ),
                relief='sunken',
                anchor='w',
                bg=COLORS['primary'],
                fg=COLORS['white'],
                font=('Segoe UI', 10)
            )
            self.status_bar.pack(side='bottom', fill='x')

            self.window.focus()
            self.window.after(800, lambda: self.ver_seguimientos_hoy(silencioso=True))
        except Exception as e:
            mostrar_error(e)

    def create_menu(self):
        menubar = tk.Menu(self.window)
        self.window.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=file_menu)
        file_menu.add_command(label="Cerrar Sesión", command=self.logout)
        file_menu.add_separator()
        file_menu.add_command(label="Salir", command=self.cerrar_app)

        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Ayuda", menu=help_menu)
        help_menu.add_command(label="Acerca de", command=self.show_about)

    def create_admin_tabs(self):
        self.prospectos_view = ProspectosView(
            self.notebook, self, self.prospectos_service, self.usuarios_service, self.auth
        )
        self.clientes_view = ClientesView(
            self.notebook, self, self.clientes_service, self.auth
        )
        self.ventas_view = VentasView(
            self.notebook, self, self.ventas_service
        )
        cursos_view = CursosView(
            self.notebook, self, self.cursos_service
        )
        usuarios_view = UsuariosView(
            self.notebook, self, self.usuarios_service, self.auth
        )
        dashboard_view = DashboardView(
            self.notebook, self, self.dashboard_service, self.usuarios_service, self.auth
        )
        clasificaciones_view = ClasificacionesView(
            self.notebook, self, self.prospectos_service, self.auth
        )
        papelera_view = PapeleraView(
            self.notebook, self, self.prospectos_service
        )

        self.notebook.add(self.prospectos_view, text="📋 Prospectos")
        self.notebook.add(self.clientes_view, text="👤 Clientes")
        self.notebook.add(self.ventas_view, text="💰 Ventas")
        self.notebook.add(cursos_view, text="📚 Cursos")
        self.notebook.add(usuarios_view, text="👥 Usuarios")
        self.notebook.add(dashboard_view, text="📊 Dashboard")
        self.notebook.add(clasificaciones_view, text="⭐ Clasificaciones")
        self.notebook.add(papelera_view, text="🗑️ Papelera")

        self.views = [
            self.prospectos_view,
            self.clientes_view,
            self.ventas_view,
            cursos_view,
            usuarios_view,
            dashboard_view,
            clasificaciones_view,
            papelera_view,
        ]

    def create_executive_tabs(self):
        self.prospectos_view = ProspectosView(
            self.notebook, self, self.prospectos_service, self.usuarios_service, self.auth
        )
        self.clientes_view = ClientesView(
            self.notebook, self, self.clientes_service, self.auth
        )
        self.ventas_view = VentasView(
            self.notebook, self, self.ventas_service
        )
        dashboard_view = DashboardView(
            self.notebook, self, self.dashboard_service, self.usuarios_service, self.auth
        )
        clasificaciones_view = ClasificacionesView(
            self.notebook, self, self.prospectos_service, self.auth
        )

        self.notebook.add(self.prospectos_view, text="📋 Prospectos")
        self.notebook.add(self.clientes_view, text="👤 Clientes")
        self.notebook.add(self.ventas_view, text="💰 Ventas")
        self.notebook.add(dashboard_view, text="📊 Dashboard")
        self.notebook.add(clasificaciones_view, text="⭐ Clasificaciones")

        self.views = [
            self.prospectos_view,
            self.clientes_view,
            self.ventas_view,
            dashboard_view,
            clasificaciones_view,
        ]

    def create_advisor_tabs(self):
        self.prospectos_view = ProspectosView(
            self.notebook, self, self.prospectos_service, self.usuarios_service, self.auth
        )
        self.clientes_view = ClientesView(
            self.notebook, self, self.clientes_service, self.auth
        )
        dashboard_view = DashboardView(
            self.notebook, self, self.dashboard_service, self.usuarios_service, self.auth
        )
        clasificaciones_view = ClasificacionesView(
            self.notebook, self, self.prospectos_service, self.auth
        )

        self.notebook.add(self.prospectos_view, text="📋 Mis Prospectos")
        self.notebook.add(self.clientes_view, text="👤 Mis Clientes")
        self.notebook.add(dashboard_view, text="📊 Mi Dashboard")
        self.notebook.add(clasificaciones_view, text="⭐ Clasificaciones")

        self.views = [
            self.prospectos_view,
            self.clientes_view,
            dashboard_view,
            clasificaciones_view,
        ]

    # ==================== ACCIONES TRANSVERSALES ====================
    def refrescar_vistas(self):
        """Refresca todas las pestañas activas del usuario."""
        for view in self.views:
            try:
                if view.winfo_exists():
                    view.refresh()
            except Exception:
                pass

    def ir_a_prospecto(self, prospecto_id):
        """Cambia a la pestaña de Prospectos y selecciona la fila solicitada."""
        if not self.prospectos_view:
            return False
        self.notebook.select(self.prospectos_view)
        return self.prospectos_view.seleccionar_fila_por_id(prospecto_id)

    def ver_seguimientos_hoy(self, silencioso=False):
        abrir_modal_agenda_hoy(
            self.window,
            self.prospectos_service,
            self.auth,
            on_ir_prospecto=self.ir_a_prospecto,
            on_refresh_all=self.refrescar_vistas,
            silencioso=silencioso
        )

    def abrir_nueva_venta(self):
        numeros_preseleccionados = []
        try:
            current_tab = self.notebook.tab(self.notebook.select(), "text")
            if "Ventas" in current_tab and self.ventas_view:
                numeros_preseleccionados = self.ventas_view.obtener_numeros_alumnos_seleccionados()
            elif "Clientes" in current_tab and self.clientes_view:
                numeros_preseleccionados = self.clientes_view.obtener_numeros_alumnos_seleccionados()
        except Exception:
            pass

        abrir_modal_nueva_venta(
            self.window,
            self.ventas_service,
            self.clientes_service,
            self.cursos_service,
            self.usuarios_service,
            self.auth,
            numeros_alumnos_preseleccionados=numeros_preseleccionados,
            on_success=self.refrescar_vistas
        )

    def exportar_ventas_csv(self):
        try:
            archivo = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("Archivos Excel/CSV", "*.csv"), ("Todos los archivos", "*.*")],
                title="Guardar Historial de Ventas"
            )
            if not archivo:
                return

            es_asesor = self.auth.is_advisor()
            vendedor_id = self.auth.get_current_user()['id'] if es_asesor else None
            self.ventas_service.exportar_ventas_csv(archivo, es_asesor=es_asesor, vendedor_id=vendedor_id)
            messagebox.showinfo("✅ Éxito", "Reporte exportado correctamente.")
        except Exception as e:
            mostrar_error(e)

    # ==================== SESIÓN Y CIERRE ====================
    def cerrar_app(self):
        if messagebox.askyesno("Salir", "¿Estás seguro de que deseas salir?"):
            self.window.quit()
            self.window.destroy()
            sys.exit()

    def logout(self):
        try:
            self.auth.logout()
            self.window.destroy()
            self.root.deiconify()
            self.root.state('zoomed')
        except Exception as e:
            mostrar_error(e)

    def show_about(self):
        messagebox.showinfo(
            "Acerca de CCIE CRM",
            "🏢 Sistema CRM para Centro de Estudios Inmobiliarios\n"
            "Basado en el diseño de AMPI México\n"
            "Versión 2.0 - Lógica Prospecto → Cliente\n"
            "Desarrollado para gestión de cursos y prospectos\n\n"
            "© 2024 CCIE - Todos los derechos reservados"
        )

