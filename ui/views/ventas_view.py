"""
Vista (Pestaña) de Ventas como un Frame independiente.
"""
from tkinter import ttk

from utils.error_handler import mostrar_error


class VentasView(ttk.Frame):
    def __init__(self, parent, main_window_controller, ventas_service):
        super().__init__(parent)
        self.controller = main_window_controller
        self.ventas_service = ventas_service

        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        try:
            main_frame = ttk.Frame(self)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            action_frame = ttk.Frame(main_frame)
            action_frame.pack(fill='x', pady=(0, 10))
            ttk.Button(
                action_frame, text="➕ Nueva Venta", command=self.controller.abrir_nueva_venta
            ).pack(side='left', padx=5)
            ttk.Button(
                action_frame, text="📊 Exportar Ventas (Excel)", command=self.controller.exportar_ventas_csv
            ).pack(side='right', padx=5)

            columns = ('ID', 'N° Alumno', 'Cliente', 'Curso', 'Vendedor', 'Fecha', 'Descuento', 'Monto')
            self.tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=18)

            col_widths = [40, 110, 180, 220, 120, 130, 100, 100]
            for col, width in zip(columns, col_widths):
                self.tree.heading(col, text=col)
                self.tree.column(col, width=width, minwidth=50)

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

            ventas = self.ventas_service.obtener_ventas()
            for venta in ventas:
                self.tree.insert('', 'end', values=(
                    venta['id'],
                    venta['numero_alumno'],
                    venta['cliente'],
                    venta['curso'],
                    venta['vendedor'],
                    venta['fecha_venta'],
                    venta.get('descuento', 'Sin descuento'),
                    f"${venta['monto']:.2f}" if venta['monto'] else ''
                ))
        except Exception as e:
            mostrar_error(e)

    def obtener_numeros_alumnos_seleccionados(self):
        """Devuelve la lista de números de alumno de las filas seleccionadas en la tabla de ventas."""
        numeros = []
        for sel in self.tree.selection():
            vals = self.tree.item(sel)['values']
            if len(vals) > 1:
                numeros.append(vals[1])
        return numeros

