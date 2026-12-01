"""
Ventana de inicio de sesión (Login).
"""
import tkinter as tk
from tkinter import messagebox

from config import COLORS
from utils.error_handler import mostrar_error


class LoginWindow:
    def __init__(self, root, auth_service, app):
        self.root = root
        self.auth = auth_service
        self.app = app
        self.root.title("CCIE - CRM Inmobiliario AMPI")

        self.root.state('zoomed')
        self.root.configure(bg=COLORS['background'])
        self.root.focus_force()

        self.create_widgets()

    def create_widgets(self):
        main_frame = tk.Frame(self.root, bg=COLORS['background'])
        main_frame.place(relx=0.5, rely=0.5, anchor='center')

        title_label = tk.Label(
            main_frame,
            text="Centro de Estudios Inmobiliarios CCIE",
            font=("Segoe UI", 28, "bold"),
            bg=COLORS['background'],
            fg=COLORS['primary']
        )
        title_label.pack(pady=(0, 5))

        subtitle_label = tk.Label(
            main_frame,
            text="Sistema CRM - CCIE",
            font=("Segoe UI", 16),
            bg=COLORS['background'],
            fg=COLORS['gold']
        )
        subtitle_label.pack(pady=(0, 40))

        form_frame = tk.Frame(main_frame, bg=COLORS['white'], relief='solid', bd=2, width=520, height=420)
        form_frame.pack(padx=40, pady=20)
        form_frame.pack_propagate(False)

        tk.Label(
            form_frame,
            text="Iniciar Sesión",
            font=("Segoe UI", 20, "bold"),
            bg=COLORS['white'],
            fg=COLORS['primary']
        ).pack(pady=(30, 20))

        tk.Label(
            form_frame, text="Correo Electrónico:", bg=COLORS['white'], font=("Segoe UI", 12)
        ).pack(anchor='w', padx=40, pady=(10, 5))
        self.email_entry = tk.Entry(form_frame, font=("Segoe UI", 13), width=35, relief='solid', bd=1)
        self.email_entry.pack(pady=(0, 15), padx=40)

        tk.Label(
            form_frame, text="Contraseña:", bg=COLORS['white'], font=("Segoe UI", 12)
        ).pack(anchor='w', padx=40, pady=(5, 5))
        self.password_entry = tk.Entry(form_frame, font=("Segoe UI", 13), width=35, show="*", relief='solid', bd=1)
        self.password_entry.pack(pady=(0, 25), padx=40)

        login_btn = tk.Button(
            form_frame,
            text="Ingresar",
            command=self.login,
            bg=COLORS['primary'],
            fg=COLORS['white'],
            font=("Segoe UI", 14, "bold"),
            relief='flat',
            padx=50,
            pady=12,
            cursor='hand2',
            activebackground=COLORS['secondary'],
            activeforeground=COLORS['white']
        )
        login_btn.pack(pady=(10, 20))

        self.root.bind('<Return>', lambda event: self.login())

    def login(self):
        try:
            email = self.email_entry.get().strip()
            password = self.password_entry.get().strip()

            if not email or not password:
                messagebox.showerror("Error", "Por favor ingresa correo y contraseña")
                return

            if self.auth.login(email, password):
                self.root.withdraw()
                self.app.create_main_window()
            else:
                messagebox.showerror("Error", "Credenciales incorrectas")
        except Exception as e:
            mostrar_error(e)

