"""
Ventana modal emergente (Toplevel) para alta y edición de Cursos.
"""
import tkinter as tk
from tkinter import ttk, messagebox

from config import COLORS, TIPOS_CURSO
from utils.error_handler import mostrar_error


def abrir_modal_curso(parent, cursos_service, on_success=None, curso_id=None):
    """Formulario modal para registrar un nuevo curso (curso_id=None) o editar uno existente."""
    try:
        es_edicion = curso_id is not None
        curso = None
        if es_edicion:
            curso = cursos_service.obtener_curso_por_id(curso_id)
            if not curso:
                messagebox.showerror("Error", "Curso no encontrado")
                return

        form = tk.Toplevel(parent)
        form.title(f"Editar Curso - {curso['nombre']}" if es_edicion else "Nuevo Curso")
        form.geometry("600x550")
        form.configure(bg=COLORS['background'])
        form.transient(parent)
        form.grab_set()
        form.focus_force()

        fields = [
            ('nombre', "Nombre del Curso:*"),
            ('descripcion', "Descripción:"),
            ('tipo', "Tipo:"),
            ('costo_afiliado', "Costo Afiliado ($):"),
            ('costo_asociado', "Costo Asociado ($):"),
            ('costo_no_asociado', "Costo No Asociado ($):"),
            ('costo_ccie', "Costo CCIE ($):"),
            ('duracion', "Duración:"),
            ('certificacion_conocer', "Certificación CONOCER:")
        ]

        entries = {}

        for i, (key, label_text) in enumerate(fields):
            tk.Label(form, text=label_text, font=('Segoe UI', 10), bg=COLORS['background']).grid(
                row=i, column=0, sticky='w', padx=15, pady=5
            )

            if key == 'tipo':
                widget = ttk.Combobox(form, values=TIPOS_CURSO, state='readonly', width=38)
                widget.set((curso.get('tipo') if es_edicion else None) or 'Curso')
            elif key == 'certificacion_conocer':
                widget = ttk.Combobox(form, values=['Sí', 'No'], state='readonly', width=38)
                if es_edicion:
                    widget.set('Sí' if curso.get('certificacion_conocer') else 'No')
                else:
                    widget.set('No')
            else:
                widget = ttk.Entry(form, width=40, font=('Segoe UI', 10))
                if es_edicion:
                    val = curso.get(key)
                    if val is not None:
                        widget.insert(0, str(val))

            widget.grid(row=i, column=1, padx=15, pady=5)
            entries[key] = widget

        def guardar():
            try:
                data = {}
                for key, widget in entries.items():
                    if isinstance(widget, ttk.Entry):
                        data[key] = widget.get().strip()
                    else:
                        data[key] = widget.get()

                if es_edicion:
                    cursos_service.actualizar_curso(curso_id, data)
                    messagebox.showinfo("✅ Éxito", "Curso actualizado correctamente")
                else:
                    cursos_service.crear_curso(data)
                    messagebox.showinfo("✅ Éxito", "Curso registrado correctamente")

                form.destroy()
                if on_success:
                    on_success()
            except ValueError as ve:
                messagebox.showerror("Error", str(ve))
            except Exception as e:
                mostrar_error(e)

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        texto_btn = "💾 Actualizar" if es_edicion else "💾 Guardar"
        ttk.Button(btn_frame, text=texto_btn, command=guardar, width=15).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
    except Exception as e:
        mostrar_error(e)

