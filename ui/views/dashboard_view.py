"""
Vista (Pestaña) de Dashboard como un Frame independiente.
Soporta tanto el modo Administrador / Directivo como el modo Asesor ('Mi Dashboard').
"""
import tkinter as tk
from tkinter import ttk

from config import COLORS
from ui.dialogs.usuario_modal import abrir_modal_meta_general
from utils.error_handler import mostrar_error


class DashboardView(ttk.Frame):
    def __init__(self, parent, main_window_controller, dashboard_service, usuarios_service, auth_service):
        super().__init__(parent)
        self.controller = main_window_controller
        self.dashboard_service = dashboard_service
        self.usuarios_service = usuarios_service
        self.auth = auth_service
        self.es_asesor = self.auth.is_advisor()

        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        try:
            main_frame = ttk.Frame(self)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            if self.es_asesor:
                self.metrics_frame = ttk.LabelFrame(main_frame, text="📊 Mis Métricas")
                self.metrics_frame.pack(fill='x', pady=(0, 10))

                seguimiento_frame = ttk.LabelFrame(main_frame, text="📋 Mis Prospectos Activos")
                seguimiento_frame.pack(fill='both', expand=True)

                self.seguimiento_tree = ttk.Treeview(
                    seguimiento_frame,
                    columns=('Nombre', 'Estado', 'Fecha'),
                    show='headings',
                    height=8
                )
                self.seguimiento_tree.heading('Nombre', text='Nombre')
                self.seguimiento_tree.heading('Estado', text='Estado')
                self.seguimiento_tree.heading('Fecha', text='Fecha Registro')
                self.seguimiento_tree.column('Nombre', width=300)
                self.seguimiento_tree.column('Estado', width=150)
                self.seguimiento_tree.column('Fecha', width=200)
                self.seguimiento_tree.pack(fill='both', expand=True, padx=10, pady=10)
            else:
                self.metrics_frame = ttk.LabelFrame(main_frame, text="📊 Métricas Generales")
                self.metrics_frame.pack(fill='x', pady=(0, 10))

                vendedores_frame = ttk.LabelFrame(main_frame, text="🏆 Ventas por Vendedor")
                vendedores_frame.pack(fill='x', pady=(0, 10))

                if self.auth.is_admin():
                    action_frame_dash = ttk.Frame(vendedores_frame)
                    action_frame_dash.pack(fill='x', padx=10, pady=5)
                    ttk.Button(
                        action_frame_dash, text="🎯 Definir Meta", command=self.definir_meta
                    ).pack(side='right')

                self.vendedores_tree = ttk.Treeview(
                    vendedores_frame,
                    columns=('ID', 'Vendedor', 'Ventas', 'Total', 'Meta', 'Progreso'),
                    show='headings',
                    height=6
                )
                self.vendedores_tree.heading('ID', text='ID')
                self.vendedores_tree.heading('Vendedor', text='Vendedor')
                self.vendedores_tree.heading('Ventas', text='Número de Ventas')
                self.vendedores_tree.heading('Total', text='Total Vendido')
                self.vendedores_tree.heading('Meta', text='Meta Asignada')
                self.vendedores_tree.heading('Progreso', text='% Progreso')
                self.vendedores_tree.column('ID', width=40)
                self.vendedores_tree.column('Vendedor', width=200)
                self.vendedores_tree.column('Ventas', width=120)
                self.vendedores_tree.column('Total', width=150)
                self.vendedores_tree.column('Meta', width=150)
                self.vendedores_tree.column('Progreso', width=120, anchor='center')
                self.vendedores_tree.pack(fill='x', padx=10, pady=10)

                seguimiento_frame = ttk.LabelFrame(main_frame, text="📋 Últimos Prospectos Activos")
                seguimiento_frame.pack(fill='both', expand=True)

                self.seguimiento_tree = ttk.Treeview(
                    seguimiento_frame,
                    columns=('Nombre', 'Estado', 'Vendedor', 'Fecha'),
                    show='headings',
                    height=8
                )
                self.seguimiento_tree.heading('Nombre', text='Nombre')
                self.seguimiento_tree.heading('Estado', text='Estado')
                self.seguimiento_tree.heading('Vendedor', text='Vendedor')
                self.seguimiento_tree.heading('Fecha', text='Fecha Registro')
                self.seguimiento_tree.column('Nombre', width=220)
                self.seguimiento_tree.column('Estado', width=130)
                self.seguimiento_tree.column('Vendedor', width=150)
                self.seguimiento_tree.column('Fecha', width=150)
                self.seguimiento_tree.pack(fill='both', expand=True, padx=10, pady=10)
        except Exception as e:
            mostrar_error(e)

    def refresh(self):
        try:
            if not hasattr(self, 'metrics_frame') or not self.metrics_frame.winfo_exists():
                return

            for widget in self.metrics_frame.winfo_children():
                widget.destroy()

            if self.es_asesor:
                vendedor_id = self.auth.get_current_user()['id']
                datos = self.dashboard_service.obtener_datos_dashboard_asesor(vendedor_id)
                m = datos['metricas']

                metrics = [
                    ("📋 P. Activos", m['activos'], COLORS['warning']),
                    ("🗃️ P. Históricos", m['historicos'], '#757575'),
                    ("👤 Clientes", m['clientes'], COLORS['primary']),
                    ("💰 Ventas", m['ventas'], COLORS['secondary']),
                    ("💵 Ingresos", f"${m['ingresos']:,.2f}", COLORS['success']),
                    ("🎯 Mi Meta", f"${m['meta']:,.2f}", COLORS['gold'])
                ]

                for i, (label, value, color) in enumerate(metrics):
                    frame = tk.Frame(self.metrics_frame, bg=COLORS['white'], relief='solid', bd=1)
                    frame.grid(row=0, column=i, padx=12, pady=15, sticky='nsew')
                    tk.Label(frame, text=label, font=("Segoe UI", 12), bg=COLORS['white']).pack(pady=(10, 5))
                    tk.Label(
                        frame, text=str(value), font=("Segoe UI", 20, "bold"), bg=COLORS['white'], fg=color
                    ).pack(pady=(5, 10))

                for item in self.seguimiento_tree.get_children():
                    self.seguimiento_tree.delete(item)

                for p in datos['ultimos_prospectos']:
                    self.seguimiento_tree.insert('', 'end', values=(
                        p['nombre'],
                        p['estado'],
                        p.get('fecha_registro') or ''
                    ))
            else:
                datos = self.dashboard_service.obtener_datos_dashboard_general()
                m = datos['metricas']

                metrics = [
                    ("📋 P. Activos", m['activos'], COLORS['warning']),
                    ("🗃️ P. Históricos", m['historicos'], '#757575'),
                    ("👤 Clientes", m['clientes'], COLORS['primary']),
                    ("💰 Ventas", m['ventas'], COLORS['secondary']),
                    ("💵 Ingresos", f"${m['ingresos']:,.2f}", COLORS['success'])
                ]

                for i, (label, value, color) in enumerate(metrics):
                    frame = tk.Frame(self.metrics_frame, bg=COLORS['white'], relief='solid', bd=1)
                    frame.grid(row=0, column=i, padx=15, pady=15, sticky='nsew')
                    tk.Label(frame, text=label, font=("Segoe UI", 12), bg=COLORS['white']).pack(pady=(10, 5))
                    tk.Label(
                        frame, text=str(value), font=("Segoe UI", 20, "bold"), bg=COLORS['white'], fg=color
                    ).pack(pady=(5, 10))

                for item in self.vendedores_tree.get_children():
                    self.vendedores_tree.delete(item)

                for v in datos['ventas_vendedores']:
                    self.vendedores_tree.insert('', 'end', values=(
                        v['id'],
                        v['vendedor'],
                        v['num_ventas'],
                        f"${v['total_num']:,.2f}",
                        f"${v['meta_num']:,.2f}",
                        v['progreso_str']
                    ))

                for item in self.seguimiento_tree.get_children():
                    self.seguimiento_tree.delete(item)

                for p in datos['ultimos_prospectos']:
                    self.seguimiento_tree.insert('', 'end', values=(
                        p['nombre'],
                        p['estado'],
                        p.get('vendedor') or 'Sin asignar',
                        p.get('fecha_registro') or ''
                    ))
        except Exception as e:
            mostrar_error(e)

    def definir_meta(self):
        abrir_modal_meta_general(
            self.winfo_toplevel(),
            self.usuarios_service,
            on_success=self.refresh
        )

