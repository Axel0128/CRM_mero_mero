"""
Vista (Pestaña) de Prospectos como un Frame independiente.
Soporta tanto la vista general (Administrador / Directivo) como la vista de Asesor ('Mis Prospectos').
"""
from tkinter import ttk, messagebox

from ui.dialogs.prospecto_modal import (
    abrir_modal_prospecto,
    abrir_modal_estado_prospecto,
    abrir_modal_seguimiento,
    abrir_modal_scoring,
    abrir_modal_enviar_papelera,
)
from utils.error_handler import mostrar_error


class ProspectosView(ttk.Frame):
    def __init__(
        self,
        parent,
        main_window_controller,
        prospectos_service,
        usuarios_service,
        auth_service
    ):
        super().__init__(parent)
        self.controller = main_window_controller
        self.prospectos_service = prospectos_service
        self.usuarios_service = usuarios_service
        self.auth = auth_service
        self.es_asesor = self.auth.is_advisor()

        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        try:
            main_frame = ttk.Frame(self)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            action_frame = ttk.Frame(main_frame)
            action_frame.pack(fill='x', pady=(0, 10))

            ttk.Button(action_frame, text="➕ Nuevo Prospecto", command=self.nuevo_prospecto).pack(side='left', padx=5)
            ttk.Button(action_frame, text="✏️ Editar Prospecto", command=self.editar_prospecto).pack(side='left', padx=5)
            ttk.Button(action_frame, text="🗑️ Enviar a Papelera", command=self.enviar_a_papelera).pack(side='left', padx=5)
            ttk.Button(action_frame, text="📝 Actualizar Estado", command=self.actualizar_estado).pack(side='left', padx=5)
            ttk.Button(action_frame, text="🔄 Convertir a Cliente", command=self.convertir_a_cliente).pack(side='left', padx=5)
            ttk.Button(action_frame, text="📖 Añadir Seguimiento", command=self.anadir_seguimiento).pack(side='left', padx=5)
            ttk.Button(action_frame, text="⭐ Puntuar (Scoring)", command=self.puntuar_prospecto).pack(side='left', padx=5)
            ttk.Button(
                action_frame,
                text="📅 Mis Seguimientos de Hoy",
                command=lambda: self.controller.ver_seguimientos_hoy(silencioso=False)
            ).pack(side='left', padx=5)

            tree_frame = ttk.Frame(main_frame)
            tree_frame.pack(fill='both', expand=True)

            if self.es_asesor:
                columns = (
                    'ID', 'Nombre', 'Ap. Paterno', 'Ap. Materno', 'Edad', 'Teléfono', 'Correo',
                    'Tipo / Sección', 'Estado', 'Seguimiento'
                )
                col_widths = [40, 120, 120, 120, 50, 100, 150, 280, 260, 500]
            else:
                columns = (
                    'ID', 'Nombre', 'Ap. Paterno', 'Ap. Materno', 'Edad', 'Teléfono', 'Correo',
                    'Tipo / Sección', 'Estado', 'Vendedor', 'Seguimiento'
                )
                col_widths = [40, 120, 120, 120, 50, 100, 150, 280, 260, 120, 500]

            v_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical')
            v_scrollbar.pack(side='right', fill='y')
            h_scrollbar = ttk.Scrollbar(tree_frame, orient='horizontal')
            h_scrollbar.pack(side='bottom', fill='x')

            self.tree = ttk.Treeview(
                tree_frame,
                columns=columns,
                displaycolumns=columns[1:],
                show='headings',
                height=18,
                yscrollcommand=v_scrollbar.set,
                xscrollcommand=h_scrollbar.set
            )

            v_scrollbar.config(command=self.tree.yview)
            h_scrollbar.config(command=self.tree.xview)

            for col, width in zip(columns, col_widths):
                self.tree.heading(col, text=col)
                if col == 'Edad':
                    self.tree.column(col, width=width, minwidth=40, anchor='center', stretch=False)
                else:
                    self.tree.column(col, width=width, minwidth=100, stretch=False)

            self.tree.pack(side='left', fill='both', expand=True)
        except Exception as e:
            mostrar_error(e)

    def refresh(self):
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)

            vendedor_id = self.auth.get_current_user()['id'] if self.es_asesor else None
            prospectos = self.prospectos_service.obtener_prospectos_activos(vendedor_id)

            for p in prospectos:
                if self.es_asesor:
                    valores = (
                        p['id'],
                        p['nombre'],
                        p['apellido_paterno'],
                        p.get('apellido_materno') or '',
                        p['edad'] if p.get('edad') is not None else '',
                        p.get('telefono') or '',
                        p.get('correo') or '',
                        p['tipo_mostrar'],
                        p['estado_mostrar'],
                        p['seguimiento_mostrar']
                    )
                else:
                    valores = (
                        p['id'],
                        p['nombre'],
                        p['apellido_paterno'],
                        p.get('apellido_materno') or '',
                        p['edad'] if p.get('edad') is not None else '',
                        p.get('telefono') or '',
                        p.get('correo') or '',
                        p['tipo_mostrar'],
                        p['estado_mostrar'],
                        p.get('vendedor') or 'Sin asignar',
                        p['seguimiento_mostrar']
                    )
                self.tree.insert('', 'end', values=valores)
        except Exception as e:
            mostrar_error(e)

    def _obtener_seleccion(self, mensaje_advertencia="Selecciona un prospecto de la tabla primero"):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", mensaje_advertencia)
            return None
        return self.tree.item(selected[0])['values']

    def seleccionar_fila_por_id(self, prospecto_id):
        """Selecciona y enfoca en la tabla la fila correspondiente al ID de prospecto indicado."""
        for row_id in self.tree.get_children():
            if str(self.tree.item(row_id)['values'][0]) == str(prospecto_id):
                self.tree.selection_set(row_id)
                self.tree.focus(row_id)
                self.tree.see(row_id)
                return True
        return False

    def nuevo_prospecto(self):
        abrir_modal_prospecto(
            self.winfo_toplevel(),
            self.prospectos_service,
            self.usuarios_service,
            self.auth,
            on_success=self.controller.refrescar_vistas,
            prospecto_id=None
        )

    def editar_prospecto(self):
        vals = self._obtener_seleccion("Selecciona un prospecto de la tabla para editar")
        if not vals:
            return
        abrir_modal_prospecto(
            self.winfo_toplevel(),
            self.prospectos_service,
            self.usuarios_service,
            self.auth,
            on_success=self.controller.refrescar_vistas,
            prospecto_id=vals[0]
        )

    def actualizar_estado(self):
        vals = self._obtener_seleccion("Selecciona un prospecto")
        if not vals:
            return
        abrir_modal_estado_prospecto(
            self.winfo_toplevel(),
            self.prospectos_service,
            vals[0],
            on_success=self.controller.refrescar_vistas
        )

    def anadir_seguimiento(self):
        vals = self._obtener_seleccion("Selecciona un prospecto de la tabla primero")
        if not vals:
            return
        abrir_modal_seguimiento(
            self.winfo_toplevel(),
            self.prospectos_service,
            vals[0],
            on_success=self.controller.refrescar_vistas
        )

    def puntuar_prospecto(self):
        vals = self._obtener_seleccion("Selecciona un prospecto para puntuar")
        if not vals:
            return
        abrir_modal_scoring(
            self.winfo_toplevel(),
            self.prospectos_service,
            vals[0],
            vals[1],
            on_success=self.controller.refrescar_vistas
        )

    def enviar_a_papelera(self):
        vals = self._obtener_seleccion("Selecciona un prospecto de la tabla para enviar a la papelera")
        if not vals:
            return
        nombre_prospecto = f"{vals[1]} {vals[2]}".strip()
        abrir_modal_enviar_papelera(
            self.winfo_toplevel(),
            self.prospectos_service,
            self.auth,
            vals[0],
            nombre_prospecto,
            on_success=self.controller.refrescar_vistas
        )

    def convertir_a_cliente(self):
        try:
            vals = self._obtener_seleccion("Selecciona un prospecto para convertir")
            if not vals:
                return
            prospecto_id = vals[0]
            prospecto = self.prospectos_service.obtener_prospecto_por_id(prospecto_id)
            if not prospecto:
                return

            if prospecto.get('estado') == 'Cerrado':
                messagebox.showinfo("Info", "Este prospecto ya fue convertido a cliente anteriormente.")
                return

            confirm = messagebox.askyesno(
                "Confirmar",
                f"¿Estás seguro de convertir a {prospecto['nombre']} en Cliente?"
            )
            if not confirm:
                return

            resultado = self.prospectos_service.convertir_a_cliente(prospecto_id)
            if resultado.get('exito'):
                messagebox.showinfo(
                    "✅ Éxito",
                    f"Prospecto convertido a cliente exitosamente.\n"
                    f"N° de Alumno: {resultado['numero_alumno']}\n"
                    f"Tipo asignado: {resultado['tipo_cliente']}"
                )
                self.controller.refrescar_vistas()
            else:
                messagebox.showinfo("Info", resultado.get('mensaje', 'No se pudo convertir el prospecto.'))
        except Exception as e:
            mostrar_error(e)

