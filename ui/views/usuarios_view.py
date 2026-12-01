"""
Vista (Pestaña) de Usuarios como un Frame independiente.
"""
from tkinter import ttk, messagebox

from ui.dialogs.usuario_modal import abrir_modal_usuario
from utils.error_handler import mostrar_error


class UsuariosView(ttk.Frame):
    def __init__(self, parent, main_window_controller, usuarios_service, auth_service):
        super().__init__(parent)
        self.controller = main_window_controller
        self.usuarios_service = usuarios_service
        self.auth = auth_service

        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        try:
            main_frame = ttk.Frame(self)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            action_frame = ttk.Frame(main_frame)
            action_frame.pack(fill='x', pady=(0, 10))
            ttk.Button(action_frame, text="➕ Nuevo Usuario", command=self.nuevo_usuario).pack(side='left', padx=5)
            ttk.Button(action_frame, text="✏️ Editar Usuario", command=self.editar_usuario).pack(side='left', padx=5)
            ttk.Button(action_frame, text="🗑️ Eliminar Usuario", command=self.eliminar_usuario).pack(side='left', padx=5)

            columns = ('ID', 'Nombre', 'Email', 'Perfil', 'Fecha Registro')
            self.tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=18)

            col_widths = [50, 200, 280, 150, 180]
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

            usuarios = self.usuarios_service.obtener_usuarios()
            for usuario in usuarios:
                self.tree.insert('', 'end', values=(
                    usuario['id'],
                    usuario['nombre'],
                    usuario['email'],
                    usuario['perfil'],
                    usuario['fecha_registro']
                ))
        except Exception as e:
            mostrar_error(e)

    def nuevo_usuario(self):
        abrir_modal_usuario(
            self.winfo_toplevel(),
            self.usuarios_service,
            self.auth,
            on_success=self.controller.refrescar_vistas,
            usuario_id=None
        )

    def editar_usuario(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona un usuario")
            return
        usuario_id = self.tree.item(selected[0])['values'][0]
        abrir_modal_usuario(
            self.winfo_toplevel(),
            self.usuarios_service,
            self.auth,
            on_success=self.controller.refrescar_vistas,
            usuario_id=usuario_id
        )

    def eliminar_usuario(self):
        try:
            selected = self.tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un usuario")
                return

            vals = self.tree.item(selected[0])['values']
            usuario_id, nombre = vals[0], vals[1]

            if usuario_id == self.auth.get_current_user()['id']:
                messagebox.showwarning("Advertencia", "No puedes eliminar tu propio usuario")
                return

            if messagebox.askyesno("Confirmar", f"¿Eliminar al usuario '{nombre}'?"):
                self.usuarios_service.eliminar_usuario(usuario_id)
                messagebox.showinfo("✅ Éxito", "Usuario eliminado")
                self.controller.refrescar_vistas()
        except Exception as e:
            mostrar_error(e)

