"""
Vista (Pestaña) de Clasificaciones y Termómetro de Prospectos (Lead Scoring).
"""
import tkinter as tk
from tkinter import ttk

from config import COLORS
from utils.error_handler import mostrar_error


class ClasificacionesView(ttk.Frame):
    def __init__(self, parent, main_window_controller, prospectos_service, auth_service):
        super().__init__(parent)
        self.controller = main_window_controller
        self.prospectos_service = prospectos_service
        self.auth = auth_service

        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        try:
            main_frame = ttk.Frame(self)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            tk.Label(
                main_frame,
                text="🏆 Ranking de Prospectos Activos",
                font=('Segoe UI', 14, 'bold'),
                bg=COLORS['background']
            ).pack(anchor='w', pady=(0, 10))

            columns = ('ID', 'Nombre', 'Teléfono', 'Tipo / Sección', 'Vendedor', 'Puntuación', 'Termómetro')
            self.tree = ttk.Treeview(
                main_frame,
                columns=columns,
                displaycolumns=columns[1:],
                show='headings',
                height=18
            )

            col_widths = [40, 200, 120, 280, 150, 100, 120]
            for col, width in zip(columns, col_widths):
                self.tree.heading(col, text=col)
                alineacion = 'center' if col in ('Puntuación', 'Termómetro') else 'w'
                self.tree.column(col, width=width, minwidth=50, anchor=alineacion)

            scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=self.tree.yview)
            self.tree.configure(yscrollcommand=scrollbar.set)

            self.tree.pack(side='left', fill='both', expand=True)
            scrollbar.pack(side='right', fill='y')
        except Exception as e:
            mostrar_error(e)

    def refresh(self):
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)

            vendedor_id = self.auth.get_current_user()['id'] if self.auth.is_advisor() else None
            prospectos = self.prospectos_service.obtener_clasificaciones(vendedor_id)

            for p in prospectos:
                self.tree.insert('', 'end', values=(
                    p['id'],
                    p['nombre'],
                    p.get('telefono') or '',
                    p['tipo_mostrar'],
                    p.get('vendedor') or 'Sin asignar',
                    f"{p['score']} pts",
                    p['nivel_termometro']
                ))
        except Exception as e:
            mostrar_error(e)

