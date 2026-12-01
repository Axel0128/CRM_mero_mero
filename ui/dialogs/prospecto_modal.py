"""
Ventanas modales emergentes (Toplevels) relacionadas con Prospectos:
- Alta y edición de prospecto
- Actualización rápida de estado
- Seguimiento comercial y programación de próxima acción
- Panel interactivo 'Mis Seguimientos de Hoy'
- Lead Scoring
- Motivo de envío a Papelera
"""
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

from config import (
    COLORS,
    SECCIONES_AMPI,
    OPCIONES_EXPERIENCIA,
    TIPOS_PROSPECTO,
    ESTADOS_PROSPECTO,
    ACCIONES_SEGUIMIENTO,
    OPCIONES_SCORING,
)
from utils.helpers import calcular_edad_desde_fecha
from utils.error_handler import mostrar_error


def abrir_modal_prospecto(
    parent,
    prospectos_service,
    usuarios_service,
    auth_service,
    on_success=None,
    prospecto_id=None
):
    """Formulario modal para crear un nuevo prospecto (prospecto_id=None) o editar uno existente."""
    try:
        es_edicion = prospecto_id is not None
        prospecto = None
        if es_edicion:
            prospecto = prospectos_service.obtener_prospecto_por_id(prospecto_id)
            if not prospecto:
                messagebox.showerror("Error", "Prospecto no encontrado")
                return

        form = tk.Toplevel(parent)
        form.title(f"Editar Prospecto - {prospecto['nombre']}" if es_edicion else "Nuevo Prospecto")
        form.geometry("570x680" if es_edicion else "570x780")
        form.configure(bg=COLORS['background'])
        form.transient(parent)
        form.grab_set()
        form.focus_force()

        vendedores = usuarios_service.obtener_vendedores()
        regiones = list(SECCIONES_AMPI.keys())

        fields = [
            ('nombre', "Nombre:*"),
            ('apellido_paterno', "Apellido Paterno:*"),
            ('apellido_materno', "Apellido Materno:"),
            ('telefono', "Teléfono:"),
            ('correo', "Correo Electrónico:"),
            ('direccion', "Dirección:"),
            ('fecha_nacimiento', "Fecha Nacimiento:"),
            ('edad', "Edad:"),
            ('grado_estudios', "Experiencia:"),
            ('rfc', "RFC:"),
            ('tipo_prospecto', "Tipo de Prospecto:"),
            ('numero_seccion', "Región / Número de Sección:"),
            ('nombre_seccion', "Entidad / Sección:"),
            ('vendedor_id', "Vendedor Asignado:"),
            ('estado', "Estado:")
        ]

        entries = {}
        labels = {}

        dias_vals = [f"{d:02d}" for d in range(1, 32)]
        meses_vals = [f"{m:02d}" for m in range(1, 13)]
        anio_actual = datetime.now().year
        anios_vals = [str(a) for a in range(anio_actual, 1929, -1)]

        for i, (key, label_text) in enumerate(fields):
            lbl = tk.Label(form, text=label_text, font=('Segoe UI', 10), bg=COLORS['background'])
            lbl.grid(row=i, column=0, sticky='w', padx=15, pady=3)
            labels[key] = lbl

            if key == 'fecha_nacimiento':
                fecha_frame = tk.Frame(form, bg=COLORS['background'])
                fecha_frame.grid(row=i, column=1, sticky='w', padx=15, pady=3)

                combo_dia = ttk.Combobox(fecha_frame, values=dias_vals, state='readonly', width=5)
                combo_mes = ttk.Combobox(fecha_frame, values=meses_vals, state='readonly', width=5)
                combo_anio = ttk.Combobox(fecha_frame, values=anios_vals, state='readonly', width=7)

                f_nac = str(prospecto.get('fecha_nacimiento') or '') if es_edicion else ''
                if f_nac and '/' in f_nac:
                    try:
                        d, m, a = f_nac.split('/')
                        combo_dia.set(d)
                        combo_mes.set(m)
                        combo_anio.set(a)
                    except Exception:
                        combo_dia.set('Día')
                        combo_mes.set('Mes')
                        combo_anio.set('Año')
                else:
                    combo_dia.set('Día')
                    combo_mes.set('Mes')
                    combo_anio.set('Año')

                combo_dia.pack(side='left', padx=(0, 4))
                combo_mes.pack(side='left', padx=(0, 4))
                combo_anio.pack(side='left')
                widget = fecha_frame

            elif key == 'edad':
                widget = ttk.Entry(form, width=40, font=('Segoe UI', 10))
                if es_edicion and prospecto.get('edad') is not None:
                    widget.insert(0, str(prospecto.get('edad')))
                widget.config(state='readonly')
                widget.grid(row=i, column=1, padx=15, pady=3)

            elif key == 'grado_estudios':
                widget = ttk.Combobox(form, values=OPCIONES_EXPERIENCIA, state='readonly', width=38)
                widget.set((prospecto.get('grado_estudios') if es_edicion else None) or 'Sin experiencia')
                widget.grid(row=i, column=1, padx=15, pady=3)

            elif key == 'tipo_prospecto':
                widget = ttk.Combobox(form, values=TIPOS_PROSPECTO, state='readonly', width=38)
                widget.set((prospecto.get('tipo_prospecto') if es_edicion else None) or 'No Asociado')
                widget.grid(row=i, column=1, padx=15, pady=3)

            elif key == 'numero_seccion':
                widget = ttk.Combobox(form, values=regiones, state='readonly', width=38)
                if es_edicion and prospecto.get('numero_seccion'):
                    widget.set(prospecto['numero_seccion'])
                widget.grid(row=i, column=1, padx=15, pady=3)

            elif key == 'nombre_seccion':
                widget = ttk.Combobox(form, state='readonly', width=38)
                if es_edicion and prospecto.get('numero_seccion') in SECCIONES_AMPI:
                    widget['values'] = SECCIONES_AMPI[prospecto['numero_seccion']]
                if es_edicion and prospecto.get('nombre_seccion'):
                    widget.set(prospecto['nombre_seccion'])
                widget.grid(row=i, column=1, padx=15, pady=3)

            elif key == 'vendedor_id':
                widget = ttk.Combobox(form, values=[f"{u['id']} - {u['nombre']}" for u in vendedores], width=38)
                widget.grid(row=i, column=1, padx=15, pady=3)

                if es_edicion and prospecto.get('vendedor_id'):
                    for v in vendedores:
                        if v['id'] == prospecto['vendedor_id']:
                            widget.set(f"{v['id']} - {v['nombre']}")
                            break
                elif auth_service.is_advisor():
                    usuario_actual = auth_service.get_current_user()
                    widget.set(f"{usuario_actual['id']} - {usuario_actual['nombre']}")

                if auth_service.is_advisor():
                    widget.config(state='disabled')
                else:
                    widget.config(state='readonly')

            elif key == 'estado':
                widget = ttk.Combobox(form, values=ESTADOS_PROSPECTO, state='readonly', width=38)
                widget.set((prospecto.get('estado') if es_edicion else None) or 'Nuevo')
                widget.grid(row=i, column=1, padx=15, pady=3)

            else:
                widget = ttk.Entry(form, width=40, font=('Segoe UI', 10))
                if es_edicion:
                    widget.insert(0, str(prospecto.get(key) or ''))
                widget.grid(row=i, column=1, padx=15, pady=3)

            entries[key] = widget

            tipo_inicial = (prospecto.get('tipo_prospecto') if es_edicion else 'No Asociado') or 'No Asociado'
            if key in ('numero_seccion', 'nombre_seccion') and tipo_inicial not in ('Afiliado', 'Asociado'):
                lbl.grid_remove()
                widget.grid_remove()

        def actualizar_edad(event=None):
            edad = calcular_edad_desde_fecha(combo_dia.get(), combo_mes.get(), combo_anio.get())
            if edad is not None:
                entries['edad'].config(state='normal')
                entries['edad'].delete(0, tk.END)
                entries['edad'].insert(0, str(edad))
                entries['edad'].config(state='readonly')

        combo_dia.bind('<<ComboboxSelected>>', actualizar_edad)
        combo_mes.bind('<<ComboboxSelected>>', actualizar_edad)
        combo_anio.bind('<<ComboboxSelected>>', actualizar_edad)

        def on_tipo_change(event=None):
            if entries['tipo_prospecto'].get() in ('Afiliado', 'Asociado'):
                labels['numero_seccion'].grid()
                entries['numero_seccion'].grid()
                labels['nombre_seccion'].grid()
                entries['nombre_seccion'].grid()
            else:
                labels['numero_seccion'].grid_remove()
                entries['numero_seccion'].grid_remove()
                labels['nombre_seccion'].grid_remove()
                entries['nombre_seccion'].grid_remove()
                entries['numero_seccion'].set('')
                entries['nombre_seccion'].set('')
                entries['nombre_seccion']['values'] = []

        def on_region_change(event=None):
            reg = entries['numero_seccion'].get()
            if reg in SECCIONES_AMPI:
                entidades = SECCIONES_AMPI[reg]
                entries['nombre_seccion']['values'] = entidades
                entries['nombre_seccion'].set(entidades[0])

        entries['tipo_prospecto'].bind('<<ComboboxSelected>>', on_tipo_change)
        entries['numero_seccion'].bind('<<ComboboxSelected>>', on_region_change)

        def guardar():
            try:
                data = {}
                for key, widget in entries.items():
                    if key == 'fecha_nacimiento':
                        dia, mes, anio = combo_dia.get(), combo_mes.get(), combo_anio.get()
                        if dia != 'Día' and mes != 'Mes' and anio != 'Año':
                            data[key] = f"{dia}/{mes}/{anio}"
                        else:
                            data[key] = None
                    else:
                        data[key] = widget.get().strip()

                vendedor_id = None
                if data.get('vendedor_id'):
                    try:
                        vendedor_id = int(data['vendedor_id'].split(' - ')[0])
                    except ValueError:
                        vendedor_id = None
                data['vendedor_id'] = vendedor_id

                if es_edicion:
                    prospectos_service.actualizar_prospecto(prospecto_id, data)
                    messagebox.showinfo("✅ Éxito", "Prospecto actualizado correctamente")
                else:
                    prospectos_service.crear_prospecto(data)
                    messagebox.showinfo("✅ Éxito", "Prospecto registrado correctamente")

                form.destroy()
                if on_success:
                    on_success()
            except ValueError as ve:
                messagebox.showerror("Error", str(ve))
            except Exception as e:
                mostrar_error(e)

        form.bind('<Return>', lambda event: guardar())

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        texto_btn = "💾 Actualizar" if es_edicion else "💾 Guardar Prospecto"
        ttk.Button(btn_frame, text=texto_btn, command=guardar, width=20).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)

    except Exception as e:
        mostrar_error(e)


def abrir_modal_estado_prospecto(parent, prospectos_service, prospecto_id, on_success=None):
    """Modal rápido para cambiar el estado de un prospecto."""
    try:
        prospecto = prospectos_service.obtener_prospecto_por_id(prospecto_id)
        if not prospecto:
            return

        form = tk.Toplevel(parent)
        form.title("Actualizar Prospecto")
        form.geometry("400x200")
        form.configure(bg=COLORS['background'])
        form.transient(parent)
        form.grab_set()
        form.focus_force()

        tk.Label(form, text="Estado actual:", font=('Segoe UI', 10), bg=COLORS['background']).grid(
            row=0, column=0, padx=15, pady=15, sticky='w'
        )
        tk.Label(
            form,
            text=prospecto['estado'],
            font=("Segoe UI", 12, "bold"),
            bg=COLORS['background'],
            fg=COLORS['primary']
        ).grid(row=0, column=1, padx=15, pady=15, sticky='w')

        tk.Label(form, text="Nuevo Estado:", font=('Segoe UI', 10), bg=COLORS['background']).grid(
            row=1, column=0, padx=15, pady=15, sticky='w'
        )
        estado_combo = ttk.Combobox(form, values=ESTADOS_PROSPECTO, state='readonly', width=25)
        estado_combo.set(prospecto['estado'])
        estado_combo.grid(row=1, column=1, padx=15, pady=15)

        def update():
            try:
                prospectos_service.actualizar_estado(prospecto_id, estado_combo.get())
                messagebox.showinfo("✅ Éxito", "Estado actualizado correctamente")
                form.destroy()
                if on_success:
                    on_success()
            except Exception as e:
                mostrar_error(e)

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=15)
        ttk.Button(btn_frame, text="💾 Actualizar", command=update, width=15).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
    except Exception as e:
        mostrar_error(e)


def abrir_modal_seguimiento(parent, prospectos_service, prospecto_id, on_success=None):
    """Modal para registrar seguimiento en bitácora y programar próxima acción."""
    try:
        prospecto = prospectos_service.obtener_prospecto_por_id(prospecto_id)
        if not prospecto:
            return

        nombre_completo = f"{prospecto['nombre']} {prospecto.get('apellido_paterno') or ''}".strip()
        bitacora_actual = prospecto.get('bitacora') or ""

        form = tk.Toplevel(parent)
        form.title(f"Seguimiento Comercial - {nombre_completo}")
        form.geometry("600x680")
        form.configure(bg=COLORS['background'])
        form.transient(parent)
        form.grab_set()
        form.focus_force()

        tk.Label(
            form,
            text=f"📋 Seguimiento de Prospecto:\n{nombre_completo}",
            font=('Segoe UI', 13, 'bold'),
            bg=COLORS['background'],
            fg=COLORS['primary']
        ).pack(pady=(12, 5))

        tk.Label(
            form, text="Historial de seguimientos:", font=('Segoe UI', 10, 'bold'), bg=COLORS['background']
        ).pack(anchor='w', padx=25)
        txt_historial = scrolledtext.ScrolledText(form, height=8, width=64, font=('Segoe UI', 10), bg='#E8F5E9')
        txt_historial.pack(padx=25, pady=5)
        txt_historial.insert("1.0", bitacora_actual if bitacora_actual else "No hay seguimientos previos registrados.")
        txt_historial.config(state='disabled')

        tk.Label(
            form,
            text="Comentarios / Qué se habló con el prospecto:*",
            font=('Segoe UI', 10, 'bold'),
            bg=COLORS['background']
        ).pack(anchor='w', padx=25, pady=(8, 0))
        txt_nueva_nota = scrolledtext.ScrolledText(form, height=4, width=64, font=('Segoe UI', 10))
        txt_nueva_nota.pack(padx=25, pady=5)
        txt_nueva_nota.focus()

        prox_frame = ttk.LabelFrame(form, text="📅 Programar Próximo Seguimiento")
        prox_frame.pack(fill='x', padx=25, pady=10)

        tk.Label(
            prox_frame, text="Próxima acción:*", font=('Segoe UI', 10, 'bold'), bg=COLORS['background']
        ).grid(row=0, column=0, sticky='w', padx=12, pady=8)

        combo_accion = ttk.Combobox(
            prox_frame, values=ACCIONES_SEGUIMIENTO, state='readonly', width=34, font=('Segoe UI', 10)
        )
        combo_accion.set(prospecto.get('proxima_accion') or 'Llamar')
        combo_accion.grid(row=0, column=1, sticky='w', padx=10, pady=8)

        tk.Label(
            prox_frame, text="Fecha programada:*", font=('Segoe UI', 10, 'bold'), bg=COLORS['background']
        ).grid(row=1, column=0, sticky='w', padx=12, pady=8)

        fecha_box = tk.Frame(prox_frame, bg=COLORS['background'])
        fecha_box.grid(row=1, column=1, sticky='w', padx=10, pady=8)

        ahora = prospecto.get('fecha_proxima_accion') or datetime.now()
        if not isinstance(ahora, datetime):
            ahora = datetime.now()

        dias_vals = [f"{d:02d}" for d in range(1, 32)]
        meses_vals = [f"{m:02d}" for m in range(1, 13)]
        anios_vals = [str(a) for a in range(datetime.now().year, datetime.now().year + 3)]

        cb_dia = ttk.Combobox(fecha_box, values=dias_vals, state='readonly', width=4)
        cb_dia.set(f"{ahora.day:02d}")
        cb_dia.pack(side='left', padx=(0, 4))

        tk.Label(fecha_box, text="/", bg=COLORS['background'], font=('Segoe UI', 10, 'bold')).pack(side='left')
        cb_mes = ttk.Combobox(fecha_box, values=meses_vals, state='readonly', width=4)
        cb_mes.set(f"{ahora.month:02d}")
        cb_mes.pack(side='left', padx=4)

        tk.Label(fecha_box, text="/", bg=COLORS['background'], font=('Segoe UI', 10, 'bold')).pack(side='left')
        cb_anio = ttk.Combobox(fecha_box, values=anios_vals, state='readonly', width=6)
        cb_anio.set(str(ahora.year))
        cb_anio.pack(side='left', padx=(4, 0))

        tk.Label(
            prox_frame, text="Hora programada:*", font=('Segoe UI', 10, 'bold'), bg=COLORS['background']
        ).grid(row=2, column=0, sticky='w', padx=12, pady=8)

        hora_box = tk.Frame(prox_frame, bg=COLORS['background'])
        hora_box.grid(row=2, column=1, sticky='w', padx=10, pady=8)

        horas_vals = [f"{h:02d}" for h in range(7, 22)]
        mins_vals = ['00', '15', '30', '45']

        cb_hora = ttk.Combobox(hora_box, values=horas_vals, state='readonly', width=4)
        cb_hora.set(f"{ahora.hour:02d}" if 7 <= ahora.hour <= 21 else "11")
        cb_hora.pack(side='left', padx=(0, 4))

        tk.Label(hora_box, text=":", bg=COLORS['background'], font=('Segoe UI', 10, 'bold')).pack(side='left')
        cb_min = ttk.Combobox(hora_box, values=mins_vals, state='readonly', width=4)
        cb_min.set("00")
        cb_min.pack(side='left', padx=4)
        tk.Label(hora_box, text="hrs.", bg=COLORS['background'], font=('Segoe UI', 10)).pack(side='left', padx=4)

        def save_seguimiento():
            nueva_nota = txt_nueva_nota.get("1.0", tk.END).strip()
            accion_elegida = combo_accion.get()

            if not nueva_nota:
                messagebox.showwarning(
                    "Campo requerido",
                    "Escribe un breve comentario del seguimiento o acuerdo con el prospecto."
                )
                return

            fecha_dt = None
            if accion_elegida != 'Sin acción pendiente (Finalizado)':
                try:
                    fecha_dt = datetime.strptime(
                        f"{cb_dia.get()}/{cb_mes.get()}/{cb_anio.get()} {cb_hora.get()}:{cb_min.get()}",
                        "%d/%m/%Y %H:%M"
                    )
                except ValueError:
                    messagebox.showerror("Fecha inválida", "La fecha seleccionada no es válida.")
                    return

            try:
                prospectos_service.registrar_seguimiento(prospecto_id, nueva_nota, accion_elegida, fecha_dt)
                messagebox.showinfo(
                    "✅ Seguimiento Guardado",
                    "El seguimiento y la próxima acción han sido actualizados."
                )
                form.destroy()
                if on_success:
                    on_success()
            except Exception as e:
                mostrar_error(e)

        btn_frame = ttk.Frame(form)
        btn_frame.pack(pady=15)
        ttk.Button(btn_frame, text="💾 Guardar Seguimiento", command=save_seguimiento, width=22).pack(
            side='left', padx=10
        )
        ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
    except Exception as e:
        mostrar_error(e)


def abrir_modal_agenda_hoy(
    parent,
    prospectos_service,
    auth_service,
    on_ir_prospecto=None,
    on_refresh_all=None,
    silencioso=False
):
    """Ventana interactiva de 'Mis seguimientos de hoy' con salto directo al prospecto."""
    try:
        es_asesor = auth_service.is_advisor()
        vendedor_id = auth_service.get_current_user()['id'] if es_asesor else None

        agenda = prospectos_service.obtener_agenda_seguimientos(vendedor_id)
        if silencioso and not agenda['hay_urgentes']:
            return

        win = tk.Toplevel(parent)
        win.title("📅 Mis Seguimientos de Hoy")
        win.geometry("1020x580")
        win.configure(bg=COLORS['background'])
        win.transient(parent)
        win.focus_force()

        header_frame = ttk.LabelFrame(win, text="🔔 Panel de Control de Seguimientos Comerciales")
        header_frame.pack(fill='x', padx=15, pady=10)

        cards_container = tk.Frame(header_frame, bg=COLORS['background'])
        cards_container.pack(fill='x', padx=10, pady=5)

        filtro_var = tk.StringVar(value="HOY_Y_ATRASADOS")

        tree_frame = ttk.Frame(win)
        tree_frame.pack(fill='both', expand=True, padx=15, pady=5)

        cols = (
            'ID', 'Prioridad', 'Fecha y Hora', 'Acción a Realizar',
            'Prospecto', 'Teléfono', 'Estado', 'Vendedor', 'Última Nota'
        )
        v_scroll = ttk.Scrollbar(tree_frame, orient='vertical')
        v_scroll.pack(side='right', fill='y')
        h_scroll = ttk.Scrollbar(tree_frame, orient='horizontal')
        h_scroll.pack(side='bottom', fill='x')

        seg_tree = ttk.Treeview(
            tree_frame,
            columns=cols,
            displaycolumns=cols[1:],
            show='headings',
            height=13,
            yscrollcommand=v_scroll.set,
            xscrollcommand=h_scroll.set
        )
        v_scroll.config(command=seg_tree.yview)
        h_scroll.config(command=seg_tree.xview)

        widths = [40, 120, 150, 150, 200, 110, 120, 140, 350]
        for c, w in zip(cols, widths):
            seg_tree.heading(c, text=c)
            seg_tree.column(c, width=w, minwidth=70, stretch=False)

        seg_tree.tag_configure('HOY', background='#FFF9C4')
        seg_tree.tag_configure('ATRASADO', background='#FFCDD2')
        seg_tree.tag_configure('PRÓXIMO', background='#E8F5E9')
        seg_tree.pack(side='left', fill='both', expand=True)

        def recargar_agenda():
            for w in cards_container.winfo_children():
                w.destroy()
            for item in seg_tree.get_children():
                seg_tree.delete(item)

            datos_agenda = prospectos_service.obtener_agenda_seguimientos(vendedor_id)
            resumen = datos_agenda['resumen']
            datos = datos_agenda['registros']

            tarjetas = [
                ("📌 Para Hoy", resumen['hoy'], COLORS['warning']),
                ("⚠️ Atrasados", resumen['atrasados'], COLORS['danger']),
                ("🗓️ Próximos Días", resumen['proximos'], COLORS['primary'])
            ]
            for idx, (tit, cant, col) in enumerate(tarjetas):
                card = tk.Frame(cards_container, bg=COLORS['white'], relief='solid', bd=1)
                card.grid(row=0, column=idx, padx=12, pady=5, sticky='nsew')
                tk.Label(card, text=tit, font=("Segoe UI", 10), bg=COLORS['white']).pack(padx=20, pady=(5, 0))
                tk.Label(card, text=str(cant), font=("Segoe UI", 16, "bold"), bg=COLORS['white'], fg=col).pack(
                    padx=20, pady=(0, 5)
                )

            modo = filtro_var.get()
            for r in datos:
                if modo == "SOLO_HOY" and r['urgencia'] != 'HOY':
                    continue
                if modo == "HOY_Y_ATRASADOS" and r['urgencia'] not in ('HOY', 'ATRASADO'):
                    continue

                icono = (
                    "📌 HOY" if r['urgencia'] == 'HOY'
                    else ("⚠️ ATRASADO" if r['urgencia'] == 'ATRASADO' else "🗓️ PRÓXIMO")
                )

                seg_tree.insert('', 'end', values=(
                    r['id'],
                    icono,
                    r['fecha_fmt'],
                    f"👉 {r['proxima_accion']}",
                    r['nombre_completo'],
                    r.get('telefono') or '',
                    r.get('estado') or 'En seguimiento',
                    r.get('vendedor') or 'Sin asignar',
                    r['ultima_nota']
                ), tags=(r['urgencia'],))

        filter_bar = tk.Frame(header_frame, bg=COLORS['background'])
        filter_bar.pack(fill='x', padx=12, pady=(2, 8))
        tk.Label(filter_bar, text="Mostrar:", font=('Segoe UI', 10, 'bold'), bg=COLORS['background']).pack(
            side='left', padx=(0, 10)
        )
        ttk.Radiobutton(
            filter_bar, text="📌 Hoy + ⚠️ Atrasados", variable=filtro_var, value="HOY_Y_ATRASADOS", command=recargar_agenda
        ).pack(side='left', padx=8)
        ttk.Radiobutton(
            filter_bar, text="Solo Hoy", variable=filtro_var, value="SOLO_HOY", command=recargar_agenda
        ).pack(side='left', padx=8)
        ttk.Radiobutton(
            filter_bar, text="Todos los programados", variable=filtro_var, value="TODOS", command=recargar_agenda
        ).pack(side='left', padx=8)

        def ir_al_prospecto(event=None):
            sel = seg_tree.selection()
            if not sel:
                messagebox.showwarning("Selección", "Selecciona un seguimiento de la lista.")
                return
            p_id = seg_tree.item(sel[0])['values'][0]
            if on_ir_prospecto and on_ir_prospecto(p_id):
                win.destroy()
            else:
                messagebox.showinfo("Info", "El prospecto no se encuentra en la vista activa.")

        def atender_seguimiento():
            sel = seg_tree.selection()
            if not sel:
                messagebox.showwarning("Selección", "Selecciona un prospecto para registrar su seguimiento.")
                return
            p_id = seg_tree.item(sel[0])['values'][0]

            def al_guardar():
                recargar_agenda()
                if on_refresh_all:
                    on_refresh_all()

            abrir_modal_seguimiento(parent, prospectos_service, p_id, on_success=al_guardar)

        def marcar_completado():
            sel = seg_tree.selection()
            if not sel:
                messagebox.showwarning("Selección", "Selecciona un seguimiento para marcarlo como completado.")
                return
            vals = seg_tree.item(sel[0])['values']
            p_id, accion_txt, nom_p = vals[0], vals[3], vals[4]

            if not messagebox.askyesno("Completar Acción", f"¿Marcar '{accion_txt}' con {nom_p} como realizada?"):
                return

            prospectos_service.completar_seguimiento(p_id, accion_txt)
            recargar_agenda()
            if on_refresh_all:
                on_refresh_all()

        seg_tree.bind("<Double-1>", ir_al_prospecto)

        btn_bar = ttk.Frame(win)
        btn_bar.pack(fill='x', padx=15, pady=10)
        ttk.Button(btn_bar, text="🎯 Ir al Prospecto (Doble Clic)", command=ir_al_prospecto).pack(side='left', padx=5)
        ttk.Button(btn_bar, text="📖 Registrar / Reprogramar Seguimiento", command=atender_seguimiento).pack(
            side='left', padx=5
        )
        ttk.Button(btn_bar, text="✅ Marcar como Realizado", command=marcar_completado).pack(side='left', padx=5)
        ttk.Button(btn_bar, text="Cerrar", command=win.destroy).pack(side='right', padx=5)

        recargar_agenda()
    except Exception as e:
        mostrar_error(e)


def abrir_modal_scoring(parent, prospectos_service, prospecto_id, nombre_prospecto, on_success=None):
    """Modal de Lead Scoring para calificar a un prospecto."""
    try:
        form = tk.Toplevel(parent)
        form.title(f"Lead Scoring - {nombre_prospecto}")
        form.geometry("380x420")
        form.configure(bg=COLORS['background'])
        form.transient(parent)
        form.grab_set()
        form.focus_force()

        tk.Label(
            form, text="Lead Scoring", font=('Segoe UI', 18, 'bold', 'underline'), bg=COLORS['background']
        ).pack(pady=(15, 5))
        tk.Label(
            form, text=f"Prospecto: {nombre_prospecto}", font=('Segoe UI', 10), bg=COLORS['background'], fg='gray'
        ).pack(pady=(0, 15))

        frame_checks = tk.Frame(form, bg='#E8F5E9', bd=2, relief='solid')
        frame_checks.pack(padx=30, pady=10, fill='x')

        variables = []
        for texto, valor in OPCIONES_SCORING:
            var = tk.IntVar(value=0)
            variables.append(var)
            cb = tk.Checkbutton(
                frame_checks,
                text=texto,
                variable=var,
                onvalue=valor,
                offvalue=0,
                font=('Segoe UI', 12),
                bg='#E8F5E9',
                activebackground='#C8E6C9',
                anchor='w'
            )
            cb.pack(fill='x', padx=10, pady=5)

        def save_score():
            try:
                total = sum(v.get() for v in variables)
                prospectos_service.guardar_scoring(prospecto_id, total)
                messagebox.showinfo("✅ Éxito", f"Puntuación guardada: {total} puntos.")
                form.destroy()
                if on_success:
                    on_success()
            except Exception as e:
                mostrar_error(e)

        ttk.Button(form, text="💾 Guardar Puntuación", command=save_score).pack(pady=20)
    except Exception as e:
        mostrar_error(e)


def abrir_modal_enviar_papelera(
    parent,
    prospectos_service,
    auth_service,
    prospecto_id,
    nombre_prospecto,
    on_success=None
):
    """Solicita confirmación y abre un modal para capturar el motivo obligatorio de envío a la papelera."""
    try:
        confirmacion = messagebox.askyesno(
            "⚠️ Enviar a Papelera",
            f"¿Estás seguro de enviar al prospecto '{nombre_prospecto}' a la papelera?\n\n"
            "🔒 IMPORTANTE: Una vez en la papelera, solo el Administrador tendrá acceso para restaurarlo o eliminarlo permanentemente."
        )
        if not confirmacion:
            return

        form = tk.Toplevel(parent)
        form.title("Motivo de envío a Papelera")
        form.geometry("460x300")
        form.configure(bg=COLORS['background'])
        form.transient(parent)
        form.grab_set()
        form.focus_force()

        tk.Label(
            form,
            text=f"Prospecto: {nombre_prospecto}",
            font=('Segoe UI', 12, 'bold'),
            bg=COLORS['background'],
            fg=COLORS['danger']
        ).pack(pady=(15, 5))

        tk.Label(
            form,
            text="Escribe el motivo por el cual se envía a la papelera:*",
            font=('Segoe UI', 10, 'bold'),
            bg=COLORS['background']
        ).pack(anchor='w', padx=25, pady=(5, 5))

        txt_motivo = scrolledtext.ScrolledText(form, height=5, width=48, font=('Segoe UI', 10))
        txt_motivo.pack(padx=25, pady=5)
        txt_motivo.focus()

        def confirmar_papelera():
            motivo = txt_motivo.get("1.0", tk.END).strip()
            if not motivo:
                messagebox.showerror(
                    "Campo obligatorio",
                    "Por favor explica el motivo por el cual envías este prospecto a la papelera."
                )
                return

            try:
                usuario_actual = auth_service.get_current_user()
                prospectos_service.enviar_a_papelera(prospecto_id, motivo, usuario_actual)
                messagebox.showinfo(
                    "🗑️ Enviado a Papelera",
                    f"El prospecto '{nombre_prospecto}' fue movido a la papelera del Administrador."
                )
                form.destroy()
                if on_success:
                    on_success()
            except Exception as e:
                mostrar_error(e)

        btn_frame = ttk.Frame(form)
        btn_frame.pack(pady=15)
        ttk.Button(btn_frame, text="🗑️ Confirmar envío", command=confirmar_papelera, width=20).pack(
            side='left', padx=10
        )
        ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
    except Exception as e:
        mostrar_error(e)

