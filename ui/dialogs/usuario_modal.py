"""
Ventanas modales emergentes (Toplevels) relacionadas con Usuarios:
- Alta y edición de usuarios
- Definición de meta general de ventas para vendedores
"""
import tkinter as tk
from tkinter import ttk, messagebox

from config import COLORS, PERFILES_USUARIO
from utils.error_handler import mostrar_error


def abrir_modal_usuario(parent, usuarios_service, auth_service, on_success=None, usuario_id=None):
    """Formulario modal para crear un usuario (usuario_id=None) o editar uno existente."""
    try:
        es_edicion = usuario_id is not None
        usuario = None

        if es_edicion:
            usuario = usuarios_service.obtener_usuario_por_id(usuario_id)
            if not usuario:
                messagebox.showerror("Error", "Usuario no encontrado")
                return
            if usuario_id == auth_service.get_current_user()['id']:
                messagebox.showwarning("Advertencia", "No puedes editar tu propio usuario")
                return

        form = tk.Toplevel(parent)
        form.title(f"Editar Usuario - {usuario['nombre']}" if es_edicion else "Nuevo Usuario")
        form.geometry("500x400")
        form.configure(bg=COLORS['background'])
        form.transient(parent)
        form.grab_set()
        form.focus_force()

        fields = [
            ('nombre', "Nombre Completo:*"),
            ('email', "Correo Electrónico:*"),
            ('contrasena', "Contraseña (dejar vacío para no cambiar):" if es_edicion else "Contraseña:*"),
            ('perfil', "Perfil:")
        ]

        entries = {}

        for i, (key, label_text) in enumerate(fields):
            tk.Label(form, text=label_text, font=('Segoe UI', 10), bg=COLORS['background']).grid(
                row=i, column=0, sticky='w', padx=15, pady=5
            )

            if key == 'perfil':
                widget = ttk.Combobox(form, values=PERFILES_USUARIO, state='readonly', width=30)
                widget.set((usuario.get('perfil') if es_edicion else None) or 'asesor')
            elif key == 'contrasena':
                widget = ttk.Entry(form, show="*", width=35, font=('Segoe UI', 10))
            else:
                widget = ttk.Entry(form, width=35, font=('Segoe UI', 10))
                if es_edicion:
                    widget.insert(0, str(usuario.get(key) or ''))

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
                    usuarios_service.actualizar_usuario(usuario_id, data)
                    messagebox.showinfo("✅ Éxito", "Usuario actualizado correctamente")
                else:
                    usuarios_service.crear_usuario(data)
                    messagebox.showinfo("✅ Éxito", "Usuario registrado correctamente")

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


def abrir_modal_meta_general(parent, usuarios_service, on_success=None):
    """Modal para establecer la meta general de ventas para todos los vendedores."""
    try:
        form = tk.Toplevel(parent)
        form.title("Definir Meta General")
        form.geometry("400x250")
        form.configure(bg=COLORS['background'])
        form.transient(parent)
        form.grab_set()
        form.focus_force()

        tk.Label(
            form,
            text="Establecer meta general para:\nTodos los Vendedores",
            font=('Segoe UI', 12, 'bold'),
            bg=COLORS['background'],
            fg=COLORS['primary']
        ).pack(pady=15)

        tk.Label(
            form, text="Monto de la meta general ($):", font=('Segoe UI', 10), bg=COLORS['background']
        ).pack(anchor='w', padx=40)
        monto_entry = ttk.Entry(form, width=30, font=('Segoe UI', 12))
        monto_entry.pack(padx=40, pady=5)

        current_meta = usuarios_service.obtener_meta_general()
        if current_meta:
            monto_entry.insert(0, str(current_meta))

        def save_meta():
            try:
                nueva_meta = float(monto_entry.get().strip() or 0)
                usuarios_service.definir_meta_general(nueva_meta)
                messagebox.showinfo("✅ Éxito", "Meta general actualizada para todos los vendedores")
                form.destroy()
                if on_success:
                    on_success()
            except ValueError:
                messagebox.showerror("Error", "Ingresa un número válido")
            except Exception as e:
                mostrar_error(e)

        btn_frame = ttk.Frame(form)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="💾 Guardar Meta", command=save_meta).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy).pack(side='left', padx=10)
    except Exception as e:
        mostrar_error(e)

