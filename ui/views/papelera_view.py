"""
Vista (Pestaña) de Papelera y Auditoría (Exclusiva para Administrador).
"""
import tkinter as tk
from tkinter import ttk, messagebox

from config import COLORS
from utils.error_handler import mostrar_error


class PapeleraView(ttk.Frame):
    def __init__(self, parent, main_window_controller, prospectos_service):
        super().__init__(parent)
        self.controller = main_window_controller
        self.prospectos_service = prospectos_service

        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        try:
            main_frame = ttk.Frame(self)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            self.metrics_frame = ttk.LabelFrame(main_frame, text="🗑️ Control y Auditoría de Papelera")
            self.metrics_frame.pack(fill='x', pady=(0, 10))

            action_frame = ttk.Frame(main_frame)
            action_frame.pack(fill='x', pady=(0, 10))

            ttk.Button(
                action_frame, text="♻️ Restaurar Prospecto", command=self.restaurar_prospecto
            ).pack(side='left', padx=5)
            ttk.Button(
                action_frame, text="🔍 Ver Motivo Completo", command=self.ver_motivo
            ).pack(side='left', padx=5)
            ttk.Button(
                action_frame, text="🔥 Eliminar Permanentemente", command=self.eliminar_definitivo
            ).pack(side='left', padx=5)
            ttk.Button(
                action_frame, text="🔄 Actualizar", command=self.refresh
            ).pack(side='right', padx=5)

            tree_frame = ttk.Frame(main_frame)
            tree_frame.pack(fill='both', expand=True)

            columns = (
                'ID', 'Prospecto', 'Teléfono', 'Tipo / Sección',
                'Vendedor Asignado', 'Enviado por', 'Fecha y Hora', 'Motivo'
            )

            v_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical')
            v_scrollbar.pack(side='right', fill='y')
            h_scrollbar = ttk.Scrollbar(tree_frame, orient='horizontal')
            h_scrollbar.pack(side='bottom', fill='x')

            self.tree = ttk.Treeview(
                tree_frame,
                columns=columns,
                displaycolumns=columns[1:],
                show='headings',
                height=16,
                yscrollcommand=v_scrollbar.set,
                xscrollcommand=h_scrollbar.set
            )
            v_scrollbar.config(command=self.tree.yview)
            h_scrollbar.config(command=self.tree.xview)

            col_widths = [40, 200, 110, 220, 150, 180, 140, 450]
            for col, width in zip(columns, col_widths):
                self.tree.heading(col, text=col)
                self.tree.column(col, width=width, minwidth=80, stretch=False)

            self.tree.pack(side='left', fill='both', expand=True)
        except Exception as e:
            mostrar_error(e)

    def refresh(self):
        try:
            if not hasattr(self, 'tree') or not self.tree.winfo_exists():
                return

            for widget in self.metrics_frame.winfo_children():
                widget.destroy()

            datos = self.prospectos_service.obtener_datos_papelera()

            cards = [
                ("🗑️ Total en Papelera", datos['total_papelera'], COLORS['danger']),
                ("🕒 Último enviado", datos['fecha_ultimo'], COLORS['warning'])
            ]
            for i, (titulo, valor, color) in enumerate(cards):
                card = tk.Frame(self.metrics_frame, bg=COLORS['white'], relief='solid', bd=1)
                card.grid(row=0, column=i, padx=15, pady=10, sticky='nsew')
                tk.Label(card, text=titulo, font=("Segoe UI", 11), bg=COLORS['white']).pack(padx=20, pady=(8, 2))
                tk.Label(
                    card, text=str(valor), font=("Segoe UI", 16, "bold"), bg=COLORS['white'], fg=color
                ).pack(padx=20, pady=(2, 8))

            for item in self.tree.get_children():
                self.tree.delete(item)

            for p in datos['eliminados']:
                self.tree.insert('', 'end', values=(
                    p['id'],
                    p['nombre_completo'],
                    p.get('telefono') or '',
                    p['tipo_mostrar'],
                    p.get('vendedor') or 'Sin asignar',
                    p.get('eliminado_por') or 'Desconocido',
                    p.get('fecha_fmt') or '',
                    p.get('motivo_papelera') or 'Sin motivo especificado'
                ))
        except Exception as e:
            mostrar_error(e)

    def restaurar_prospecto(self):
        try:
            selected = self.tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un prospecto de la papelera para restaurarlo")
                return

            vals = self.tree.item(selected[0])['values']
            prospecto_id, nombre = vals[0], vals[1]

            if not messagebox.askyesno(
                "Restaurar Prospecto",
                f"¿Deseas restaurar a '{nombre}' para que vuelva a estar activo en el CRM?"
            ):
                return

            estado_restaurar = self.prospectos_service.restaurar_de_papelera(prospecto_id)
            messagebox.showinfo(
                "♻️ Restaurado",
                f"El prospecto '{nombre}' ha sido restaurado con estado '{estado_restaurar}'."
            )
            self.controller.refrescar_vistas()
        except Exception as e:
            mostrar_error(e)

    def ver_motivo(self):
        try:
            selected = self.tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un prospecto para ver el detalle")
                return

            vals = self.tree.item(selected[0])['values']
            messagebox.showinfo(
                f"Detalle de Papelera - {vals[1]}",
                f"👤 Prospecto: {vals[1]}\n"
                f"💼 Vendedor asignado: {vals[4]}\n"
                f"🗑️ Enviado a papelera por: {vals[5]}\n"
                f"📅 Fecha y Hora: {vals[6]}\n\n"
                f"📝 Motivo:\n{vals[7]}"
            )
        except Exception as e:
            mostrar_error(e)

    def eliminar_definitivo(self):
        try:
            selected = self.tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un prospecto para eliminarlo permanentemente")
                return

            vals = self.tree.item(selected[0])['values']
            prospecto_id, nombre = vals[0], vals[1]

            if messagebox.askyesno(
                "🔥 Eliminar Permanentemente",
                f"¿Estás SEGURO de eliminar definitivamente a '{nombre}' de la base de datos?\n\n"
                "⚠️ Esta acción NO se puede deshacer."
            ):
                self.prospectos_service.eliminar_definitivamente(prospecto_id)
                messagebox.showinfo("✅ Eliminado", f"El prospecto '{nombre}' fue eliminado permanentemente.")
                self.controller.refrescar_vistas()
        except Exception as e:
            mostrar_error(e)

