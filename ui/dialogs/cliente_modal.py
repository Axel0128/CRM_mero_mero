"""
Ventanas modales emergentes (Toplevels) relacionadas con Clientes:
- Edición de datos de cliente
- Historial de cursos adquiridos por cliente
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

from config import COLORS, GRADOS_ESTUDIOS_CLIENTE
from utils.error_handler import mostrar_error


def abrir_modal_editar_cliente(parent, clientes_service, numero_alumno, on_success=None):
    """Modal para editar los datos de un cliente existente."""
    try:
        cliente = clientes_service.obtener_cliente_por_numero(numero_alumno)
        if not cliente:
            messagebox.showerror("Error", "Cliente no encontrado")
            return

        form = tk.Toplevel(parent)
        form.title(f"Editar Cliente - {cliente['nombre']}")
        form.geometry("550x600")
        form.configure(bg=COLORS['background'])
        form.transient(parent)
        form.grab_set()
        form.focus_force()

        fields = [
            ('nombre', "Nombre Completo:*"),
            ('telefono', "Teléfono:"),
            ('correo', "Correo Electrónico:"),
            ('direccion', "Dirección:"),
            ('fecha_nacimiento', "Fecha Nacimiento:"),
            ('edad', "Edad:"),
            ('grado_estudios', "Grado de Estudios:"),
            ('rfc', "RFC:")
        ]

        entries = {}

        for i, (key, label_text) in enumerate(fields):
            tk.Label(form, text=label_text, font=('Segoe UI', 10), bg=COLORS['background']).grid(
                row=i, column=0, sticky='w', padx=15, pady=5
            )

            if key == 'grado_estudios':
                widget = ttk.Combobox(
                    form, values=GRADOS_ESTUDIOS_CLIENTE, state='readonly', width=38
                )
                widget.set(cliente[key] or 'Selecciona')
            else:
                widget = ttk.Entry(form, width=40, font=('Segoe UI', 10))
                widget.insert(0, str(cliente[key] or ''))

            widget.grid(row=i, column=1, padx=15, pady=5)
            entries[key] = widget

        tk.Label(form, text="N° Alumno:", font=('Segoe UI', 10), bg=COLORS['background']).grid(
            row=len(fields), column=0, sticky='w', padx=15, pady=5
        )
        tk.Label(
            form,
            text=cliente['numero_alumno'],
            font=('Segoe UI', 10, 'bold'),
            bg=COLORS['background'],
            fg=COLORS['primary']
        ).grid(row=len(fields), column=1, sticky='w', padx=15, pady=5)

        def update_cliente():
            try:
                data = {}
                for key, widget in entries.items():
                    if isinstance(widget, ttk.Entry):
                        data[key] = widget.get().strip()
                    else:
                        data[key] = widget.get()

                clientes_service.actualizar_cliente(numero_alumno, data)
                messagebox.showinfo("✅ Éxito", "Cliente actualizado correctamente")
                form.destroy()
                if on_success:
                    on_success()
            except ValueError as ve:
                messagebox.showerror("Error", str(ve))
            except Exception as e:
                mostrar_error(e)

        form.bind('<Return>', lambda event: update_cliente())

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=len(fields) + 1, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="💾 Actualizar", command=update_cliente, width=15).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
    except Exception as e:
        mostrar_error(e)


def abrir_modal_historial_cursos(parent, clientes_service, numero_alumno, nombre_cliente):
    """Modal para visualizar el historial de cursos adquiridos por un cliente."""
    try:
        resultado = clientes_service.obtener_historial_cursos(numero_alumno)
        if not resultado:
            return

        cursos = resultado['cursos']

        form = tk.Toplevel(parent)
        form.title(f"Cursos - {nombre_cliente}")
        form.geometry("550x400")
        form.configure(bg=COLORS['background'])
        form.transient(parent)
        form.grab_set()
        form.focus_force()

        tk.Label(
            form,
            text=f"Historial de Cursos:\n{nombre_cliente}",
            font=('Segoe UI', 12, 'bold'),
            bg=COLORS['background'],
            fg=COLORS['primary']
        ).pack(pady=15)

        txt_cursos = scrolledtext.ScrolledText(form, height=12, width=60, font=('Segoe UI', 10), bg='#F0F8FF')
        txt_cursos.pack(padx=25, pady=5)

        if cursos:
            for idx, c in enumerate(cursos, 1):
                monto_str = f"${c['monto']:,.2f}" if c['monto'] else "N/A"
                txt_cursos.insert(
                    tk.END,
                    f"{idx}. {c['nombre']}\n    📅 Adquirido: {c['fecha']}  |  💰 Monto: {monto_str}\n\n"
                )
        else:
            txt_cursos.insert(tk.END, "Este cliente aún no tiene cursos registrados.")

        txt_cursos.config(state='disabled')
        ttk.Button(form, text="Cerrar", command=form.destroy, width=15).pack(pady=15)
    except Exception as e:
        mostrar_error(e)

