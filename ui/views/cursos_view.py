"""
Vista (Pestaña) de Cursos como un Frame independiente.
"""
from tkinter import ttk, messagebox

from ui.dialogs.curso_modal import abrir_modal_curso
from utils.error_handler import mostrar_error


class CursosView(ttk.Frame):
    def __init__(self, parent, main_window_controller, cursos_service):
        super().__init__(parent)
        self.controller = main_window_controller
        self.cursos_service = cursos_service

        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        try:
            main_frame = ttk.Frame(self)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            action_frame = ttk.Frame(main_frame)
            action_frame.pack(fill='x', pady=(0, 10))
            ttk.Button(action_frame, text="➕ Nuevo Curso", command=self.nuevo_curso).pack(side='left', padx=5)
            ttk.Button(action_frame, text="✏️ Editar Curso", command=self.editar_curso).pack(side='left', padx=5)
            ttk.Button(action_frame, text="🗑️ Eliminar Curso", command=self.eliminar_curso).pack(side='left', padx=5)

            columns = (
                'ID', 'Nombre', 'Tipo',
                'C. Afiliado', 'C. Asociado', 'C. No Asociado', 'C. CCIE',
                'Duración', 'CONOCER'
            )
            self.tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=18)

            col_widths = [40, 250, 100, 90, 90, 100, 80, 100, 80]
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

            cursos = self.cursos_service.obtener_cursos()
            for curso in cursos:
                self.tree.insert('', 'end', values=(
                    curso['id'],
                    curso['nombre'],
                    curso['tipo'],
                    f"${curso['costo_afiliado']:.2f}" if curso['costo_afiliado'] is not None else '$0.00',
                    f"${curso['costo_asociado']:.2f}" if curso['costo_asociado'] is not None else '$0.00',
                    f"${curso['costo_no_asociado']:.2f}" if curso['costo_no_asociado'] is not None else '$0.00',
                    f"${curso['costo_ccie']:.2f}" if curso['costo_ccie'] is not None else '$0.00',
                    curso['duracion'],
                    '✅ Sí' if curso['certificacion_conocer'] else '❌ No'
                ))
        except Exception as e:
            mostrar_error(e)

    def nuevo_curso(self):
        abrir_modal_curso(
            self.winfo_toplevel(),
            self.cursos_service,
            on_success=self.refresh,
            curso_id=None
        )

    def editar_curso(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona un curso")
            return
        curso_id = self.tree.item(selected[0])['values'][0]
        abrir_modal_curso(
            self.winfo_toplevel(),
            self.cursos_service,
            on_success=self.refresh,
            curso_id=curso_id
        )

    def eliminar_curso(self):
        try:
            selected = self.tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un curso")
                return

            vals = self.tree.item(selected[0])['values']
            curso_id, nombre = vals[0], vals[1]

            if messagebox.askyesno("Confirmar", f"¿Eliminar el curso '{nombre}'?"):
                self.cursos_service.eliminar_curso(curso_id)
                messagebox.showinfo("✅ Éxito", "Curso eliminado")
                self.refresh()
        except Exception as e:
            mostrar_error(e)

