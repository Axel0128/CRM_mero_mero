"""
Vista (Pestaña) de Clientes como un Frame independiente.
Soporta tanto la vista general (Administrador / Directivo) como la vista de Asesor ('Mis Clientes').
"""
from tkinter import ttk, messagebox

from ui.dialogs.cliente_modal import abrir_modal_editar_cliente, abrir_modal_historial_cursos
from utils.error_handler import mostrar_error


class ClientesView(ttk.Frame):
    def __init__(self, parent, main_window_controller, clientes_service, auth_service):
        super().__init__(parent)
        self.controller = main_window_controller
        self.clientes_service = clientes_service
        self.auth = auth_service
        self.es_asesor = self.auth.is_advisor()

        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        try:
            main_frame = ttk.Frame(self)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            if self.es_asesor:
                action_frame = ttk.Frame(main_frame)
                action_frame.pack(fill='x', pady=(0, 10))

                ttk.Button(
                    action_frame, text="💰 Vender Curso", command=self.controller.abrir_nueva_venta
                ).pack(side='left', padx=5)
                ttk.Button(
                    action_frame, text="📚 Ver Cursos", command=self.ver_cursos_cliente
                ).pack(side='left', padx=5)
                ttk.Button(
                    action_frame, text="📊 Exportar ventas (Excel)", command=self.controller.exportar_ventas_csv
                ).pack(side='right', padx=5)

                columns = ('N° Alumno', 'Nombre', 'Teléfono', 'Correo', 'Cursos')
                col_widths = [120, 220, 130, 200, 900]
            else:
                search_frame = ttk.LabelFrame(main_frame, text="Buscar Cliente")
                search_frame.pack(fill='x', pady=(0, 10))

                self.search_entry = ttk.Entry(search_frame, width=50, font=('Segoe UI', 11))
                self.search_entry.pack(side='left', padx=10, pady=8)
                ttk.Button(
                    search_frame, text="🔍 Buscar", command=lambda: self.buscar(self.search_entry.get())
                ).pack(side='left', padx=5, pady=8)
                ttk.Button(
                    search_frame, text="🔄 Limpiar", command=self.limpiar_busqueda
                ).pack(side='left', padx=5, pady=8)

                action_frame = ttk.Frame(main_frame)
                action_frame.pack(fill='x', pady=(0, 10))
                ttk.Button(action_frame, text="✏️ Editar", command=self.editar_cliente).pack(side='left', padx=5)
                ttk.Button(action_frame, text="🗑️ Eliminar", command=self.eliminar_cliente).pack(side='left', padx=5)
                ttk.Button(action_frame, text="📚 Ver Cursos", command=self.ver_cursos_cliente).pack(side='left', padx=5)

                columns = ('N° Alumno', 'Nombre', 'Teléfono', 'Correo', 'Edad', 'Grado', 'Cursos')
                col_widths = [110, 220, 130, 200, 60, 150, 800]

            tree_frame = ttk.Frame(main_frame)
            tree_frame.pack(fill='both', expand=True)

            v_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical')
            v_scrollbar.pack(side='right', fill='y')
            h_scrollbar = ttk.Scrollbar(tree_frame, orient='horizontal')
            h_scrollbar.pack(side='bottom', fill='x')

            self.tree = ttk.Treeview(
                tree_frame,
                columns=columns,
                show='headings',
                height=18,
                yscrollcommand=v_scrollbar.set,
                xscrollcommand=h_scrollbar.set
            )

            v_scrollbar.config(command=self.tree.yview)
            h_scrollbar.config(command=self.tree.xview)

            for col, width in zip(columns, col_widths):
                self.tree.heading(col, text=col)
                self.tree.column(col, width=width, minwidth=100, stretch=False)

            self.tree.pack(side='left', fill='both', expand=True)
        except Exception as e:
            mostrar_error(e)

    def refresh(self):
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)

            if self.es_asesor:
                vendedor_id = self.auth.get_current_user()['id']
                clientes = self.clientes_service.obtener_clientes_asesor(vendedor_id)
                for cliente in clientes:
                    self.tree.insert('', 'end', values=(
                        cliente['numero_alumno'],
                        cliente['nombre'],
                        cliente.get('telefono') or '',
                        cliente.get('correo') or '',
                        cliente['cursos_mostrar']
                    ))
            else:
                clientes = self.clientes_service.obtener_clientes()
                for cliente in clientes:
                    self.tree.insert('', 'end', values=(
                        cliente['numero_alumno'],
                        cliente['nombre'],
                        cliente.get('telefono') or '',
                        cliente.get('correo') or '',
                        cliente.get('edad') or '',
                        cliente.get('grado_estudios') or '',
                        cliente.get('cursos') or ''
                    ))
        except Exception as e:
            mostrar_error(e)

    def limpiar_busqueda(self):
        if hasattr(self, 'search_entry'):
            self.search_entry.delete(0, 'end')
        self.refresh()

    def buscar(self, term):
        try:
            if not term or not term.strip():
                self.refresh()
                return

            for item in self.tree.get_children():
                self.tree.delete(item)

            clientes = self.clientes_service.buscar_clientes(term)
            for cliente in clientes:
                self.tree.insert('', 'end', values=(
                    cliente['numero_alumno'],
                    cliente['nombre'],
                    cliente.get('telefono') or '',
                    cliente.get('correo') or '',
                    cliente.get('edad') or '',
                    cliente.get('grado_estudios') or '',
                    cliente.get('cursos') or ''
                ))
        except Exception as e:
            mostrar_error(e)

    def obtener_numeros_alumnos_seleccionados(self):
        """Devuelve la lista de números de alumno seleccionados actualmente en la tabla."""
        numeros = []
        for sel in self.tree.selection():
            vals = self.tree.item(sel)['values']
            if vals:
                numeros.append(vals[0])
        return numeros

    def editar_cliente(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona un cliente para editar")
            return
        numero_alumno = self.tree.item(selected[0])['values'][0]
        abrir_modal_editar_cliente(
            self.winfo_toplevel(),
            self.clientes_service,
            numero_alumno,
            on_success=self.controller.refrescar_vistas
        )

    def eliminar_cliente(self):
        try:
            selected = self.tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un cliente para eliminar")
                return

            vals = self.tree.item(selected[0])['values']
            numero_alumno = vals[0]
            nombre = vals[1]

            if messagebox.askyesno(
                "Confirmar",
                f"¿Eliminar al cliente '{nombre}'?\n\n"
                "ADVERTENCIA: Esto también eliminará permanentemente todo su historial de ventas y cursos."
            ):
                self.clientes_service.eliminar_cliente(numero_alumno)
                messagebox.showinfo("✅ Éxito", "Cliente y su historial eliminados correctamente.")
                self.controller.refrescar_vistas()
        except Exception as e:
            mostrar_error(e)

    def ver_cursos_cliente(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona un cliente de la tabla primero")
            return
        vals = self.tree.item(selected[0])['values']
        abrir_modal_historial_cursos(
            self.winfo_toplevel(),
            self.clientes_service,
            vals[0],
            vals[1]
        )

