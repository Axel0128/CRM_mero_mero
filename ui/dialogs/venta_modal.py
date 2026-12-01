"""
Ventana modal emergente (Toplevel) para el registro de Ventas:
Soporta selección individual o múltiple de clientes, cálculo de precios diferenciados en vivo y descuentos.
"""
import tkinter as tk
from tkinter import ttk, messagebox

from config import COLORS, DESCUENTOS_DISPONIBLES
from utils.error_handler import mostrar_error


def abrir_modal_nueva_venta(
    parent,
    ventas_service,
    clientes_service,
    cursos_service,
    usuarios_service,
    auth_service,
    numeros_alumnos_preseleccionados=None,
    on_success=None
):
    """Abre el formulario modal para registrar una o múltiples ventas de cursos."""
    try:
        form = tk.Toplevel(parent)
        form.title("Nueva Venta")
        form.geometry("520x450")
        form.configure(bg=COLORS['background'])
        form.transient(parent)
        form.grab_set()
        form.focus_force()

        usuario_actual = auth_service.get_current_user()

        clientes = clientes_service.obtener_todos_clientes_basico()
        cursos = cursos_service.obtener_cursos()
        vendedores = usuarios_service.obtener_vendedores()

        sep = " - "
        lista_cursos = [f"{c['id']}{sep}{c['nombre']}" for c in cursos]
        lista_clientes = [f"{c['id']}{sep}{c['numero_alumno']}{sep}{c['nombre']}" for c in clientes]
        lista_vendedores = [f"{u['id']}{sep}{u['nombre']}" for u in vendedores]

        clientes_preseleccionados = []
        nums_set = set(numeros_alumnos_preseleccionados or [])
        for num_alumno in nums_set:
            for c in clientes:
                if c['numero_alumno'] == num_alumno:
                    clientes_preseleccionados.append(c)
                    break

        tk.Label(form, text="Cliente(s):", font=('Segoe UI', 10), bg=COLORS['background']).grid(
            row=0, column=0, padx=15, pady=8, sticky='w'
        )

        es_multiple = False
        if len(clientes_preseleccionados) > 1:
            cliente_input = ttk.Entry(form, width=47, font=('Segoe UI', 10, 'bold'))
            cliente_input.insert(0, f"👥 Múltiples seleccionados ({len(clientes_preseleccionados)} clientes)")
            cliente_input.config(state='readonly')
            cliente_input.grid(row=0, column=1, padx=15, pady=8, sticky='w')
            es_multiple = True
        else:
            cliente_input = ttk.Combobox(form, values=lista_clientes, width=45, state='readonly')
            if len(clientes_preseleccionados) == 1:
                c = clientes_preseleccionados[0]
                cliente_input.set(f"{c['id']}{sep}{c['numero_alumno']}{sep}{c['nombre']}")
            cliente_input.grid(row=0, column=1, padx=15, pady=8)

        tk.Label(form, text="Tipo de cliente:", font=('Segoe UI', 10), bg=COLORS['background']).grid(
            row=1, column=0, padx=15, pady=4, sticky='w'
        )
        lbl_tipo_cliente = tk.Label(
            form, text="---", font=('Segoe UI', 10, 'bold'), bg=COLORS['background'], fg=COLORS['primary']
        )
        lbl_tipo_cliente.grid(row=1, column=1, padx=15, pady=4, sticky='w')

        tk.Label(form, text="Curso:", font=('Segoe UI', 10), bg=COLORS['background']).grid(
            row=2, column=0, padx=15, pady=8, sticky='w'
        )
        curso_combo = ttk.Combobox(form, values=lista_cursos, width=45, state='readonly')
        curso_combo.grid(row=2, column=1, padx=15, pady=8)

        tk.Label(form, text="Vendedor:", font=('Segoe UI', 10), bg=COLORS['background']).grid(
            row=3, column=0, padx=15, pady=8, sticky='w'
        )
        vendedor_combo = ttk.Combobox(form, values=lista_vendedores, width=45, state='readonly')
        vendedor_combo.grid(row=3, column=1, padx=15, pady=8)

        if usuario_actual['perfil'] == 'asesor':
            vendedor_combo.set(f"{usuario_actual['id']}{sep}{usuario_actual['nombre']}")
            vendedor_combo.config(state='disabled')

        tk.Label(form, text="Descuento extra:", font=('Segoe UI', 10), bg=COLORS['background']).grid(
            row=4, column=0, padx=15, pady=8, sticky='w'
        )
        descuento_combo = ttk.Combobox(form, values=DESCUENTOS_DISPONIBLES, width=45)
        descuento_combo.set('Sin descuento')
        descuento_combo.grid(row=4, column=1, padx=15, pady=8)

        tk.Label(form, text="Monto Final:", font=('Segoe UI', 10, 'bold'), bg=COLORS['background']).grid(
            row=5, column=0, padx=15, pady=8, sticky='w'
        )
        monto_entry = ttk.Entry(form, width=25, font=('Segoe UI', 10, 'bold'))
        monto_entry.grid(row=5, column=1, padx=15, pady=8, sticky='w')
        monto_entry.insert(0, "0.00")
        monto_entry.config(state='readonly')

        def calcular_precio(event=None):
            curso_elegido = curso_combo.get()
            texto_desc = descuento_combo.get().strip()

            if es_multiple:
                tipos_lista = []
                suma_total = 0.0
                curso_id = int(curso_elegido.split(sep)[0]) if curso_elegido else None

                for c in clientes_preseleccionados:
                    t_base, _ = clientes_service.obtener_tipo_real_cliente(c['id'])
                    tipos_lista.append(t_base)
                    if curso_id:
                        p_base = cursos_service.obtener_precio_curso_en_vivo(curso_id, t_base)
                        p_fin = ventas_service.calcular_precio_final(p_base, texto_desc)
                        suma_total += p_fin

                lbl_tipo_cliente.config(text=" + ".join(tipos_lista))
                monto_entry.config(state='normal')
                monto_entry.delete(0, tk.END)
                if curso_id:
                    monto_entry.insert(0, f"{suma_total:.2f} (Total {len(clientes_preseleccionados)} clientes)")
                else:
                    monto_entry.insert(0, "0.00")
                monto_entry.config(state='readonly')
                return

            cliente_str = cliente_input.get()
            if not cliente_str:
                return
            c_id = int(cliente_str.split(sep)[0])

            tipo_del_cliente, texto_etiqueta = clientes_service.obtener_tipo_real_cliente(c_id)
            lbl_tipo_cliente.config(text=texto_etiqueta)

            if not curso_elegido:
                return
            curso_id = int(curso_elegido.split(sep)[0])

            precio_base = cursos_service.obtener_precio_curso_en_vivo(curso_id, tipo_del_cliente)
            precio_final = ventas_service.calcular_precio_final(precio_base, texto_desc)

            monto_entry.config(state='normal')
            monto_entry.delete(0, tk.END)
            monto_entry.insert(0, f"{precio_final:.2f}")
            monto_entry.config(state='readonly')

        curso_combo.bind('<<ComboboxSelected>>', calcular_precio)
        if not es_multiple:
            cliente_input.bind('<<ComboboxSelected>>', calcular_precio)
        descuento_combo.bind('<<ComboboxSelected>>', calcular_precio)
        descuento_combo.bind('<KeyRelease>', calcular_precio)

        if es_multiple or cliente_input.get():
            calcular_precio()

        def save_venta():
            try:
                if not curso_combo.get() or not vendedor_combo.get():
                    messagebox.showerror("Error", "Por favor selecciona cliente, curso y vendedor")
                    return

                if not es_multiple and not cliente_input.get():
                    messagebox.showerror("Error", "Por favor selecciona un cliente")
                    return

                curso_id = int(curso_combo.get().split(sep)[0])
                vendedor_id = int(vendedor_combo.get().split(sep)[0])
                descuento_aplicado = descuento_combo.get().strip() or "Sin descuento"

                ids_a_procesar = (
                    [c['id'] for c in clientes_preseleccionados]
                    if es_multiple
                    else [int(cliente_input.get().split(sep)[0])]
                )

                total_cobrado = ventas_service.registrar_ventas(
                    ids_a_procesar,
                    curso_id,
                    vendedor_id,
                    descuento_aplicado,
                    clientes_service,
                    cursos_service
                )

                messagebox.showinfo("Éxito", f"✅ Venta registrada.\nTotal facturado: ${total_cobrado:.2f}")
                form.destroy()
                if on_success:
                    on_success()
            except ValueError as ve:
                messagebox.showerror("Error", str(ve))
            except Exception as e:
                mostrar_error(e)

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="💾 Registrar Venta", command=save_venta, width=20).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
    except Exception as e:
        mostrar_error(e)

