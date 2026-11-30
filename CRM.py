"""
Sistema CRM para Centro de Estudios Inmobiliarios (CCIE-AMPI)
VERSIÓN CORREGIDA - Base de datos y ventanas
"""
import sys
import mysql.connector
from mysql.connector import Error
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime
import re
import traceback
import csv
from tkinter import filedialog
import os

# ==================== CONFIGURACIÓN DE COLORES ====================
COLORS = {
    'primary': '#1B5E20',
    'secondary': '#2E7D32',
    'accent': '#4CAF50',
    'light': '#E8F5E9',
    'background': '#F5F5F5',
    'white': '#FFFFFF',
    'text_dark': '#1A1A1A',
    'text_light': '#FFFFFF',
    'success': '#2E7D32',
    'danger': '#C62828',
    'warning': '#F57F17',
    'gold': '#C9A96E'
}


# ==================== MANEJO DE ERRORES ====================
def mostrar_error(e):
    error_msg = traceback.format_exc()
    messagebox.showerror("Error", f"{str(e)}\n\n{error_msg}")


def resource_path(relative_path):
    """Obtiene la ruta absoluta al recurso (icono), funciona en código y en el .exe"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# ==================== MÓDULO DE BASE DE DATOS ====================
class DatabaseManager:
    def __init__(self, db_name="crm_ccie"):
        # Credenciales
        self.host = 'localhost'
        self.user = 'root'
        self.password = ''
        self.database = db_name
        self.connection = None

        try:
            self.connect()
            self.create_tables()
        except Exception as e:
            print(f"Error inicial: {e}")
            sys.exit(1)

    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            print("Conexión exitosa a la base de datos MySQL/MariaDB")
        except Error as e:
            raise Exception(f"Error de conexión a la base de datos: {e}")

    def execute_query(self, query, params=None):
        query = query.replace('?', '%s')
        try:
            if not self.connection or not self.connection.is_connected():
                self.connect()
            cursor = self.connection.cursor(dictionary=True, buffered=True)
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            self.connection.commit()
            cursor.close()
        except Error as e:
            print(f"Error ejecutando query: {e}")
            raise e

    def fetch_all(self, query, params=None):
        query = query.replace('?', '%s')
        try:
            if not self.connection or not self.connection.is_connected():
                self.connect()
            # Sin dictionary=True porque fetch_all devuelve tuplas normales
            cursor = self.connection.cursor(buffered=True)
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            result = cursor.fetchall()
            cursor.close()
            return result
        except Error as e:
            print(f"Error en fetch_all: {e}")
            return []

    def fetch_one(self, query, params=None):
        query = query.replace('?', '%s')
        try:
            if not self.connection or not self.connection.is_connected():
                self.connect()
            cursor = self.connection.cursor(buffered=True)
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            result = cursor.fetchone()
            cursor.close()
            return result
        except Error as e:
            print(f"Error en fetch_one: {e}")
            return None

    def fetch_all_dict(self, query, params=None):
        query = query.replace('?', '%s')
        try:
            if not self.connection or not self.connection.is_connected():
                self.connect()
            cursor = self.connection.cursor(dictionary=True, buffered=True)
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            result = cursor.fetchall()
            cursor.close()
            return result
        except Error as e:
            print(f"Error en fetch_all_dict: {e}")
            return []

    def fetch_one_dict(self, query, params=None):
        query = query.replace('?', '%s')
        try:
            if not self.connection or not self.connection.is_connected():
                self.connect()
            cursor = self.connection.cursor(dictionary=True, buffered=True)
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            result = cursor.fetchone()
            cursor.close()
            return result
        except Error as e:
            print(f"Error en fetch_one_dict: {e}")
            return None

    def create_tables(self):
        try:
            if not self.connection or not self.connection.is_connected():
                self.connect()
            cursor = self.connection.cursor()

            tables = [
                """CREATE TABLE IF NOT EXISTS usuarios (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(255) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    contrasena VARCHAR(255) NOT NULL,
                    perfil VARCHAR(50) NOT NULL,
                    meta_ventas DOUBLE DEFAULT 0,
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
                """CREATE TABLE IF NOT EXISTS prospectos (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(255) NOT NULL,
                    apellido_paterno VARCHAR(255) NOT NULL,
                    apellido_materno VARCHAR(255),
                    telefono VARCHAR(50),
                    correo VARCHAR(255),
                    direccion TEXT,
                    fecha_nacimiento DATE,
                    edad INT,
                    grado_estudios VARCHAR(100),
                    rfc VARCHAR(50),
                    vendedor_id INT,
                    tipo_prospecto VARCHAR(100) DEFAULT 'No Asociado',
                    numero_seccion VARCHAR(100),
                    nombre_seccion VARCHAR(100),
                    estado VARCHAR(50) DEFAULT 'Nuevo',
                    fecha_contacto TIMESTAMP NULL DEFAULT NULL,
                    bitacora TEXT,
                    puntuacion INT DEFAULT 0, 
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (vendedor_id) REFERENCES usuarios(id)
                )""",
                """CREATE TABLE IF NOT EXISTS clientes (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    numero_alumno VARCHAR(50) UNIQUE NOT NULL,
                    nombre VARCHAR(255) NOT NULL,
                    telefono VARCHAR(50),
                    correo VARCHAR(255),
                    direccion TEXT,
                    fecha_nacimiento DATE,
                    edad INT,
                    grado_estudios VARCHAR(100),
                    rfc VARCHAR(50),
                    vendedor_id INT,
                    prospecto_id INT,
                    tipo_cliente VARCHAR(100) DEFAULT 'No Asociado',
                    fecha_conversion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (vendedor_id) REFERENCES usuarios(id),
                    FOREIGN KEY (prospecto_id) REFERENCES prospectos(id)
                )""",
                """CREATE TABLE IF NOT EXISTS cursos (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(255) NOT NULL,
                    descripcion TEXT,
                    tipo VARCHAR(100),
                    costo_afiliado DOUBLE DEFAULT 0,
                    costo_asociado DOUBLE DEFAULT 0,
                    costo_no_asociado DOUBLE DEFAULT 0,
                    costo_ccie DOUBLE DEFAULT 0,
                    duracion VARCHAR(100),
                    certificacion_conocer BOOLEAN DEFAULT 0
                )""",
                """CREATE TABLE IF NOT EXISTS ventas (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    cliente_id INT NOT NULL,
                    curso_id INT NOT NULL,
                    vendedor_id INT NOT NULL,
                    fecha_venta TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    monto DOUBLE,
                    descuento VARCHAR(50) DEFAULT 'Sin descuento',
                    FOREIGN KEY (cliente_id) REFERENCES clientes(id),
                    FOREIGN KEY (curso_id) REFERENCES cursos(id),
                    FOREIGN KEY (vendedor_id) REFERENCES usuarios(id)
                )""",
                """CREATE TABLE IF NOT EXISTS cursos_tomados (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    cliente_id INT NOT NULL,
                    curso_id INT NOT NULL,
                    fecha_inicio DATE,
                    fecha_termino DATE,
                    estatus VARCHAR(50) DEFAULT 'En curso',
                    FOREIGN KEY (cliente_id) REFERENCES clientes(id),
                    FOREIGN KEY (curso_id) REFERENCES cursos(id)
                )"""
            ]

            for table in tables:
                try:
                    cursor.execute(table)
                except Error as e:
                    print(f"Error al crear tabla: {e}")

                # --- PARCHES INDIVIDUALES (Por si la tabla ya existía de antes) ---
                parches = [
                    "ALTER TABLE clientes ADD COLUMN tipo_cliente VARCHAR(100) DEFAULT 'No Asociado'",
                    "ALTER TABLE clientes ADD COLUMN prospecto_id INT",
                    "ALTER TABLE clientes ADD COLUMN numero_seccion VARCHAR(100)",
                    "ALTER TABLE clientes ADD COLUMN nombre_seccion VARCHAR(100)",
                    "ALTER TABLE cursos CHANGE costo costo_afiliado DOUBLE DEFAULT 0",
                    "ALTER TABLE cursos ADD COLUMN costo_afiliado DOUBLE DEFAULT 0",
                    "ALTER TABLE cursos ADD COLUMN costo_asociado DOUBLE DEFAULT 0",
                    "ALTER TABLE cursos ADD COLUMN costo_no_asociado DOUBLE DEFAULT 0",
                    "ALTER TABLE cursos ADD COLUMN costo_ccie DOUBLE DEFAULT 0",
                    "ALTER TABLE ventas ADD COLUMN descuento VARCHAR(50) DEFAULT 'Sin descuento'",
                    "ALTER TABLE prospectos ADD COLUMN eliminado_por VARCHAR(255) DEFAULT NULL",
                    "ALTER TABLE prospectos ADD COLUMN fecha_papelera DATETIME DEFAULT NULL",
                    "ALTER TABLE prospectos ADD COLUMN motivo_papelera TEXT DEFAULT NULL",
                    "ALTER TABLE prospectos ADD COLUMN estado_anterior VARCHAR(50) DEFAULT 'Nuevo'",
                    "ALTER TABLE prospectos ADD COLUMN proxima_accion VARCHAR(100) DEFAULT NULL",
                    "ALTER TABLE prospectos ADD COLUMN fecha_proxima_accion DATETIME DEFAULT NULL"
                ]
                for parche in parches:
                    try:
                        cursor.execute(parche)
                    except:
                        pass

            self.connection.commit()
            cursor.close()
            self.insert_default_data()

        except Error as e:
            print(f"Error en create_tables: {e}")

    def insert_default_data(self):
        try:
            if not self.connection or not self.connection.is_connected():
                self.connect()

            cursor = self.connection.cursor(buffered=True)

            cursor.execute("SELECT COUNT(*) FROM usuarios")
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    "INSERT INTO usuarios (nombre, email, contrasena, perfil) VALUES (%s, %s, %s, %s)",
                    ("Administrador", "admin@ccie.com", "admin123", "administrador")
                )

                cursos_ejemplo = [
                    ("Profesionalización en Comercialización Inmobiliaria",
                     "Curso integral para profesionales inmobiliarios", "Curso", 3500.00, "40 horas", 1),
                    ("Norma Oficial Mexicana 247-SE-2021", "Especialización en la NOM-247", "Curso", 2800.00,
                     "30 horas", 1),
                    ("Métodos de Opinión de Valor", "Valoración de propiedades", "Curso", 3200.00, "35 horas", 0),
                    ("Inducción a AMPI", "Conoce los fundamentos de AMPI", "Curso", 1500.00, "20 horas", 0),
                    ("Derecho Inmobiliario", "Marco legal del sector inmobiliario", "Curso", 3800.00, "45 horas", 0),
                    ("Compra, Remodelación, Presenta y vende una propiedad", "Proceso completo de venta", "Taller",
                     4200.00, "50 horas", 1),
                    ("De la cita al cierre", "Técnicas de cierre de ventas", "Curso", 2500.00, "25 horas", 0),
                    ("Asesoría en Comercialización inmobiliaria", "Estrategias de comercialización", "Diplomado",
                     5500.00, "80 horas", 1),
                    ("Certificación EC0305 - Atención a clientes", "Certificación CONOCER", "Certificación", 1800.00,
                     "15 horas", 1),
                    ("Certificación EC0784 - Atención al cliente vía telefónica", "Certificación CONOCER",
                     "Certificación", 1800.00, "15 horas", 1),
                    ("Certificación EC0083.01 - Asesoría hipotecaria", "Certificación CONOCER", "Certificación",
                     2200.00, "20 horas", 1),
                    ("Certificación EC0110.02 - Comercialización inmobiliaria", "Certificación CONOCER",
                     "Certificación", 2200.00, "20 horas", 1)
                ]

                for curso in cursos_ejemplo:
                    cursor.execute(
                        "INSERT INTO cursos (nombre, descripcion, tipo, costo, duracion, certificacion_conocer) VALUES (%s, %s, %s, %s, %s, %s)",
                        curso
                    )

                self.connection.commit()

            cursor.close()

        except Error as e:
            print(f"Error al insertar datos por defecto: {e}")


# ==================== MÓDULO DE AUTENTICACIÓN ====================
class AuthManager:
    def __init__(self, db_manager):
        self.db = db_manager
        self.current_user = None
        self.current_user_profile = None

    def login(self, email, password):
        try:
            user = self.db.fetch_one_dict(
                "SELECT id, nombre, email, perfil FROM usuarios WHERE email = ? AND contrasena = ?",
                (email, password)
            )

            if user:
                self.current_user = user
                self.current_user_profile = user['perfil']
                return True
            return False
        except Exception as e:
            mostrar_error(e)
            return False

    def logout(self):
        self.current_user = None
        self.current_user_profile = None

    def get_current_user(self):
        return self.current_user

    def is_admin(self):
        return self.current_user_profile == "administrador"

    def is_executive(self):
        return self.current_user_profile == "directivo"

    def is_advisor(self):
        return self.current_user_profile == "asesor"


# ==================== VENTANA DE LOGIN ====================
class LoginWindow:
    def __init__(self, root, auth_manager, app):
        self.root = root
        self.auth = auth_manager
        self.app = app
        self.root.title("CCIE - CRM Inmobiliario AMPI")

        # Configurar pantalla completa
        self.root.state('zoomed')
        self.root.configure(bg=COLORS['background'])
        self.root.focus_force()

        self.create_widgets()

        # Configurar pantalla completa
        self.root.state('zoomed')
        self.root.configure(bg=COLORS['background'])

        # AQUÍ ESTÁ EL CAMBIO: Comentamos el topmost
        # self.root.attributes('-topmost', True)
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

        tk.Label(form_frame, text="Correo Electrónico:", bg=COLORS['white'], font=("Segoe UI", 12)).pack(anchor='w',
                                                                                                         padx=40,
                                                                                                         pady=(10, 5))
        self.email_entry = tk.Entry(form_frame, font=("Segoe UI", 13), width=35, relief='solid', bd=1)
        self.email_entry.pack(pady=(0, 15), padx=40)
        #self.email_entry.insert(0, "admin@ccie.com")

        tk.Label(form_frame, text="Contraseña:", bg=COLORS['white'], font=("Segoe UI", 12)).pack(anchor='w', padx=40,
                                                                                                 pady=(5, 5))
        self.password_entry = tk.Entry(form_frame, font=("Segoe UI", 13), width=35, show="*", relief='solid', bd=1)
        self.password_entry.pack(pady=(0, 25), padx=40)
        #self.password_entry.insert(0, "admin123")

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

        info_frame = tk.Frame(main_frame, bg=COLORS['background'])

        self.root.bind('<Return>', lambda event: self.login())

    def login(self):
        try:
            email = self.email_entry.get().strip()
            password = self.password_entry.get().strip()

            if not email or not password:
                messagebox.showerror("Error", "Por favor ingresa correo y contraseña")
                return

            if self.auth.login(email, password):
                self.root.withdraw()  #Ocultamos
                self.app.create_main_window()
            else:
                messagebox.showerror("Error", "Credenciales incorrectas")
        except Exception as e:
            mostrar_error(e)


# ==================== CLASE PRINCIPAL ====================
class MainApp:
    def __init__(self):
        try:
            self.db = DatabaseManager()
            self.auth = AuthManager(self.db)
            self.root = tk.Tk()

            try:
                self.root.iconbitmap(default=resource_path("logo_ccie.ico"))
            except:
                pass

                # Ocultar la ventana inicial
            self.root.withdraw()
            self.login_window = LoginWindow(self.root, self.auth, self)
            self.root.mainloop()
        except Exception as e:
            mostrar_error(e)
            sys.exit(1)

            # Ocultar la ventana inicial
            self.root.withdraw()
            self.login_window = LoginWindow(self.root, self.auth, self)
            self.root.mainloop()
        except Exception as e:
            mostrar_error(e)
            sys.exit(1)

    def create_main_window(self):
        try:
            # Cerrar cualquier ventana secundaria que pueda existir
            for widget in tk.Toplevel.__subclasses__():
                if widget != self.root:
                    try:
                        widget.destroy()
                    except:
                        pass

            self.main_window = tk.Toplevel()
            self.main_window.title(f"CCIE CRM - {self.auth.get_current_user()['nombre']}")
            self.main_window.state('zoomed')
            self.main_window.configure(bg=COLORS['background'])
            self.main_window.protocol("WM_DELETE_WINDOW", self.cerrar_app)

            try:
                self.root.iconbitmap(resource_path("logo.ico"))
            except:
                pass

            self.main_window.focus_force()

            self.style = ttk.Style()
            self.style.theme_use('clam')
            self.style.configure('TFrame', background=COLORS['background'])
            self.style.configure('TLabel', background=COLORS['background'], font=('Segoe UI', 10))
            self.style.configure('TButton', font=('Segoe UI', 10))
            self.style.configure('Treeview', font=('Segoe UI', 10), rowheight=28)
            self.style.configure('Treeview.Heading', font=('Segoe UI', 11, 'bold'))

            def acelerar_scroll_horizontal(event):
                velocidad = 4
                if event.delta:
                    try:
                        event.widget.xview_scroll(int(-1 * (event.delta / 120) * velocidad), "units")
                    except:
                        pass

            self.main_window.bind_class("Treeview", "<Shift-MouseWheel>", acelerar_scroll_horizontal)

            def foco_siguiente(event):
                event.widget.tk_focusNext().focus_set()
                return "break"

            def foco_anterior(event):
                event.widget.tk_focusPrev().focus_set()
                return "break"

            # Aplicarlo a todas las cajas de texto y listas desplegables del sistema
            for clase in ['Entry', 'TEntry', 'TCombobox']:
                self.main_window.bind_class(clase, '<Down>', foco_siguiente)
                self.main_window.bind_class(clase, '<Up>', foco_anterior)

            self.create_menu()

            self.notebook = ttk.Notebook(self.main_window)
            self.notebook.pack(expand=True, fill='both', padx=15, pady=15)

            if self.auth.is_admin():
                self.create_admin_tabs()
            elif self.auth.is_executive():
                self.create_executive_tabs()
            elif self.auth.is_advisor():
                self.create_advisor_tabs()

            self.status_bar = tk.Label(
                self.main_window,
                text=f"👤 Usuario: {self.auth.get_current_user()['nombre']} | Perfil: {self.auth.current_user_profile} | Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
                relief='sunken',
                anchor='w',
                bg=COLORS['primary'],
                fg=COLORS['white'],
                font=('Segoe UI', 10)
            )
            self.status_bar.pack(side='bottom', fill='x')

            self.main_window.focus()
            # Abre automáticamente "Mis seguimientos de hoy" si el usuario tiene pendientes hoy
            self.main_window.after(800, lambda: self.ver_seguimientos_hoy(silencioso=True))

        except Exception as e:
            mostrar_error(e)

    def create_menu(self):
        menubar = tk.Menu(self.main_window)
        self.main_window.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=file_menu)
        file_menu.add_command(label="Cerrar Sesión", command=self.logout)
        file_menu.add_separator()
        file_menu.add_command(label="Salir", command=self.cerrar_app)

        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Ayuda", menu=help_menu)
        help_menu.add_command(label="Acerca de", command=self.show_about)

    def cerrar_app(self):
        if messagebox.askyesno("Salir", "¿Estás seguro de que deseas salir?"):
            self.main_window.quit()
            self.main_window.destroy()
            sys.exit()

    def logout(self):
        try:
            self.auth.logout()
            self.main_window.destroy()  # Cierra la  ventana del CRM
            self.root.deiconify()       # Vuelve a mostrar el Login que estaba oculto
            self.root.state('zoomed')   # Asegura que siga en pantalla completa
        except Exception as e:
            mostrar_error(e)

    def show_about(self):
        messagebox.showinfo(
            "Acerca de CCIE CRM",
            "🏢 Sistema CRM para Centro de Estudios Inmobiliarios\n"
            "Basado en el diseño de AMPI México\n"
            "Versión 2.0 - Lógica Prospecto → Cliente\n"
            "Desarrollado para gestión de cursos y prospectos\n\n"
            "© 2024 CCIE - Todos los derechos reservados"
        )

    # ==================== FUNCIONES AUXILIARES ====================
    def generar_numero_alumno(self):
        año = datetime.now().year
        ultimo = self.db.fetch_one("SELECT numero_alumno FROM clientes ORDER BY id DESC LIMIT 1")
        if ultimo and ultimo[0]:
            partes = ultimo[0].split('-')
            if len(partes) == 3 and partes[0] == 'A' and partes[1] == str(año):
                try:
                    num = int(partes[2]) + 1
                    return f"A-{año}-{num:04d}"
                except:
                    pass
        return f"A-{año}-0001"

    def convertir_prospecto_a_cliente(self, prospecto_id):
        try:
            prospecto = self.db.fetch_one_dict("SELECT * FROM prospectos WHERE id = ?", (prospecto_id,))
            if not prospecto:
                messagebox.showerror("Error", "Prospecto no encontrado")
                return False

            existente = self.db.fetch_one("SELECT id FROM clientes WHERE prospecto_id = ?", (prospecto_id,))
            if existente:
                messagebox.showinfo("Info", "Este prospecto ya fue convertido a cliente")
                return False

            numero_alumno = self.generar_numero_alumno()

            # Unimos los 3 apartados en una sola variable:
            nombre_completo = f"{prospecto['nombre']} {prospecto['apellido_paterno']} {prospecto['apellido_materno'] or ''}".strip()

            # 🔥 AQUI ESTÁ LA CORRECCIÓN: Rescatamos explícitamente el tipo de prospecto
            # Si por alguna razón está vacío, le ponemos 'No Asociado' por seguridad
            tipo_para_cliente = prospecto.get('tipo_prospecto')
            if not tipo_para_cliente or str(tipo_para_cliente).strip() == '':
                tipo_para_cliente = 'No Asociado'

            # Aseguramos que la columna exista por si las moscas (Parche de seguridad)
            try: self.db.execute_query("ALTER TABLE clientes ADD COLUMN tipo_cliente VARCHAR(100) DEFAULT 'No Asociado'")
            except: pass

            self.db.execute_query("""
                            INSERT INTO clientes 
                            (numero_alumno, nombre, telefono, correo, direccion, fecha_nacimiento, 
                             edad, grado_estudios, rfc, vendedor_id, prospecto_id, tipo_cliente)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                numero_alumno, nombre_completo, prospecto['telefono'], prospecto['correo'],
                prospecto['direccion'], prospecto['fecha_nacimiento'], prospecto['edad'],
                prospecto['grado_estudios'], prospecto['rfc'], prospecto['vendedor_id'], prospecto_id, tipo_para_cliente
            ))

            messagebox.showinfo("🎓 Éxito", f"¡Prospecto convertido a cliente!\nNúmero de Alumno: {numero_alumno}\nClasificación: {tipo_para_cliente}")
            return True
        except Exception as e:
            mostrar_error(e)
            return False

    # ==================== PESTAÑAS DE ADMINISTRADOR ====================
    def create_admin_tabs(self):
        try:
            self.tab_prospectos = ttk.Frame(self.notebook)
            self.tab_clientes = ttk.Frame(self.notebook)
            self.tab_ventas = ttk.Frame(self.notebook)
            self.tab_cursos = ttk.Frame(self.notebook)
            self.tab_usuarios = ttk.Frame(self.notebook)
            self.tab_dashboard = ttk.Frame(self.notebook)
            self.tab_clasificaciones = ttk.Frame(self.notebook)
            self.tab_papelera = ttk.Frame(self.notebook)

            self.notebook.add(self.tab_prospectos, text="📋 Prospectos")
            self.notebook.add(self.tab_clientes, text="👤 Clientes")
            self.notebook.add(self.tab_ventas, text="💰 Ventas")
            self.notebook.add(self.tab_cursos, text="📚 Cursos")
            self.notebook.add(self.tab_usuarios, text="👥 Usuarios")
            self.notebook.add(self.tab_dashboard, text="📊 Dashboard")
            self.notebook.add(self.tab_clasificaciones, text="⭐ Clasificaciones")
            self.notebook.add(self.tab_papelera, text="🗑️ Papelera")

            self.create_prospectos_tab()
            self.create_clientes_tab()
            self.create_ventas_tab()
            self.create_cursos_tab()
            self.create_usuarios_tab()
            self.create_dashboard_tab()
            self.create_clasificaciones_tab()
            self.create_papelera_tab()
        except Exception as e:
            mostrar_error(e)

    # ==================== PESTAÑA DE PROSPECTOS ====================
    def create_prospectos_tab(self):
        try:
            main_frame = ttk.Frame(self.tab_prospectos)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            action_frame = ttk.Frame(main_frame)
            action_frame.pack(fill='x', pady=(0, 10))
            ttk.Button(action_frame, text="➕ Nuevo Prospecto", command=self.create_prospecto_form).pack(side='left',
                                                                                                        padx=5)
            ttk.Button(action_frame, text="✏️ Editar Prospecto", command=self.edit_prospecto_form).pack(side='left',
                                                                                                        padx=5)
            ttk.Button(action_frame, text="🗑️ Enviar a Papelera", command=self.delete_prospecto).pack(side='left',
                                                                                                     padx=5)
            ttk.Button(action_frame, text="📝 Actualizar Estado", command=self.update_prospecto_form).pack(side='left',
                                                                                                          padx=5)
            ttk.Button(action_frame, text="🔄 Convertir a Cliente", command=self.convertir_prospecto_seleccionado).pack(
                side='left', padx=5)
            ttk.Button(action_frame, text="📖 Añadir Seguimiento", command=self.add_seguimiento_form).pack(side='left',
                                                                                                          padx=5)
            ttk.Button(action_frame, text="⭐ Puntuar (Scoring)", command=self.score_prospecto_form).pack(side='left',
                                                                                                         padx=5)
            ttk.Button(action_frame, text="📅 Mis Seguimientos de Hoy", command=self.ver_seguimientos_hoy).pack(
                side='left', padx=5)

            tree_frame = ttk.Frame(main_frame)
            tree_frame.pack(fill='both', expand=True)

            columns = (
                'ID', 'Nombre', 'Ap. Paterno', 'Ap. Materno', 'Edad', 'Teléfono', 'Correo',
                'Tipo / Sección', 'Estado', 'Vendedor', 'Seguimiento'
            )

            v_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical')
            v_scrollbar.pack(side='right', fill='y')
            h_scrollbar = ttk.Scrollbar(tree_frame, orient='horizontal')
            h_scrollbar.pack(side='bottom', fill='x')

            self.prospectos_tree = ttk.Treeview(tree_frame, columns=columns, displaycolumns=columns[1:],
                                                show='headings', height=18,
                                                yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

            v_scrollbar.config(command=self.prospectos_tree.yview)
            h_scrollbar.config(command=self.prospectos_tree.xview)

            col_widths = [40, 120, 120, 120, 50, 100, 150, 280, 260, 120, 500]

            for col, width in zip(columns, col_widths):
                self.prospectos_tree.heading(col, text=col)
                if col == 'Edad':
                    self.prospectos_tree.column(col, width=width, minwidth=40, anchor='center', stretch=False)
                else:
                    self.prospectos_tree.column(col, width=width, minwidth=100, stretch=False)

            self.prospectos_tree.pack(side='left', fill='both', expand=True)
            self.load_prospectos()
        except Exception as e:
            mostrar_error(e)

    def load_prospectos(self):
        try:
            for item in self.prospectos_tree.get_children():
                self.prospectos_tree.delete(item)

            prospectos = self.db.fetch_all_dict("""
                SELECT p.*, u.nombre as vendedor,
                       DATE_FORMAT(p.fecha_proxima_accion, '%d/%m/%Y - %H:%i h.') as prox_fecha_fmt
                FROM prospectos p
                LEFT JOIN usuarios u ON p.vendedor_id = u.id
                WHERE p.estado NOT IN ('Cerrado', 'Papelera')
                ORDER BY p.id DESC
            """)

            for p in prospectos:
                tipo = p.get('tipo_prospecto') or 'Sin tipo'
                if tipo in ('Afiliado', 'Asociado') and p.get('numero_seccion') and p.get('nombre_seccion'):
                    tipo_str = f"{tipo} ({p['numero_seccion']} - {p['nombre_seccion']})"
                else:
                    tipo_str = tipo

                # Formato: En seguimiento -> Llamar (08/10/2026 - 11:00 h.)
                estado_base = p.get('estado') or 'Nuevo'
                prox_acc = p.get('proxima_accion')
                prox_fec = p.get('prox_fecha_fmt')
                if prox_acc and prox_fec:
                    estado_mostrar = f"{estado_base} → {prox_acc} ({prox_fec})"
                else:
                    estado_mostrar = estado_base

                bitacora_completa = str(p.get('bitacora') or '').strip()
                if bitacora_completa:
                    lineas = bitacora_completa.split('\n')
                    seguimiento_mostrar = f"({len(lineas)} reg.) Último: {lineas[-1]}"
                else:
                    seguimiento_mostrar = "Sin seguimientos registrados"

                self.prospectos_tree.insert('', 'end', values=(
                    p['id'],
                    p['nombre'],
                    p['apellido_paterno'],
                    p['apellido_materno'] or '',
                    p['edad'] if p['edad'] is not None else '',
                    p['telefono'] or '',
                    p['correo'] or '',
                    tipo_str,
                    estado_mostrar,
                    p['vendedor'] or 'Sin asignar',
                    seguimiento_mostrar
                ))
        except Exception as e:
            mostrar_error(e)

    def add_seguimiento_form(self, prospecto_id_directo=None, callback_al_guardar=None):
        try:
            if prospecto_id_directo:
                prospecto_id = prospecto_id_directo
            else:
                tree = self.advisor_prospectos_tree if self.auth.is_advisor() else self.prospectos_tree
                selected = tree.selection()
                if not selected:
                    messagebox.showwarning("Advertencia", "Selecciona un prospecto de la tabla primero")
                    return
                item = tree.item(selected[0])
                prospecto_id = item['values'][0]

            prospecto = self.db.fetch_one_dict(
                "SELECT id, nombre, apellido_paterno, estado, bitacora, proxima_accion, fecha_proxima_accion FROM prospectos WHERE id = ?",
                (prospecto_id,)
            )
            if not prospecto:
                return

            nombre_completo = f"{prospecto['nombre']} {prospecto.get('apellido_paterno') or ''}".strip()
            bitacora_actual = prospecto.get('bitacora') or ""

            form = tk.Toplevel(self.main_window)
            form.title(f"Seguimiento Comercial - {nombre_completo}")
            form.geometry("600x680")
            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
            form.grab_set()
            form.focus_force()

            tk.Label(
                form, text=f"📋 Seguimiento de Prospecto:\n{nombre_completo}",
                font=('Segoe UI', 13, 'bold'), bg=COLORS['background'], fg=COLORS['primary']
            ).pack(pady=(12, 5))

            # 1. Historial de seguimientos
            tk.Label(form, text="Historial de seguimientos:", font=('Segoe UI', 10, 'bold'), bg=COLORS['background']).pack(anchor='w', padx=25)
            txt_historial = scrolledtext.ScrolledText(form, height=8, width=64, font=('Segoe UI', 10), bg='#E8F5E9')
            txt_historial.pack(padx=25, pady=5)
            txt_historial.insert("1.0", bitacora_actual if bitacora_actual else "No hay seguimientos previos registrados.")
            txt_historial.config(state='disabled')

            # 2. Nota o resultado del contacto actual
            tk.Label(form, text="Comentarios / Qué se habló con el prospecto:*", font=('Segoe UI', 10, 'bold'), bg=COLORS['background']).pack(anchor='w', padx=25, pady=(8, 0))
            txt_nueva_nota = scrolledtext.ScrolledText(form, height=4, width=64, font=('Segoe UI', 10))
            txt_nueva_nota.pack(padx=25, pady=5)
            txt_nueva_nota.focus()

            # 3. Bloque para programar Próxima Acción y Fecha/Hora
            prox_frame = ttk.LabelFrame(form, text="📅 Programar Próximo Seguimiento")
            prox_frame.pack(fill='x', padx=25, pady=10)

            tk.Label(prox_frame, text="Próxima acción:*", font=('Segoe UI', 10, 'bold'), bg=COLORS['background']).grid(row=0, column=0, sticky='w', padx=12, pady=8)

            opciones_accion = [
                'Llamar',
                'WhatsApp',
                'Correo',
                'Reunión',
                'Enviar información',
                'Enviar cotización',
                'Dar seguimiento',
                'Sin acción pendiente (Finalizado)'
            ]
            combo_accion = ttk.Combobox(prox_frame, values=opciones_accion, state='readonly', width=34, font=('Segoe UI', 10))
            combo_accion.set(prospecto.get('proxima_accion') or 'Llamar')
            combo_accion.grid(row=0, column=1, sticky='w', padx=10, pady=8)

            tk.Label(prox_frame, text="Fecha programada:*", font=('Segoe UI', 10, 'bold'), bg=COLORS['background']).grid(row=1, column=0, sticky='w', padx=12, pady=8)

            fecha_box = tk.Frame(prox_frame, bg=COLORS['background'])
            fecha_box.grid(row=1, column=1, sticky='w', padx=10, pady=8)

            ahora = prospecto.get('fecha_proxima_accion') or datetime.now()
            dias_vals = [f"{d:02d}" for d in range(1, 32)]
            meses_vals = [f"{m:02d}" for m in range(1, 13)]
            años_vals = [str(a) for a in range(datetime.now().year, datetime.now().year + 3)]

            cb_dia = ttk.Combobox(fecha_box, values=dias_vals, state='readonly', width=4)
            cb_dia.set(f"{ahora.day:02d}")
            cb_dia.pack(side='left', padx=(0, 4))

            tk.Label(fecha_box, text="/", bg=COLORS['background'], font=('Segoe UI', 10, 'bold')).pack(side='left')
            cb_mes = ttk.Combobox(fecha_box, values=meses_vals, state='readonly', width=4)
            cb_mes.set(f"{ahora.month:02d}")
            cb_mes.pack(side='left', padx=4)

            tk.Label(fecha_box, text="/", bg=COLORS['background'], font=('Segoe UI', 10, 'bold')).pack(side='left')
            cb_anio = ttk.Combobox(fecha_box, values=años_vals, state='readonly', width=6)
            cb_anio.set(str(ahora.year))
            cb_anio.pack(side='left', padx=(4, 0))

            tk.Label(prox_frame, text="Hora programada:*", font=('Segoe UI', 10, 'bold'), bg=COLORS['background']).grid(row=2, column=0, sticky='w', padx=12, pady=8)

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
                    messagebox.showwarning("Campo requerido", "Escribe un breve comentario del seguimiento o acuerdo con el prospecto.")
                    return

                fecha_registro_str = datetime.now().strftime('%d/%m/%Y %H:%M')

                if accion_elegida == 'Sin acción pendiente (Finalizado)':
                    prox_accion_db = None
                    prox_fecha_db = None
                    nota_formateada = f"[{fecha_registro_str}] {nueva_nota} (Sin acción pendiente)"
                    nuevo_estado = prospecto.get('estado') or 'En seguimiento'
                else:
                    try:
                        fecha_dt = datetime.strptime(
                            f"{cb_dia.get()}/{cb_mes.get()}/{cb_anio.get()} {cb_hora.get()}:{cb_min.get()}",
                            "%d/%m/%Y %H:%M"
                        )
                    except ValueError:
                        messagebox.showerror("Fecha inválida", "La fecha seleccionada no es válida.")
                        return

                    prox_accion_db = accion_elegida
                    prox_fecha_db = fecha_dt.strftime('%Y-%m-%d %H:%M:%S')
                    fecha_legible = fecha_dt.strftime('%d/%m/%Y - %H:%M h.')
                    nota_formateada = f"[{fecha_registro_str}] {nueva_nota} | ➡️ Próxima acción: {accion_elegida} ({fecha_legible})"

                    # Si estaba en 'Nuevo', lo pasamos automáticamente a 'En seguimiento'
                    estado_actual = prospecto.get('estado') or 'Nuevo'
                    nuevo_estado = 'En seguimiento' if estado_actual in ('Nuevo', 'Contactado') else estado_actual

                nota_final = f"{bitacora_actual}\n{nota_formateada}" if bitacora_actual.strip() else nota_formateada

                self.db.execute_query("""
                    UPDATE prospectos 
                    SET bitacora = ?, proxima_accion = ?, fecha_proxima_accion = ?, estado = ?
                    WHERE id = ?
                """, (nota_final, prox_accion_db, prox_fecha_db, nuevo_estado, prospecto_id))

                messagebox.showinfo("✅ Seguimiento Guardado", "El seguimiento y la próxima acción han sido actualizados.")
                form.destroy()

                if self.auth.is_advisor():
                    self.cargar_advisor_prospectos()
                    if hasattr(self, 'advisor_seguimiento_tree'):
                        self.load_advisor_dashboard_data()
                else:
                    self.load_prospectos()
                    if hasattr(self, 'vendedores_tree'):
                        self.load_dashboard_data()

                if callback_al_guardar:
                    callback_al_guardar()

            btn_frame = ttk.Frame(form)
            btn_frame.pack(pady=15)
            ttk.Button(btn_frame, text="💾 Guardar Seguimiento", command=save_seguimiento, width=22).pack(side='left', padx=10)
            ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
        except Exception as e:
            mostrar_error(e)

    def ver_seguimientos_hoy(self, silencioso=False):
        """Ventana interactiva de 'Mis seguimientos de hoy' con salto directo al prospecto"""
        try:
            es_asesor = self.auth.is_advisor()
            vendedor_id = self.auth.get_current_user()['id']

            filtro_vendedor = "AND p.vendedor_id = ?" if es_asesor else ""
            params = (vendedor_id,) if es_asesor else ()

            query = f"""
                SELECT p.id, p.nombre, p.apellido_paterno, p.apellido_materno, p.telefono,
                       p.estado, p.proxima_accion, p.fecha_proxima_accion, p.bitacora,
                       u.nombre as vendedor,
                       DATE_FORMAT(p.fecha_proxima_accion, '%d/%m/%Y - %H:%i h.') as fecha_fmt,
                       CASE 
                           WHEN DATE(p.fecha_proxima_accion) < CURDATE() THEN 'ATRASADO'
                           WHEN DATE(p.fecha_proxima_accion) = CURDATE() THEN 'HOY'
                           ELSE 'PRÓXIMO'
                       END as urgencia
                FROM prospectos p
                LEFT JOIN usuarios u ON p.vendedor_id = u.id
                WHERE p.estado NOT IN ('Cerrado', 'Papelera')
                  AND p.proxima_accion IS NOT NULL
                  AND p.fecha_proxima_accion IS NOT NULL
                  {filtro_vendedor}
                ORDER BY p.fecha_proxima_accion ASC
            """
            registros = self.db.fetch_all_dict(query, params)

            # Si se llamó automáticamente al iniciar sesión y no tiene nada para HOY ni ATRASADO, no estorbamos
            hay_urgentes = any(r['urgencia'] in ('HOY', 'ATRASADO') for r in registros)
            if silencioso and not hay_urgentes:
                return

            win = tk.Toplevel(self.main_window)
            win.title("📅 Mis Seguimientos de Hoy")
            win.geometry("1020x580")
            win.configure(bg=COLORS['background'])
            win.transient(self.main_window)
            win.focus_force()

            # Encabezado y tarjetas de resumen
            header_frame = ttk.LabelFrame(win, text="🔔 Panel de Control de Seguimientos Comerciales")
            header_frame.pack(fill='x', padx=15, pady=10)

            cards_container = tk.Frame(header_frame, bg=COLORS['background'])
            cards_container.pack(fill='x', padx=10, pady=5)

            filtro_var = tk.StringVar(value="HOY_Y_ATRASADOS")

            # Tabla de seguimientos
            tree_frame = ttk.Frame(win)
            tree_frame.pack(fill='both', expand=True, padx=15, pady=5)

            cols = ('ID', 'Prioridad', 'Fecha y Hora', 'Acción a Realizar', 'Prospecto', 'Teléfono', 'Estado', 'Vendedor', 'Última Nota')
            v_scroll = ttk.Scrollbar(tree_frame, orient='vertical')
            v_scroll.pack(side='right', fill='y')
            h_scroll = ttk.Scrollbar(tree_frame, orient='horizontal')
            h_scroll.pack(side='bottom', fill='x')

            seg_tree = ttk.Treeview(
                tree_frame, columns=cols, displaycolumns=cols[1:],
                show='headings', height=13,
                yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set
            )
            v_scroll.config(command=seg_tree.yview)
            h_scroll.config(command=seg_tree.xview)

            widths = [40, 120, 150, 150, 200, 110, 120, 140, 350]
            for c, w in zip(cols, widths):
                seg_tree.heading(c, text=c)
                seg_tree.column(c, width=w, minwidth=70, stretch=False)

            seg_tree.tag_configure('HOY', background='#FFF9C4')       # Amarillo suave para hoy
            seg_tree.tag_configure('ATRASADO', background='#FFCDD2')  # Rojo suave para vencidos
            seg_tree.tag_configure('PRÓXIMO', background='#E8F5E9')   # Verde suave para futuros

            seg_tree.pack(side='left', fill='both', expand=True)

            def recargar_agenda():
                for w in cards_container.winfo_children():
                    w.destroy()
                for item in seg_tree.get_children():
                    seg_tree.delete(item)

                datos = self.db.fetch_all_dict(query, params)
                n_hoy = sum(1 for r in datos if r['urgencia'] == 'HOY')
                n_atrasados = sum(1 for r in datos if r['urgencia'] == 'ATRASADO')
                n_proximos = sum(1 for r in datos if r['urgencia'] == 'PRÓXIMO')

                tarjetas = [
                    ("📌 Para Hoy", n_hoy, COLORS['warning']),
                    ("⚠️ Atrasados", n_atrasados, COLORS['danger']),
                    ("🗓️ Próximos Días", n_proximos, COLORS['primary'])
                ]
                for idx, (tit, cant, col) in enumerate(tarjetas):
                    card = tk.Frame(cards_container, bg=COLORS['white'], relief='solid', bd=1)
                    card.grid(row=0, column=idx, padx=12, pady=5, sticky='nsew')
                    tk.Label(card, text=tit, font=("Segoe UI", 10), bg=COLORS['white']).pack(padx=20, pady=(5, 0))
                    tk.Label(card, text=str(cant), font=("Segoe UI", 16, "bold"), bg=COLORS['white'], fg=col).pack(padx=20, pady=(0, 5))

                modo = filtro_var.get()
                for r in datos:
                    if modo == "SOLO_HOY" and r['urgencia'] != 'HOY':
                        continue
                    if modo == "HOY_Y_ATRASADOS" and r['urgencia'] not in ('HOY', 'ATRASADO'):
                        continue

                    icono = "📌 HOY" if r['urgencia'] == 'HOY' else ("⚠️ ATRASADO" if r['urgencia'] == 'ATRASADO' else "🗓️ PRÓXIMO")
                    nom_completo = f"{r['nombre']} {r.get('apellido_paterno') or ''} {r.get('apellido_materno') or ''}".strip()
                    ult_nota = (r.get('bitacora') or '').strip().split('\n')[-1] if r.get('bitacora') else 'Sin notas'

                    seg_tree.insert('', 'end', values=(
                        r['id'],
                        icono,
                        r['fecha_fmt'],
                        f"👉 {r['proxima_accion']}",
                        nom_completo,
                        r.get('telefono') or '',
                        r.get('estado') or 'En seguimiento',
                        r.get('vendedor') or 'Sin asignar',
                        ult_nota
                    ), tags=(r['urgencia'],))

            # Filtros rápidos arriba de la tabla
            filter_bar = tk.Frame(header_frame, bg=COLORS['background'])
            filter_bar.pack(fill='x', padx=12, pady=(2, 8))
            tk.Label(filter_bar, text="Mostrar:", font=('Segoe UI', 10, 'bold'), bg=COLORS['background']).pack(side='left', padx=(0, 10))
            ttk.Radiobutton(filter_bar, text="📌 Hoy + ⚠️ Atrasados", variable=filtro_var, value="HOY_Y_ATRASADOS", command=recargar_agenda).pack(side='left', padx=8)
            ttk.Radiobutton(filter_bar, text="Solo Hoy", variable=filtro_var, value="SOLO_HOY", command=recargar_agenda).pack(side='left', padx=8)
            ttk.Radiobutton(filter_bar, text="Todos los programados", variable=filtro_var, value="TODOS", command=recargar_agenda).pack(side='left', padx=8)

            def ir_al_prospecto(event=None):
                sel = seg_tree.selection()
                if not sel:
                    messagebox.showwarning("Selección", "Selecciona un seguimiento de la lista.")
                    return
                p_id = seg_tree.item(sel[0])['values'][0]

                # Cambiamos a la pestaña de Prospectos y seleccionamos la fila exacta
                self.notebook.select(self.tab_prospectos)
                main_tree = self.advisor_prospectos_tree if es_asesor else self.prospectos_tree

                encontrado = False
                for row_id in main_tree.get_children():
                    if str(main_tree.item(row_id)['values'][0]) == str(p_id):
                        main_tree.selection_set(row_id)
                        main_tree.focus(row_id)
                        main_tree.see(row_id)
                        encontrado = True
                        break

                if encontrado:
                    win.destroy()
                else:
                    messagebox.showinfo("Info", "El prospecto no se encuentra en la vista activa.")

            def atender_seguimiento():
                sel = seg_tree.selection()
                if not sel:
                    messagebox.showwarning("Selección", "Selecciona un prospecto para registrar su seguimiento.")
                    return
                p_id = seg_tree.item(sel[0])['values'][0]
                self.add_seguimiento_form(prospecto_id_directo=p_id, callback_al_guardar=recargar_agenda)

            def marcar_completado():
                sel = seg_tree.selection()
                if not sel:
                    messagebox.showwarning("Selección", "Selecciona un seguimiento para marcarlo como completado.")
                    return
                vals = seg_tree.item(sel[0])['values']
                p_id, accion_txt, nom_p = vals[0], vals[3], vals[4]

                if not messagebox.askyesno("Completar Acción", f"¿Marcar '{accion_txt}' con {nom_p} como realizada?"):
                    return

                p_actual = self.db.fetch_one_dict("SELECT bitacora FROM prospectos WHERE id = ?", (p_id,))
                bit_ant = (p_actual.get('bitacora') or '').strip()
                f_hoy = datetime.now().strftime('%d/%m/%Y %H:%M')
                nueva_linea = f"[{f_hoy}] ✅ Acción completada: {accion_txt}"
                bit_final = f"{bit_ant}\n{nueva_linea}" if bit_ant else nueva_linea

                self.db.execute_query(
                    "UPDATE prospectos SET proxima_accion = NULL, fecha_proxima_accion = NULL, bitacora = ? WHERE id = ?",
                    (bit_final, p_id)
                )
                recargar_agenda()
                if es_asesor:
                    self.cargar_advisor_prospectos()
                else:
                    self.load_prospectos()

            # Doble clic lleva directo al prospecto en la tabla principal
            seg_tree.bind("<Double-1>", ir_al_prospecto)

            btn_bar = ttk.Frame(win)
            btn_bar.pack(fill='x', padx=15, pady=10)
            ttk.Button(btn_bar, text="🎯 Ir al Prospecto (Doble Clic)", command=ir_al_prospecto).pack(side='left', padx=5)
            ttk.Button(btn_bar, text="📖 Registrar / Reprogramar Seguimiento", command=atender_seguimiento).pack(side='left', padx=5)
            ttk.Button(btn_bar, text="✅ Marcar como Realizado", command=marcar_completado).pack(side='left', padx=5)
            ttk.Button(btn_bar, text="Cerrar", command=win.destroy).pack(side='right', padx=5)

            recargar_agenda()
        except Exception as e:
            mostrar_error(e)


    def convertir_prospecto_seleccionado(self):
        try:
            tree = self.advisor_prospectos_tree if self.auth.is_advisor() else self.prospectos_tree
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un prospecto para convertir")
                return

            item = tree.item(selected[0])
            prospecto_id = item['values'][0]

            prospecto = self.db.fetch_one_dict("SELECT * FROM prospectos WHERE id = ?", (prospecto_id,))
            if not prospecto:
                return

            if prospecto['estado'] == 'Cerrado':
                messagebox.showinfo("Info", "Este prospecto ya fue convertido a cliente anteriormente.")
                return

            confirm = messagebox.askyesno(
                "Confirmar",
                f"¿Estás seguro de convertir a {prospecto['nombre']} en Cliente?"
            )
            if not confirm:
                return

            num_alumno = self.generar_numero_alumno()
            nombre_completo = f"{prospecto['nombre']} {prospecto.get('apellido_paterno') or ''} {prospecto.get('apellido_materno') or ''}".strip()
            tipo_para_cliente = (prospecto.get('tipo_prospecto') or 'No Asociado').strip()
            num_seccion = prospecto.get('numero_seccion') or ''
            nom_seccion = prospecto.get('nombre_seccion') or ''

            # Pasamos TODA la info (incluyendo región y sección) a la tabla clientes
            self.db.execute_query("""
                            INSERT INTO clientes 
                            (numero_alumno, nombre, telefono, correo, direccion, fecha_nacimiento, edad, grado_estudios, rfc, vendedor_id, prospecto_id, tipo_cliente, numero_seccion, nombre_seccion)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                num_alumno, nombre_completo, prospecto.get('telefono'), prospecto.get('correo'),
                prospecto.get('direccion'), prospecto.get('fecha_nacimiento'), prospecto.get('edad'),
                prospecto.get('grado_estudios'), prospecto.get('rfc'), prospecto.get('vendedor_id'),
                prospecto_id, tipo_para_cliente, num_seccion, nom_seccion
            ))

            self.db.execute_query("UPDATE prospectos SET estado = 'Cerrado' WHERE id = ?", (prospecto_id,))

            messagebox.showinfo(
                "✅ Éxito",
                f"Prospecto convertido a cliente exitosamente.\nN° de Alumno: {num_alumno}\nTipo asignado: {tipo_para_cliente}"
            )

            if hasattr(self, 'clasificaciones_tree'):
                try: self.load_clasificaciones()
                except: pass
            if hasattr(self, 'vendedores_tree'):
                try: self.load_dashboard_data()
                except: pass
            if hasattr(self, 'advisor_seguimiento_tree'):
                try: self.load_advisor_dashboard_data()
                except: pass

            if self.auth.is_advisor():
                try: self.cargar_advisor_prospectos()
                except: pass
                if hasattr(self, 'advisor_clientes_tree'):
                    try: self.cargar_advisor_clientes()
                    except: pass
            else:
                try: self.load_prospectos()
                except: pass
                if hasattr(self, 'clientes_tree'):
                    try: self.load_clientes()
                    except: pass

        except Exception as e:
            mostrar_error(e)

    def create_prospecto_form(self):
        try:
            form = tk.Toplevel(self.main_window)
            form.title("Nuevo Prospecto")
            form.geometry("570x780")
            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
            form.grab_set()
            form.focus_force()

            vendedores = self.db.fetch_all_dict(
                "SELECT id, nombre FROM usuarios WHERE perfil IN ('asesor', 'directivo', 'administrador')")

            secciones_ampi = {
                "1 - BAJA CALIFORNIA": ["ENSENADA", "MEXICALI", "PLAYAS DEL ROSARITO", "SAN FELIPE BAJA CALIFORNIA", "TIJUANA", "TECATE", "SAN QUINTÍN"],
                "2 - SONORA CENTRO": ["GUAYMAS - SAN CARLOS", "NOGALES", "HERMOSILLO", "PUERTO PEÑASCO"],
                "3 - CHIHUAHUA": ["CHIHUAHUA", "CD. CUAUHTÉMOC", "CD. JUÁREZ", "HIDALGO DEL PARRAL", "NOROESTE DE CHIHUAHUA"],
                "4 - NORTE NORESTE": ["MONTERREY", "MATAMOROS", "NUEVO LAREDO", "REYNOSA", "TAMPICO", "CD. VICTORIA"],
                "5 - REGIÓN 5": ["LAGUNA", "MONCLOVA", "SALTILLO", "PIEDRAS NEGRAS", "DURANGO", "GÓMEZ LERDO"],
                "6 - PACÍFICO NORTE": ["LA PAZ, B.C.S.", "LOS CABOS", "CULIACÁN", "LOS MOCHIS", "MAZATLÁN"],
                "7 - CENTRAL": ["AGUASCALIENTES", "SAN LUIS POTOSÍ", "ZACATECAS", "ALTIPLANO POTOSINO"],
                "8 - QUERÉTARO": ["METROPOLITANA DE COLÓN", "QUERÉTARO", "SAN JUAN DEL RÍO", "MUNICIPIOS MÁGICOS"],
                "9 - MICHOACÁN": ["MORELIA", "URUAPAN", "ZAMORA", "LA PIEDAD", "LÁZARO CÁRDENAS"],
                "10 - OCCIDENTE": ["COLIMA", "GUADALAJARA", "MANZANILLO - COSTALEGRE", "PUERTO VALLARTA", "CHAPALA", "TEPATITLÁN"],
                "11 - NAYARIT": ["TEPIC", "RIVIERA NAYARITA", "COMPOSTELA", "CABO BAHÍA SUR"],
                "12 - GUANAJUATO": ["CELAYA", "GUANAJUATO CAPITAL", "IRAPUATO", "LEÓN", "SAN MIGUEL DE ALLENDE", "SALAMANCA", "DOLORES HIDALGO"],
                "13 - ORIENTE": ["CIUDAD DE PUEBLA", "CIUDAD DE TLAXCALA", "PACHUCA REGIONAL", "TULA METROPOLITANA"],
                "14 - VALLE DE MÉXICO": ["CIUDAD DE MÉXICO", "CUERNAVACA"],
                "15 - ESTADO DE MÉXICO": ["METROPOLITANA DEL ESTADO DE MÉXICO (MEM)", "NORESTE DEL VALLE DE MÉXICO (NOVA)", "HUIXQUILUCAN", "ZONA ESMERALDA", "TOLUCA METROPOLITANA", "VALLE DE BRAVO", "VALLE DE ANÁHUAC", "IXTAPAN DE LA SAL", "ATLACOMULCO DE FABELA"],
                "16 - ISTMO": ["COATZACOALCOS - MINATITLÁN", "OAXACA DE JUÁREZ", "VERACRUZ", "CORREDOR PACÍFICO SUR"],
                "17 - CHIAPAS": ["SAN CRISTÓBAL DE LAS CASAS", "TUXTLA GUTIÉRREZ", "TAPACHULA"],
                "18 - SURESTE": ["CAMPECHE", "CARMELITA", "VILLAHERMOSA"],
                "19 - GUERRERO": ["ACAPULCO", "CHILPANCINGO", "IXTAPA ZIHUATANEJO"],
                "20 - PENÍNSULA": ["CANCÚN", "CARIBE MAYA - CHETUMAL", "COZUMEL", "MÉRIDA", "PLAYA DEL CARMEN", "PUERTO MORELOS", "TULUM", "BACALAR"]
            }
            regiones = list(secciones_ampi.keys())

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

            # Listas para los combos de fecha
            dias_vals = [f"{d:02d}" for d in range(1, 32)]
            meses_vals = [f"{m:02d}" for m in range(1, 13)]
            año_actual = datetime.now().year
            años_vals = [str(a) for a in range(año_actual, 1929, -1)]

            for i, (key, label_text) in enumerate(fields):
                lbl = tk.Label(form, text=label_text, font=('Segoe UI', 10), bg=COLORS['background'])
                lbl.grid(row=i, column=0, sticky='w', padx=15, pady=3)
                labels[key] = lbl

                if key == 'fecha_nacimiento':
                    fecha_frame = tk.Frame(form, bg=COLORS['background'])
                    fecha_frame.grid(row=i, column=1, sticky='w', padx=15, pady=3)

                    self.combo_dia = ttk.Combobox(fecha_frame, values=dias_vals, state='readonly', width=5)
                    self.combo_dia.set('Día')
                    self.combo_dia.pack(side='left', padx=(0, 4))

                    self.combo_mes = ttk.Combobox(fecha_frame, values=meses_vals, state='readonly', width=5)
                    self.combo_mes.set('Mes')
                    self.combo_mes.pack(side='left', padx=(0, 4))

                    self.combo_año = ttk.Combobox(fecha_frame, values=años_vals, state='readonly', width=7)
                    self.combo_año.set('Año')
                    self.combo_año.pack(side='left')

                    widget = fecha_frame

                elif key == 'edad':
                    widget = ttk.Entry(form, width=40, font=('Segoe UI', 10), state='readonly')
                    widget.grid(row=i, column=1, padx=15, pady=3)

                elif key == 'grado_estudios':
                    opciones_exp = [
                        'Sin experiencia',
                        'Principiante 1-5 años',
                        'Intermedio 5-10 años',
                        'Avanzado +10 años'
                    ]
                    widget = ttk.Combobox(form, values=opciones_exp, state='readonly', width=38)
                    widget.set('Sin experiencia')
                    widget.grid(row=i, column=1, padx=15, pady=3)


                elif key == 'tipo_prospecto':
                    # 🔥 Exactamente tus 4 opciones
                    widget = ttk.Combobox(form, values=['Afiliado', 'Asociado', 'No Asociado', 'CCIE'],
                                          state='readonly', width=38)
                    widget.set('No Asociado')  # Por defecto
                    widget.grid(row=i, column=1, padx=15, pady=3)

                elif key == 'numero_seccion':
                    widget = ttk.Combobox(form, values=regiones, state='readonly', width=38)
                    widget.grid(row=i, column=1, padx=15, pady=3)

                elif key == 'nombre_seccion':
                    widget = ttk.Combobox(form, state='readonly', width=38)
                    widget.grid(row=i, column=1, padx=15, pady=3)


                elif key == 'vendedor_id':
                    widget = ttk.Combobox(form, values=[f"{u['id']} - {u['nombre']}" for u in vendedores], width=38)
                    widget.grid(row=i, column=1, padx=15, pady=3)
                    if self.auth.is_advisor():
                        usuario_actual = self.auth.get_current_user()
                        widget.set(f"{usuario_actual['id']} - {usuario_actual['nombre']}")
                        widget.config(state='disabled')
                    else:
                        widget.config(state='readonly')  # Si es admin, solo deja elegir de la lista

                elif key == 'estado':
                    widget = ttk.Combobox(form, values=['Nuevo', 'Contactado', 'En seguimiento', 'Negociación', 'Cerrado'], state='readonly', width=38)
                    widget.set('Nuevo')
                    widget.grid(row=i, column=1, padx=15, pady=3)

                else:
                    widget = ttk.Entry(form, width=40, font=('Segoe UI', 10))
                    widget.grid(row=i, column=1, padx=15, pady=3)

                entries[key] = widget

                if key in ['numero_seccion', 'nombre_seccion']:
                    lbl.grid_remove()
                    widget.grid_remove()

            # --- CÁLCULO DINÁMICO DE LA EDAD ---
            def calcular_edad(event=None):
                dia = self.combo_dia.get()
                mes = self.combo_mes.get()
                año = self.combo_año.get()

                if dia != 'Día' and mes != 'Mes' and año != 'Año':
                    try:
                        f_nac = datetime.strptime(f"{dia}/{mes}/{año}", "%d/%m/%Y")
                        hoy = datetime.now()
                        edad = hoy.year - f_nac.year - ((hoy.month, hoy.day) < (f_nac.month, f_nac.day))
                        if edad >= 0:
                            entries['edad'].config(state='normal')
                            entries['edad'].delete(0, tk.END)
                            entries['edad'].insert(0, str(edad))
                            entries['edad'].config(state='readonly')
                    except ValueError:
                        pass

            self.combo_dia.bind('<<ComboboxSelected>>', calcular_edad)
            self.combo_mes.bind('<<ComboboxSelected>>', calcular_edad)
            self.combo_año.bind('<<ComboboxSelected>>', calcular_edad)

            # --- DINÁMICA DE SECCIONES ---
            def on_tipo_change(event):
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

            def on_region_change(event):
                reg = entries['numero_seccion'].get()
                if reg in secciones_ampi:
                    entidades = secciones_ampi[reg]
                    entries['nombre_seccion']['values'] = entidades
                    entries['nombre_seccion'].set(entidades[0])

            entries['tipo_prospecto'].bind('<<ComboboxSelected>>', on_tipo_change)
            entries['numero_seccion'].bind('<<ComboboxSelected>>', on_region_change)

            # --- GUARDAR PROSPECTO ---
            def save_prospecto():
                try:
                    data = {}
                    for key, widget in entries.items():
                        if key == 'fecha_nacimiento':
                            dia = self.combo_dia.get()
                            mes = self.combo_mes.get()
                            año = self.combo_año.get()
                            if dia != 'Día' and mes != 'Mes' and año != 'Año':
                                data[key] = f"{dia}/{mes}/{año}"
                            else:
                                data[key] = None
                        elif isinstance(widget, ttk.Combobox) or isinstance(widget, ttk.Entry) or isinstance(widget,
                                                                                                             tk.Entry):
                            data[key] = widget.get().strip()
                        else:
                            data[key] = widget.get()

                    if not data['nombre'] or not data['apellido_paterno']:
                        messagebox.showerror("Error", "El nombre y apellido paterno son obligatorios")
                        return

                    if data['tipo_prospecto'] in ('Afiliado', 'Asociado') and (
                            not data['numero_seccion'] or not data['nombre_seccion']):
                        messagebox.showerror(
                            "Error",
                            f"Si el prospecto es {data['tipo_prospecto']}, debe indicar la Región y la Entidad"
                        )
                        return

                    vendedor_id = None
                    if data['vendedor_id']:
                        try:
                            vendedor_id = int(data['vendedor_id'].split(' - ')[0])
                        except:
                            pass

                    self.db.execute_query("""
                                    INSERT INTO prospectos 
                                    (nombre, apellido_paterno, apellido_materno, telefono, correo, direccion, fecha_nacimiento, edad, 
                                     grado_estudios, rfc, vendedor_id, tipo_prospecto, numero_seccion, nombre_seccion, estado)
                                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                """, (
                        data['nombre'], data['apellido_paterno'], data['apellido_materno'], data['telefono'],
                        data['correo'], data['direccion'],
                        data['fecha_nacimiento'], data['edad'] or None, data['grado_estudios'],
                        data['rfc'], vendedor_id, data['tipo_prospecto'], data['numero_seccion'],
                        data['nombre_seccion'],
                        data['estado']
                    ))

                    messagebox.showinfo("✅ Éxito", "Prospecto registrado correctamente")
                    form.destroy()

                    # 🌟 RECARGA INTELIGENTE DEL DASHBOARD (VERSIÓN FORZADA) 🌟
                    if hasattr(self, 'vendedores_tree'):
                        try:
                            self.load_dashboard_data()
                        except:
                            pass
                    if hasattr(self, 'advisor_seguimiento_tree'):
                        try:
                            self.load_advisor_dashboard_data()
                        except:
                            pass

                    if self.auth.is_advisor():
                        try:
                            self.cargar_advisor_prospectos()
                        except:
                            pass
                    else:
                        try:
                            self.load_prospectos()
                        except:
                            pass

                    if hasattr(self, 'clasificaciones_tree'):
                        try:
                            self.load_clasificaciones()
                        except:
                            pass

                except Exception as e:
                    mostrar_error(e)

            btn_frame = ttk.Frame(form)
            btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
            ttk.Button(btn_frame, text="💾 Guardar Prospecto", command=save_prospecto, width=20).pack(side='left', padx=10)
            ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
        except Exception as e:
            mostrar_error(e)

            form.bind('<Return>', lambda event: save_prospecto())

    def edit_prospecto_form(self):
        try:
            # 1. Obtener el prospecto seleccionado
            tree = self.advisor_prospectos_tree if hasattr(self,
                                                           'advisor_prospectos_tree') and self.auth.is_advisor() else self.prospectos_tree
            selected = tree.selection()
            if not selected:
                messagebox.showwarning(title="Advertencia", message="Selecciona un prospecto de la tabla para editar")
                return

            item = tree.item(selected[0])
            prospecto_id = item['values'][0]

            # 2. Traer todos sus datos
            prospecto = self.db.fetch_one_dict("SELECT * FROM prospectos WHERE id = ?", (prospecto_id,))
            if not prospecto:
                messagebox.showerror("Error", "Prospecto no encontrado")
                return

            form = tk.Toplevel(self.main_window)
            form.title(f"Editar Prospecto - {prospecto['nombre']}")

            # Ajustar la altura de la ventana automáticamente: más corta para el asesor
            es_asesor = self.auth.is_advisor()
            form.geometry("570x680")

            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
            form.grab_set()
            form.focus_force()

            vendedores = self.db.fetch_all_dict(
                "SELECT id, nombre FROM usuarios WHERE perfil IN ('asesor', 'directivo', 'administrador')")

            secciones_ampi = {
                "1 - BAJA CALIFORNIA": ["ENSENADA", "MEXICALI", "PLAYAS DEL ROSARITO", "SAN FELIPE BAJA CALIFORNIA",
                                        "TIJUANA", "TECATE", "SAN QUINTÍN"],
                "2 - SONORA CENTRO": ["GUAYMAS - SAN CARLOS", "NOGALES", "HERMOSILLO", "PUERTO PEÑASCO"],
                "3 - CHIHUAHUA": ["CHIHUAHUA", "CD. CUAUHTÉMOC", "CD. JUÁREZ", "HIDALGO DEL PARRAL",
                                  "NOROESTE DE CHIHUAHUA"],
                "4 - NORTE NORESTE": ["MONTERREY", "MATAMOROS", "NUEVO LAREDO", "REYNOSA", "TAMPICO", "CD. VICTORIA"],
                "5 - REGIÓN 5": ["LAGUNA", "MONCLOVA", "SALTILLO", "PIEDRAS NEGRAS", "DURANGO", "GÓMEZ LERDO"],
                "6 - PACÍFICO NORTE": ["LA PAZ, B.C.S.", "LOS CABOS", "CULIACÁN", "LOS MOCHIS", "MAZATLÁN"],
                "7 - CENTRAL": ["AGUASCALIENTES", "SAN LUIS POTOSÍ", "ZACATECAS", "ALTIPLANO POTOSINO"],
                "8 - QUERÉTARO": ["METROPOLITANA DE COLÓN", "QUERÉTARO", "SAN JUAN DEL RÍO", "MUNICIPIOS MÁGICOS"],
                "9 - MICHOACÁN": ["MORELIA", "URUAPAN", "ZAMORA", "LA PIEDAD", "LÁZARO CÁRDENAS"],
                "10 - OCCIDENTE": ["COLIMA", "GUADALAJARA", "MANZANILLO - COSTALEGRE", "PUERTO VALLARTA", "CHAPALA",
                                   "TEPATITLÁN"],
                "11 - NAYARIT": ["TEPIC", "RIVIERA NAYARITA", "COMPOSTELA", "CABO BAHÍA SUR"],
                "12 - GUANAJUATO": ["CELAYA", "GUANAJUATO CAPITAL", "IRAPUATO", "LEÓN", "SAN MIGUEL DE ALLENDE",
                                    "SALAMANCA", "DOLORES HIDALGO"],
                "13 - ORIENTE": ["CIUDAD DE PUEBLA", "CIUDAD DE TLAXCALA", "PACHUCA REGIONAL", "TULA METROPOLITANA"],
                "14 - VALLE DE MÉXICO": ["CIUDAD DE MÉXICO", "CUERNAVACA"],
                "15 - ESTADO DE MÉXICO": ["METROPOLITANA DEL ESTADO DE MÉXICO (MEM)",
                                          "NORESTE DEL VALLE DE MÉXICO (NOVA)", "HUIXQUILUCAN", "ZONA ESMERALDA",
                                          "TOLUCA METROPOLITANA", "VALLE DE BRAVO", "VALLE DE ANÁHUAC",
                                          "IXTAPAN DE LA SAL", "ATLACOMULCO DE FABELA"],
                "16 - ISTMO": ["COATZACOALCOS - MINATITLÁN", "OAXACA DE JUÁREZ", "VERACRUZ", "CORREDOR PACÍFICO SUR"],
                "17 - CHIAPAS": ["SAN CRISTÓBAL DE LAS CASAS", "TUXTLA GUTIÉRREZ", "TAPACHULA"],
                "18 - SURESTE": ["CAMPECHE", "CARMELITA", "VILLAHERMOSA"],
                "19 - GUERRERO": ["ACAPULCO", "CHILPANCINGO", "IXTAPA ZIHUATANEJO"],
                "20 - PENÍNSULA": ["CANCÚN", "CARIBE MAYA - CHETUMAL", "COZUMEL", "MÉRIDA", "PLAYA DEL CARMEN",
                                   "PUERTO MORELOS", "TULUM", "BACALAR"]
            }
            regiones = list(secciones_ampi.keys())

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
            año_actual = datetime.now().year
            años_vals = [str(a) for a in range(año_actual, 1929, -1)]

            for i, (key, label_text) in enumerate(fields):
                lbl = tk.Label(form, text=label_text, font=('Segoe UI', 10), bg=COLORS['background'])
                lbl.grid(row=i, column=0, sticky='w', padx=15, pady=3)
                labels[key] = lbl

                if key == 'fecha_nacimiento':
                    fecha_frame = tk.Frame(form, bg=COLORS['background'])
                    fecha_frame.grid(row=i, column=1, sticky='w', padx=15, pady=3)

                    self.edit_combo_dia = ttk.Combobox(fecha_frame, values=dias_vals, state='readonly', width=5)
                    self.edit_combo_mes = ttk.Combobox(fecha_frame, values=meses_vals, state='readonly', width=5)
                    self.edit_combo_año = ttk.Combobox(fecha_frame, values=años_vals, state='readonly', width=7)

                    f_nac = prospecto.get('fecha_nacimiento', '')
                    if f_nac and '/' in f_nac:
                        try:
                            d, m, a = f_nac.split('/')
                            self.edit_combo_dia.set(d)
                            self.edit_combo_mes.set(m)
                            self.edit_combo_año.set(a)
                        except:
                            self.edit_combo_dia.set('Día')
                            self.edit_combo_mes.set('Mes')
                            self.edit_combo_año.set('Año')
                    else:
                        self.edit_combo_dia.set('Día')
                        self.edit_combo_mes.set('Mes')
                        self.edit_combo_año.set('Año')

                    self.edit_combo_dia.pack(side='left', padx=(0, 4))
                    self.edit_combo_mes.pack(side='left', padx=(0, 4))
                    self.edit_combo_año.pack(side='left')

                    widget = fecha_frame

                elif key == 'edad':
                    widget = ttk.Entry(form, width=40, font=('Segoe UI', 10))
                    widget.insert(0, str(prospecto.get('edad', '') if prospecto.get('edad') is not None else ''))
                    widget.config(state='readonly')
                    widget.grid(row=i, column=1, padx=15, pady=3)

                elif key == 'grado_estudios':
                    opciones_exp = ['Sin experiencia', 'Principiante 1-5 años', 'Intermedio 5-10 años',
                                    'Avanzado +10 años']
                    widget = ttk.Combobox(form, values=opciones_exp, state='readonly', width=38)
                    widget.set(prospecto.get('grado_estudios', '') or 'Sin experiencia')
                    widget.grid(row=i, column=1, padx=15, pady=3)


                elif key == 'tipo_prospecto':
                    # 🔥 Exactamente tus 4 opciones
                    widget = ttk.Combobox(form, values=['Afiliado', 'Asociado', 'No Asociado', 'CCIE'],
                                          state='readonly', width=38)
                    widget.set(prospecto.get('tipo_prospecto', '') or 'No Asociado')
                    widget.grid(row=i, column=1, padx=15, pady=3)

                elif key == 'numero_seccion':
                    widget = ttk.Combobox(form, values=regiones, state='readonly', width=38)
                    if prospecto.get('numero_seccion'):
                        widget.set(prospecto['numero_seccion'])
                    widget.grid(row=i, column=1, padx=15, pady=3)

                elif key == 'nombre_seccion':
                    widget = ttk.Combobox(form, state='readonly', width=38)
                    if prospecto.get('numero_seccion') in secciones_ampi:
                        widget['values'] = secciones_ampi[prospecto['numero_seccion']]
                    if prospecto.get('nombre_seccion'):
                        widget.set(prospecto['nombre_seccion'])
                    widget.grid(row=i, column=1, padx=15, pady=3)


                elif key == 'vendedor_id':
                    widget = ttk.Combobox(form, values=[f"{u['id']} - {u['nombre']}" for u in vendedores], width=38)
                    # Primero ponemos el vendedor que ya traía el prospecto guardado
                    if prospecto.get('vendedor_id'):
                        for v in vendedores:
                            if v['id'] == prospecto['vendedor_id']:
                                widget.set(f"{v['id']} - {v['nombre']}")
                                break
                    widget.grid(row=i, column=1, padx=15, pady=3)

                    # CANDADO DE VENDEDOR
                    if self.auth.is_advisor():
                        widget.config(state='disabled')
                    else:
                        widget.config(state='readonly')

                elif key == 'estado':
                    widget = ttk.Combobox(form,
                                          values=['Nuevo', 'Contactado', 'En seguimiento', 'Negociación', 'Cerrado'],
                                          state='readonly', width=38)
                    widget.set(prospecto.get('estado', '') or 'Nuevo')
                    widget.grid(row=i, column=1, padx=15, pady=3)

                elif key == 'notas':
                    widget = scrolledtext.ScrolledText(form, height=4, width=38, font=('Segoe UI', 10))
                    widget.insert("1.0", str(prospecto.get('notas', '') or ''))
                    widget.grid(row=i, column=1, padx=15, pady=3)

                else:
                    widget = ttk.Entry(form, width=40, font=('Segoe UI', 10))
                    widget.insert(0, str(prospecto.get(key, '') or ''))
                    widget.grid(row=i, column=1, padx=15, pady=3)

                entries[key] = widget

                if key in ['numero_seccion', 'nombre_seccion'] and prospecto.get('tipo_prospecto') not in (
                'Afiliado', 'Asociado'):
                    lbl.grid_remove()
                    widget.grid_remove()

            # --- CÁLCULO DINÁMICO DE LA EDAD ---
            def calcular_edad(event=None):
                dia = self.edit_combo_dia.get()
                mes = self.edit_combo_mes.get()
                año = self.edit_combo_año.get()
                if dia != 'Día' and mes != 'Mes' and año != 'Año':
                    try:
                        f_nac = datetime.strptime(f"{dia}/{mes}/{año}", "%d/%m/%Y")
                        hoy = datetime.now()
                        edad = hoy.year - f_nac.year - ((hoy.month, hoy.day) < (f_nac.month, f_nac.day))
                        if edad >= 0:
                            entries['edad'].config(state='normal')
                            entries['edad'].delete(0, tk.END)
                            entries['edad'].insert(0, str(edad))
                            entries['edad'].config(state='readonly')
                    except ValueError:
                        pass

            self.edit_combo_dia.bind('<<ComboboxSelected>>', calcular_edad)
            self.edit_combo_mes.bind('<<ComboboxSelected>>', calcular_edad)
            self.edit_combo_año.bind('<<ComboboxSelected>>', calcular_edad)

            # --- DINÁMICA DE SECCIONES ---
            def on_tipo_change(event):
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

            def on_region_change(event):
                reg = entries['numero_seccion'].get()
                if reg in secciones_ampi:
                    entidades = secciones_ampi[reg]
                    entries['nombre_seccion']['values'] = entidades
                    entries['nombre_seccion'].set(entidades[0])

            entries['tipo_prospecto'].bind('<<ComboboxSelected>>', on_tipo_change)
            entries['numero_seccion'].bind('<<ComboboxSelected>>', on_region_change)

            # --- ACTUALIZAR PROSPECTO (SQL UPDATE) ---
            def update_action():
                try:
                    data = {}
                    for key, widget in entries.items():
                        if key == 'fecha_nacimiento':
                            dia = self.edit_combo_dia.get()
                            mes = self.edit_combo_mes.get()
                            año = self.edit_combo_año.get()
                            if dia != 'Día' and mes != 'Mes' and año != 'Año':
                                data[key] = f"{dia}/{mes}/{año}"
                            else:
                                data[key] = None
                        elif key == 'notas':
                            data[key] = widget.get("1.0", tk.END).strip()
                        elif isinstance(widget, ttk.Combobox) or isinstance(widget, ttk.Entry) or isinstance(widget,
                                                                                                             tk.Entry):
                            data[key] = widget.get().strip()
                        else:
                            data[key] = widget.get()

                    if not data['nombre'] or not data['apellido_paterno']:
                        messagebox.showerror("Error", "El nombre y apellido paterno son obligatorios")
                        return

                    if data['tipo_prospecto'] in ('Afiliado', 'Asociado') and (
                            not data['numero_seccion'] or not data['nombre_seccion']):
                        messagebox.showerror(
                            "Error",
                            f"Si el prospecto es {data['tipo_prospecto']}, debe indicar la Región y la Entidad"
                        )
                        return

                    vendedor_id = None
                    if data['vendedor_id']:
                        try:
                            vendedor_id = int(data['vendedor_id'].split(' - ')[0])
                        except:
                            pass

                    # Construimos la query dinámicamente
                    query = """
                        UPDATE prospectos SET 
                        nombre=?, apellido_paterno=?, apellido_materno=?, telefono=?, correo=?, direccion=?, 
                        fecha_nacimiento=?, edad=?, grado_estudios=?, rfc=?, vendedor_id=?, 
                        tipo_prospecto=?, numero_seccion=?, nombre_seccion=?, estado=?
                    """
                    params = [
                        data['nombre'], data['apellido_paterno'], data['apellido_materno'], data['telefono'],
                        data['correo'], data['direccion'],
                        data['fecha_nacimiento'], data['edad'] or None, data['grado_estudios'],
                        data['rfc'], vendedor_id, data['tipo_prospecto'], data['numero_seccion'],
                        data['nombre_seccion'],
                        data['estado']
                    ]


                    query += " WHERE id=?"
                    params.append(prospecto_id)

                    self.db.execute_query(query, tuple(params))

                    messagebox.showinfo("✅ Éxito", "Prospecto actualizado correctamente")
                    form.destroy()

                    # RECARGA INTELIGENTE DEL DASHBOARD
                    if hasattr(self, 'vendedores_tree') and self.vendedores_tree.winfo_exists():
                        self.load_dashboard_data()
                    if hasattr(self, 'advisor_seguimiento_tree') and self.advisor_seguimiento_tree.winfo_exists():
                        self.load_advisor_dashboard_data()
                    if hasattr(self, 'advisor_prospectos_tree') and self.auth.is_advisor():
                        self.cargar_advisor_prospectos()
                    else:
                        self.load_prospectos()

                except Exception as e:
                    mostrar_error(e)

            btn_frame = ttk.Frame(form)
            btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
            ttk.Button(btn_frame, text="💾 Actualizar", command=update_action, width=20).pack(side='left', padx=10)
            ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
        except Exception as e:
            mostrar_error(e)

    def delete_prospecto(self):
        try:
            tree = self.advisor_prospectos_tree if self.auth.is_advisor() else self.prospectos_tree
            selected = tree.selection()

            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un prospecto de la tabla para enviar a la papelera")
                return

            item = tree.item(selected[0])
            prospecto_id = item['values'][0]
            nombre_prospecto = f"{item['values'][1]} {item['values'][2]}".strip()

            # 1. Primera advertencia de seguridad
            confirmacion = messagebox.askyesno(
                "⚠️ Enviar a Papelera",
                f"¿Estás seguro de enviar al prospecto '{nombre_prospecto}' a la papelera?\n\n"
                "🔒 IMPORTANTE: Una vez en la papelera, solo el Administrador tendrá acceso para restaurarlo o eliminarlo permanentemente."
            )
            if not confirmacion:
                return

            # 2. Ventana para capturar el motivo obligatorio
            form = tk.Toplevel(self.main_window)
            form.title("Motivo de envío a Papelera")
            form.geometry("460x300")
            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
            form.grab_set()
            form.focus_force()

            tk.Label(
                form, text=f"Prospecto: {nombre_prospecto}",
                font=('Segoe UI', 12, 'bold'), bg=COLORS['background'], fg=COLORS['danger']
            ).pack(pady=(15, 5))

            tk.Label(
                form, text="Escribe el motivo por el cual se envía a la papelera:*",
                font=('Segoe UI', 10, 'bold'), bg=COLORS['background']
            ).pack(anchor='w', padx=25, pady=(5, 5))

            txt_motivo = scrolledtext.ScrolledText(form, height=5, width=48, font=('Segoe UI', 10))
            txt_motivo.pack(padx=25, pady=5)
            txt_motivo.focus()

            def confirmar_papelera():
                motivo = txt_motivo.get("1.0", tk.END).strip()
                if not motivo:
                    messagebox.showerror("Campo obligatorio", "Por favor explica el motivo por el cual envías este prospecto a la papelera.")
                    return

                usuario_actual = self.auth.get_current_user()
                quien_envio = f"{usuario_actual['nombre']} ({usuario_actual['perfil']})"

                datos_actuales = self.db.fetch_one_dict("SELECT estado FROM prospectos WHERE id = ?", (prospecto_id,))
                estado_previo = datos_actuales['estado'] if datos_actuales and datos_actuales.get('estado') != 'Papelera' else 'Nuevo'

                self.db.execute_query("""
                    UPDATE prospectos 
                    SET estado = 'Papelera',
                        estado_anterior = ?,
                        eliminado_por = ?,
                        fecha_papelera = NOW(),
                        motivo_papelera = ?
                    WHERE id = ?
                """, (estado_previo, quien_envio, motivo, prospecto_id))

                messagebox.showinfo("🗑️ Enviado a Papelera", f"El prospecto '{nombre_prospecto}' fue movido a la papelera del Administrador.")
                form.destroy()

                if hasattr(self, 'vendedores_tree'):
                    try: self.load_dashboard_data()
                    except: pass
                if hasattr(self, 'advisor_seguimiento_tree'):
                    try: self.load_advisor_dashboard_data()
                    except: pass
                if hasattr(self, 'clasificaciones_tree'):
                    try: self.load_clasificaciones()
                    except: pass
                if hasattr(self, 'papelera_tree'):
                    try: self.load_papelera()
                    except: pass

                if self.auth.is_advisor():
                    try: self.cargar_advisor_prospectos()
                    except: pass
                else:
                    try: self.load_prospectos()
                    except: pass

            btn_frame = ttk.Frame(form)
            btn_frame.pack(pady=15)
            ttk.Button(btn_frame, text="🗑️ Confirmar envío", command=confirmar_papelera, width=20).pack(side='left', padx=10)
            ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)

        except Exception as e:
            mostrar_error(e)

    def update_prospecto_form(self):
        try:
            tree = self.advisor_prospectos_tree if self.auth.is_advisor() else self.prospectos_tree
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un prospecto")
                return

            item = tree.item(selected[0])
            prospecto_id = item['values'][0]

            prospecto = self.db.fetch_one_dict("SELECT * FROM prospectos WHERE id = ?", (prospecto_id,))
            if not prospecto:
                return

            form = tk.Toplevel(self.main_window)
            form.title("Actualizar Prospecto")
            # Hicimos la ventana más chaparrita porque quitamos un campo
            form.geometry("400x200")
            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
            form.grab_set()
            form.focus_force()

            tk.Label(form, text="Estado actual:", font=('Segoe UI', 10), bg=COLORS['background']).grid(row=0, column=0,
                                                                                                       padx=15, pady=15,
                                                                                                       sticky='w')
            tk.Label(form, text=prospecto['estado'], font=("Segoe UI", 12, "bold"), bg=COLORS['background'],
                     fg=COLORS['primary']).grid(row=0, column=1, padx=15, pady=15, sticky='w')

            tk.Label(form, text="Nuevo Estado:", font=('Segoe UI', 10), bg=COLORS['background']).grid(row=1, column=0,
                                                                                                      padx=15, pady=15,
                                                                                                      sticky='w')
            estado_combo = ttk.Combobox(form,
                                        values=['Nuevo', 'Contactado', 'En seguimiento', 'Negociación', 'Cerrado'],
                                        state='readonly', width=25)
            estado_combo.set(prospecto['estado'])
            estado_combo.grid(row=1, column=1, padx=15, pady=15)

            # Ya no hay caja de texto para 'Siguiente Acción'

            def update():
                try:
                    # SQL simplificado: ahora SOLO actualiza el estado
                    self.db.execute_query("UPDATE prospectos SET estado=? WHERE id=?",
                                          (estado_combo.get(), prospecto_id))
                    messagebox.showinfo("✅ Éxito", "Estado actualizado correctamente")
                    form.destroy()

                    if hasattr(self, 'clasificaciones_tree') and self.clasificaciones_tree.winfo_exists():
                        self.load_clasificaciones()
                    if self.auth.is_advisor():
                        self.cargar_advisor_prospectos()
                    else:
                        self.load_prospectos()
                except Exception as e:
                    mostrar_error(e)

            btn_frame = ttk.Frame(form)
            btn_frame.grid(row=2, column=0, columnspan=2, pady=15)
            ttk.Button(btn_frame, text="💾 Actualizar", command=update, width=15).pack(side='left', padx=10)
            ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
        except Exception as e:
            mostrar_error(e)

    # ==================== PESTAÑA DE CLIENTES ====================
    def create_clientes_tab(self):
        try:
            main_frame = ttk.Frame(self.tab_clientes)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            # 1. Buscador (Arriba)
            search_frame = ttk.LabelFrame(main_frame, text="Buscar Cliente")
            search_frame.pack(fill='x', pady=(0, 10))

            self.search_entry = ttk.Entry(search_frame, width=50, font=('Segoe UI', 11))
            self.search_entry.pack(side='left', padx=10, pady=8)
            search_btn = ttk.Button(search_frame, text="🔍 Buscar",
                                    command=lambda: self.search_clientes(self.search_entry.get()))
            search_btn.pack(side='left', padx=5, pady=8)
            ttk.Button(search_frame, text="🔄 Limpiar", command=self.load_clientes).pack(side='left', padx=5, pady=8)

            # 2. Botones de Acción
            action_frame = ttk.Frame(main_frame)
            action_frame.pack(fill='x', pady=(0, 10))
            ttk.Button(action_frame, text="✏️ Editar", command=self.edit_cliente).pack(side='left', padx=5)
            ttk.Button(action_frame, text="🗑️ Eliminar", command=self.delete_cliente).pack(side='left', padx=5)

            # 3. Contenedor de la Tabla y Barras de Scroll
            tree_frame = ttk.Frame(main_frame)
            tree_frame.pack(fill='both', expand=True)

            columns = ('N° Alumno', 'Nombre', 'Teléfono', 'Correo', 'Edad', 'Grado', 'Cursos')

            # BARRAS DE DESPLAZAMIENTO (Vertical y Horizontal)
            v_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical')
            v_scrollbar.pack(side='right', fill='y')

            h_scrollbar = ttk.Scrollbar(tree_frame, orient='horizontal')
            h_scrollbar.pack(side='bottom', fill='x')

            self.clientes_tree = ttk.Treeview(
                tree_frame,
                columns=columns,
                show='headings',
                height=18,
                yscrollcommand=v_scrollbar.set,
                xscrollcommand=h_scrollbar.set
            )

            v_scrollbar.config(command=self.clientes_tree.yview)
            h_scrollbar.config(command=self.clientes_tree.xview)

            # Aumentamos agresivamente el ancho de "Cursos" a 800 pixeles
            col_widths = [110, 220, 130, 200, 60, 150, 800]

            for col, width in zip(columns, col_widths):
                self.clientes_tree.heading(col, text=col)
                # El secreto es 'stretch=False', esto evita que se aprieten y fuerza a que salga la barra horizontal
                self.clientes_tree.column(col, width=width, minwidth=100, stretch=False)

            self.clientes_tree.pack(side='left', fill='both', expand=True)

            self.load_clientes()
        except Exception as e:
            mostrar_error(e)

    def load_clientes(self):
        try:
            for item in self.clientes_tree.get_children():
                self.clientes_tree.delete(item)

            # Consulta actualizada para MySQL: CONCAT en lugar de || y DATE_FORMAT en lugar de strftime
            clientes = self.db.fetch_all_dict("""
                SELECT c.id, c.numero_alumno, c.nombre, c.telefono, c.correo, c.edad, c.grado_estudios,
                       GROUP_CONCAT(CONCAT(cur.nombre, ' [', DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i'), ']') SEPARATOR '  |  ') as cursos
                FROM clientes c
                LEFT JOIN ventas v ON c.id = v.cliente_id
                LEFT JOIN cursos cur ON v.curso_id = cur.id
                GROUP BY c.id
                ORDER BY c.numero_alumno
            """)

            for cliente in clientes:
                self.clientes_tree.insert('', 'end', values=(
                    cliente['numero_alumno'],
                    cliente['nombre'],
                    cliente['telefono'] or '',
                    cliente['correo'] or '',
                    cliente['edad'] or '',
                    cliente['grado_estudios'] or '',
                    cliente['cursos'] or ''
                ))
        except Exception as e:
            mostrar_error(e)

            for cliente in clientes:
                self.clientes_tree.insert('', 'end', values=(
                    cliente['numero_alumno'],
                    cliente['nombre'],
                    cliente['telefono'] or '',
                    cliente['correo'] or '',
                    cliente['edad'] or '',
                    cliente['grado_estudios'] or '',
                    cliente['cursos'] or ''
                ))
        except Exception as e:
            mostrar_error(e)

    def search_clientes(self, term):
        try:
            if not term.strip():
                self.load_clientes()
                return

            for item in self.clientes_tree.get_children():
                self.clientes_tree.delete(item)

            # Misma consulta actualizada para el buscador en MySQL
            clientes = self.db.fetch_all_dict("""
                SELECT c.id, c.numero_alumno, c.nombre, c.telefono, c.correo, c.edad, c.grado_estudios,
                       GROUP_CONCAT(CONCAT(cur.nombre, ' [', DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i'), ']') SEPARATOR '  |  ') as cursos
                FROM clientes c
                LEFT JOIN ventas v ON c.id = v.cliente_id
                LEFT JOIN cursos cur ON v.curso_id = cur.id
                WHERE c.nombre LIKE ? OR c.correo LIKE ? OR c.numero_alumno LIKE ?
                GROUP BY c.id
            """, (f'%{term}%', f'%{term}%', f'%{term}%'))

            for cliente in clientes:
                self.clientes_tree.insert('', 'end', values=(
                    cliente['numero_alumno'],
                    cliente['nombre'],
                    cliente['telefono'] or '',
                    cliente['correo'] or '',
                    cliente['edad'] or '',
                    cliente['grado_estudios'] or '',
                    cliente['cursos'] or ''
                ))
        except Exception as e:
            mostrar_error(e)

    def edit_cliente(self):
        try:
            selected = self.clientes_tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un cliente para editar")
                return

            item = self.clientes_tree.item(selected[0])
            numero_alumno = item['values'][0]

            cliente = self.db.fetch_one_dict("SELECT * FROM clientes WHERE numero_alumno = ?", (numero_alumno,))
            if not cliente:
                messagebox.showerror("Error", "Cliente no encontrado")
                return

            form = tk.Toplevel(self.main_window)
            form.title(f"Editar Cliente - {cliente['nombre']}")
            form.geometry("550x600")
            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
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
                tk.Label(form, text=label_text, font=('Segoe UI', 10), bg=COLORS['background']).grid(row=i, column=0,
                                                                                                     sticky='w',
                                                                                                     padx=15, pady=5)

                if key == 'grado_estudios':
                    widget = ttk.Combobox(form,
                                          values=['Primaria', 'Secundaria', 'Preparatoria', 'Licenciatura', 'Maestría',
                                                  'Doctorado', 'Otro'], state='readonly', width=38)
                    widget.set(cliente[key] or 'Selecciona')
                else:
                    widget = ttk.Entry(form, width=40, font=('Segoe UI', 10))
                    widget.insert(0, str(cliente[key] or ''))

                widget.grid(row=i, column=1, padx=15, pady=5)
                entries[key] = widget

            tk.Label(form, text="N° Alumno:", font=('Segoe UI', 10), bg=COLORS['background']).grid(row=len(fields),
                                                                                                   column=0, sticky='w',
                                                                                                   padx=15, pady=5)
            tk.Label(form, text=cliente['numero_alumno'], font=('Segoe UI', 10, 'bold'), bg=COLORS['background'],
                     fg=COLORS['primary']).grid(row=len(fields), column=1, sticky='w', padx=15, pady=5)

            def update_cliente():
                try:
                    data = {}
                    for key, widget in entries.items():
                        if isinstance(widget, ttk.Entry):
                            data[key] = widget.get().strip()
                        else:
                            data[key] = widget.get()

                    if not data['nombre']:
                        messagebox.showerror("Error", "El nombre es obligatorio")
                        return

                    query = """
                        UPDATE clientes SET 
                        nombre=?, telefono=?, correo=?, direccion=?, 
                        fecha_nacimiento=?, edad=?, grado_estudios=?, rfc=?
                        WHERE numero_alumno=?
                    """
                    self.db.execute_query(query, (
                        data['nombre'], data['telefono'], data['correo'],
                        data['direccion'], data['fecha_nacimiento'], data['edad'],
                        data['grado_estudios'], data['rfc'], numero_alumno
                    ))

                    messagebox.showinfo("✅ Éxito", "Cliente actualizado correctamente")
                    form.destroy()
                    self.load_clientes()
                except Exception as e:
                    mostrar_error(e)

            form.bind('<Return>', lambda event: update_cliente())

            btn_frame = ttk.Frame(form)
            btn_frame.grid(row=len(fields) + 1, column=0, columnspan=2, pady=20)
            ttk.Button(btn_frame, text="💾 Actualizar", command=update_cliente, width=15).pack(side='left', padx=10)
            ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
        except Exception as e:
            mostrar_error(e)

    def delete_cliente(self):
        try:
            selected = self.clientes_tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un cliente para eliminar")
                return

            item = self.clientes_tree.item(selected[0])
            numero_alumno = item['values'][0]
            nombre = item['values'][1]

            # Avisamos que se va a borrar todo su historial
            if messagebox.askyesno("Confirmar",
                                   f"¿Eliminar al cliente '{nombre}'?\n\nADVERTENCIA: Esto también eliminará permanentemente todo su historial de ventas y cursos."):

                # 1. Buscamos el ID interno del cliente en la base de datos
                cliente = self.db.fetch_one_dict("SELECT id FROM clientes WHERE numero_alumno = ?", (numero_alumno,))
                if not cliente:
                    return
                cliente_id = cliente['id']

                # 2. Eliminamos a las ventas y cursos para que MySQL no se queje
                self.db.execute_query("DELETE FROM cursos_tomados WHERE cliente_id = ?", (cliente_id,))
                self.db.execute_query("DELETE FROM ventas WHERE cliente_id = ?", (cliente_id,))

                # 3. Eliminamos al el cliente
                self.db.execute_query("DELETE FROM clientes WHERE id = ?", (cliente_id,))

                messagebox.showinfo("✅ Éxito", "Cliente y su historial eliminados correctamente.")
                self.load_clientes()

                # FORZAR RECARGA DE DASHBOARDS (Porque borramos ventas)
                if hasattr(self, 'vendedores_tree'):
                    try:
                        self.load_dashboard_data()
                    except:
                        pass
                if hasattr(self, 'advisor_seguimiento_tree'):
                    try:
                        self.load_advisor_dashboard_data()
                    except:
                        pass
        except Exception as e:
            mostrar_error(e)

    # ==================== PESTAÑA DE VENTAS ====================
    def create_ventas_tab(self):
        try:
            main_frame = ttk.Frame(self.tab_ventas)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            action_frame = ttk.Frame(main_frame)
            action_frame.pack(fill='x', pady=(0, 10))
            ttk.Button(action_frame, text="➕ Nueva Venta", command=self.create_venta_form).pack(side='left',padx=5)
            ttk.Button(action_frame, text="📊 Exportar Ventas (Excel)", command=self.exportar_ventas_csv).pack(side='right', padx=5)

            # 🔥 SE AGREGÓ LA COLUMNA 'DESCUENTO'
            columns = ('ID', 'N° Alumno', 'Cliente', 'Curso', 'Vendedor', 'Fecha', 'Descuento', 'Monto')
            self.ventas_tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=18)

            col_widths = [40, 110, 180, 220, 120, 130, 100, 100]
            for col, width in zip(columns, col_widths):
                self.ventas_tree.heading(col, text=col)
                self.ventas_tree.column(col, width=width, minwidth=50)

            scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=self.ventas_tree.yview)
            self.ventas_tree.configure(yscrollcommand=scrollbar.set)

            self.ventas_tree.pack(side='left', fill='both', expand=True)
            scrollbar.pack(side='right', fill='y')

            self.load_ventas()
        except Exception as e:
            mostrar_error(e)

    def load_ventas(self):
        try:
            for item in self.ventas_tree.get_children():
                self.ventas_tree.delete(item)

            # Magia por si abren la tabla antes de hacer su primera venta con descuento
            try:
                self.db.execute_query("ALTER TABLE ventas ADD COLUMN descuento VARCHAR(50) DEFAULT 'Sin descuento'")
            except:
                pass

            ventas = self.db.fetch_all_dict("""
                SELECT v.id, c.numero_alumno, c.nombre as cliente, cur.nombre as curso, u.nombre as vendedor,
                       v.fecha_venta, v.descuento, v.monto
                FROM ventas v
                JOIN clientes c ON v.cliente_id = c.id
                JOIN cursos cur ON v.curso_id = cur.id
                JOIN usuarios u ON v.vendedor_id = u.id
                ORDER BY v.fecha_venta DESC
            """)

            for venta in ventas:
                self.ventas_tree.insert('', 'end', values=(
                    venta['id'],
                    venta['numero_alumno'],
                    venta['cliente'],
                    venta['curso'],
                    venta['vendedor'],
                    venta['fecha_venta'],
                    venta.get('descuento', 'Sin descuento'), # 🔥 NUEVO DATO
                    f"${venta['monto']:.2f}" if venta['monto'] else ''
                ))
        except Exception as e:
            mostrar_error(e)

    def create_venta_form(self):
        try:
            form = tk.Toplevel(self.main_window)
            form.title("Nueva Venta")
            form.geometry("520x450")
            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
            form.grab_set()
            form.focus_force()

            usuario_actual = self.auth.get_current_user()

            clientes = self.db.fetch_all_dict("SELECT id, numero_alumno, nombre, tipo_cliente, prospecto_id FROM clientes")
            cursos = self.db.fetch_all_dict("SELECT id, nombre, costo_afiliado, costo_asociado, costo_no_asociado, costo_ccie FROM cursos")
            vendedores = self.db.fetch_all_dict("SELECT id, nombre FROM usuarios WHERE perfil IN ('asesor', 'directivo', 'administrador')")

            sep = " - "
            lista_cursos = [f"{c['id']}{sep}{c['nombre']}" for c in cursos]
            lista_clientes = [f"{c['id']}{sep}{c['numero_alumno']}{sep}{c['nombre']}" for c in clientes]
            lista_vendedores = [f"{u['id']}{sep}{u['nombre']}" for u in vendedores]

            clientes_preseleccionados = []
            numeros_alumnos_seleccionados = set()

            try:
                current_tab = self.notebook.tab(self.notebook.select(), "text")
                if "Ventas" in current_tab and hasattr(self, 'ventas_tree'):
                    for sel in self.ventas_tree.selection():
                        numeros_alumnos_seleccionados.add(self.ventas_tree.item(sel)['values'][1])
                elif "Clientes" in current_tab:
                    tree = self.advisor_clientes_tree if self.auth.is_advisor() else self.clientes_tree
                    if tree:
                        for sel in tree.selection():
                            numeros_alumnos_seleccionados.add(tree.item(sel)['values'][0])
            except:
                pass

            for num_alumno in numeros_alumnos_seleccionados:
                for c in clientes:
                    if c['numero_alumno'] == num_alumno:
                        clientes_preseleccionados.append(c)
                        break

            tk.Label(form, text="Cliente(s):", font=('Segoe UI', 10), bg=COLORS['background']).grid(row=0, column=0, padx=15, pady=8, sticky='w')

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

            tk.Label(form, text="Tipo de cliente:", font=('Segoe UI', 10), bg=COLORS['background']).grid(row=1, column=0, padx=15, pady=4, sticky='w')
            lbl_tipo_cliente = tk.Label(form, text="---", font=('Segoe UI', 10, 'bold'), bg=COLORS['background'], fg=COLORS['primary'])
            lbl_tipo_cliente.grid(row=1, column=1, padx=15, pady=4, sticky='w')

            tk.Label(form, text="Curso:", font=('Segoe UI', 10), bg=COLORS['background']).grid(row=2, column=0, padx=15, pady=8, sticky='w')
            curso_combo = ttk.Combobox(form, values=lista_cursos, width=45, state='readonly')
            curso_combo.grid(row=2, column=1, padx=15, pady=8)

            tk.Label(form, text="Vendedor:", font=('Segoe UI', 10), bg=COLORS['background']).grid(row=3, column=0, padx=15, pady=8, sticky='w')
            vendedor_combo = ttk.Combobox(form, values=lista_vendedores, width=45, state='readonly')
            vendedor_combo.grid(row=3, column=1, padx=15, pady=8)

            if usuario_actual['perfil'] == 'asesor':
                vendedor_combo.set(f"{usuario_actual['id']}{sep}{usuario_actual['nombre']}")
                vendedor_combo.config(state='disabled')

            tk.Label(form, text="Descuento extra:", font=('Segoe UI', 10), bg=COLORS['background']).grid(row=4, column=0, padx=15, pady=8, sticky='w')
            descuento_combo = ttk.Combobox(form, values=['Sin descuento', '10%', '15%', '20%', '25%', '30%', '50%', '100%'], width=45)
            descuento_combo.set('Sin descuento')
            descuento_combo.grid(row=4, column=1, padx=15, pady=8)

            tk.Label(form, text="Monto Final:", font=('Segoe UI', 10, 'bold'), bg=COLORS['background']).grid(row=5, column=0, padx=15, pady=8, sticky='w')
            monto_entry = ttk.Entry(form, width=25, font=('Segoe UI', 10, 'bold'))
            monto_entry.grid(row=5, column=1, padx=15, pady=8, sticky='w')
            monto_entry.insert(0, "0.00")
            monto_entry.config(state='readonly')

            def obtener_tipo_real_cliente(c_id):
                """Devuelve (tipo_base_para_precio, texto_para_mostrar_en_pantalla)"""
                cli = self.db.fetch_one_dict(
                    "SELECT nombre, tipo_cliente, prospecto_id, numero_seccion, nombre_seccion FROM clientes WHERE id = ?",
                    (c_id,)
                )
                if not cli:
                    return 'No Asociado', 'No Asociado'

                tipo = (cli.get('tipo_cliente') or '').strip()
                num_sec = (cli.get('numero_seccion') or '').strip()
                nom_sec = (cli.get('nombre_seccion') or '').strip()

                # Si falta el tipo o los datos de sección en Afiliado/Asociado, los rescatamos de prospectos
                if not tipo or tipo == 'No Asociado' or (tipo in ('Afiliado', 'Asociado') and not num_sec):
                    p = None
                    if cli.get('prospecto_id'):
                        p = self.db.fetch_one_dict(
                            "SELECT tipo_prospecto, numero_seccion, nombre_seccion FROM prospectos WHERE id = ?",
                            (cli['prospecto_id'],)
                        )
                    if not p:
                        p = self.db.fetch_one_dict(
                            "SELECT tipo_prospecto, numero_seccion, nombre_seccion FROM prospectos WHERE ? LIKE CONCAT(nombre, '%') ORDER BY id DESC LIMIT 1",
                            (cli['nombre'],)
                        )
                    if p:
                        if not tipo or tipo == 'No Asociado':
                            tipo = (p.get('tipo_prospecto') or 'No Asociado').strip()
                        if not num_sec:
                            num_sec = (p.get('numero_seccion') or '').strip()
                        if not nom_sec:
                            nom_sec = (p.get('nombre_seccion') or '').strip()

                tipo_base = tipo if tipo in ['Afiliado', 'Asociado', 'No Asociado', 'CCIE'] else 'No Asociado'

                # Si es Afiliado o Asociado, armamos el texto con su Región y Entidad/Sección
                if tipo_base in ('Afiliado', 'Asociado') and (num_sec or nom_sec):
                    region_limpia = num_sec.split(' - ', 1)[-1] if ' - ' in num_sec else num_sec
                    partes = [dato for dato in (region_limpia, nom_sec) if dato]
                    texto_mostrar = f"{tipo_base} ({', '.join(partes)})"
                else:
                    texto_mostrar = tipo_base

                return tipo_base, texto_mostrar

            def obtener_precio_curso_en_vivo(curso_id, tipo_cliente):
                """Lee los 4 precios del curso directo de MySQL al instante"""
                cur = self.db.fetch_one_dict(
                    "SELECT costo_afiliado, costo_asociado, costo_no_asociado, costo_ccie FROM cursos WHERE id = ?",
                    (curso_id,)
                )
                if not cur:
                    return 0.0
                mapa = {
                    'Afiliado': cur.get('costo_afiliado') or 0.0,
                    'Asociado': cur.get('costo_asociado') or 0.0,
                    'No Asociado': cur.get('costo_no_asociado') or 0.0,
                    'CCIE': cur.get('costo_ccie') or 0.0
                }
                return float(mapa.get(tipo_cliente, 0.0))

            def calcular_precio(event=None):
                curso_elegido = curso_combo.get()
                texto_desc = descuento_combo.get().strip().lower()

                # Si seleccionaron a 2 o más clientes en la tabla
                if es_multiple:
                    tipos_lista = []
                    suma_total = 0.0
                    curso_id = int(curso_elegido.split(sep)[0]) if curso_elegido else None

                    for c in clientes_preseleccionados:
                        t_base, _ = obtener_tipo_real_cliente(c['id'])
                        tipos_lista.append(t_base)
                        if curso_id:
                            p_base = obtener_precio_curso_en_vivo(curso_id, t_base)
                            p_fin = p_base
                            if texto_desc and texto_desc != 'sin descuento':
                                num_str = re.sub(r'[^\d.]', '', texto_desc)
                                if num_str:
                                    val = float(num_str)
                                    if '%' in texto_desc:
                                        porcentaje_restante = 100.0 - val
                                        p_fin = (p_base * porcentaje_restante) / 100.0
                                    else:
                                        p_fin = p_base - val if p_base >= val else 0.0
                            if p_fin < 0:
                                p_fin = 0.0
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

                # Si es 1 solo cliente
                cliente_str = cliente_input.get()
                if not cliente_str:
                    return
                c_id = int(cliente_str.split(sep)[0])

                # Obtenemos el tipo base (para el precio) y el texto completo (para la etiqueta verde)
                tipo_del_cliente, texto_etiqueta = obtener_tipo_real_cliente(c_id)
                lbl_tipo_cliente.config(text=texto_etiqueta)

                if not curso_elegido:
                    return
                curso_id = int(curso_elegido.split(sep)[0])

                precio_base = obtener_precio_curso_en_vivo(curso_id, tipo_del_cliente)
                precio_final = precio_base

                if texto_desc and texto_desc != 'sin descuento':
                    try:
                        num_str = re.sub(r'[^\d.]', '', texto_desc)
                        if num_str:
                            valor = float(num_str)
                            if '%' in texto_desc:
                                porcentaje_restante = 100.0 - valor
                                precio_final = (precio_base * porcentaje_restante) / 100.0
                            else:
                                precio_final = precio_base - valor if precio_base >= valor else 0.0
                    except ValueError:
                        pass

                if precio_final < 0:
                    precio_final = 0.0

                monto_entry.config(state='normal')
                monto_entry.delete(0, tk.END)
                monto_entry.insert(0, f"{precio_final:.2f}")
                monto_entry.config(state='readonly')

            curso_combo.bind('<<ComboboxSelected>>', calcular_precio)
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

                    ids_a_procesar = [c['id'] for c in clientes_preseleccionados] if es_multiple else [
                        int(cliente_input.get().split(sep)[0])]
                    total_cobrado = 0.0

                    for c_id in ids_a_procesar:
                        tipo_del_cliente, _ = obtener_tipo_real_cliente(c_id)
                        precio_base = obtener_precio_curso_en_vivo(curso_id, tipo_del_cliente)
                        precio_final = precio_base

                        if descuento_aplicado.lower() != 'sin descuento':
                            num_str = re.sub(r'[^\d.]', '', descuento_aplicado)
                            if num_str:
                                valor = float(num_str)
                                if '%' in descuento_aplicado:
                                    factor = 1.0 - (valor / 100.0)
                                    precio_final = precio_base * factor
                                else:
                                    precio_final = precio_base - valor

                        if precio_final < 0:
                            precio_final = 0.0
                        total_cobrado += precio_final

                        self.db.execute_query("""
                            INSERT INTO ventas (cliente_id, curso_id, vendedor_id, monto, descuento)
                            VALUES (?, ?, ?, ?, ?)
                        """, (c_id, curso_id, vendedor_id, precio_final, descuento_aplicado))

                        self.db.execute_query("INSERT INTO cursos_tomados (cliente_id, curso_id) VALUES (?, ?)",
                                              (c_id, curso_id))

                    messagebox.showinfo("Éxito", f"✅ Venta registrada.\nTotal facturado: ${total_cobrado:.2f}")
                    form.destroy()

                    if hasattr(self, 'ventas_tree'): self.load_ventas()
                    if hasattr(self, 'vendedores_tree'): self.load_dashboard_data()
                    if hasattr(self, 'advisor_seguimiento_tree'): self.load_advisor_dashboard_data()
                    if hasattr(self, 'clientes_tree'): self.load_clientes()
                    if hasattr(self, 'advisor_clientes_tree'): self.cargar_advisor_clientes()

                except Exception as e:
                    mostrar_error(e)

            btn_frame = ttk.Frame(form)
            btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
            ttk.Button(btn_frame, text="💾 Registrar Venta", command=save_venta, width=20).pack(side='left', padx=10)
            ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
        except Exception as e:
            mostrar_error(e)

    # ==================== PESTAÑA DE CURSOS ====================
    def create_cursos_tab(self):
        try:
            main_frame = ttk.Frame(self.tab_cursos)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            action_frame = ttk.Frame(main_frame)
            action_frame.pack(fill='x', pady=(0, 10))
            ttk.Button(action_frame, text="➕ Nuevo Curso", command=self.create_curso_form).pack(side='left', padx=5)
            ttk.Button(action_frame, text="✏️ Editar Curso", command=self.edit_curso).pack(side='left', padx=5)
            ttk.Button(action_frame, text="🗑️ Eliminar Curso", command=self.delete_curso).pack(side='left', padx=5)

            # Actualizamos las columnas de la tabla para mostrar los 4 precios
            columns = ('ID', 'Nombre', 'Tipo', 'C. Afiliado', 'C. Asociado', 'C. No Asociado', 'C. CCIE', 'Duración', 'CONOCER')
            self.cursos_tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=18)

            col_widths = [40, 250, 100, 90, 90, 100, 80, 100, 80]
            for col, width in zip(columns, col_widths):
                self.cursos_tree.heading(col, text=col)
                self.cursos_tree.column(col, width=width, minwidth=50)

            scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=self.cursos_tree.yview)
            self.cursos_tree.configure(yscrollcommand=scrollbar.set)

            self.cursos_tree.pack(side='left', fill='both', expand=True)
            scrollbar.pack(side='right', fill='y')

            self.load_cursos()
        except Exception as e:
            mostrar_error(e)

    def load_cursos(self):
        try:
            for item in self.cursos_tree.get_children():
                self.cursos_tree.delete(item)

            cursos = self.db.fetch_all_dict("SELECT * FROM cursos ORDER BY nombre")
            for curso in cursos:
                self.cursos_tree.insert('', 'end', values=(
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

    def create_curso_form(self):
        try:
            form = tk.Toplevel(self.main_window)
            form.title("Nuevo Curso")
            form.geometry("600x550")
            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
            form.grab_set()
            form.focus_force()

            fields = [
                ('nombre', "Nombre del Curso:*", tk.Entry),
                ('descripcion', "Descripción:", tk.Entry),
                ('tipo', "Tipo:", ttk.Combobox),
                ('costo_afiliado', "Costo Afiliado ($):", tk.Entry),
                ('costo_asociado', "Costo Asociado ($):", tk.Entry),
                ('costo_no_asociado', "Costo No Asociado ($):", tk.Entry),
                ('costo_ccie', "Costo CCIE ($):", tk.Entry),
                ('duracion', "Duración:", tk.Entry),
                ('certificacion_conocer', "Certificación CONOCER:", ttk.Combobox)
            ]

            entries = {}

            for i, (key, label_text, widget_class) in enumerate(fields):
                tk.Label(form, text=label_text, font=('Segoe UI', 10), bg=COLORS['background']).grid(row=i, column=0, sticky='w', padx=15, pady=5)

                if key == 'tipo':
                    widget = ttk.Combobox(form, values=['Curso', 'Diplomado', 'Taller', 'Certificación', 'Seminario'], state='readonly', width=38)
                    widget.set('Curso')
                elif key == 'certificacion_conocer':
                    widget = ttk.Combobox(form, values=['Sí', 'No'], state='readonly', width=38)
                    widget.set('No')
                else:
                    widget = ttk.Entry(form, width=40, font=('Segoe UI', 10))

                widget.grid(row=i, column=1, padx=15, pady=5)
                entries[key] = widget

            def save_curso():
                try:
                    data = {}
                    for key, widget in entries.items():
                        if isinstance(widget, ttk.Entry): data[key] = widget.get().strip()
                        else: data[key] = widget.get()

                    if not data['nombre']:
                        messagebox.showerror("Error", "El nombre es obligatorio")
                        return

                    # Procesar los 4 costos
                    costos = {}
                    for c_key in ['costo_afiliado', 'costo_asociado', 'costo_no_asociado', 'costo_ccie']:
                        try: costos[c_key] = float(data[c_key].replace('$', '').replace(',', '')) if data[c_key] else 0.0
                        except: costos[c_key] = 0.0

                    certificacion = 1 if data['certificacion_conocer'] == 'Sí' else 0

                    self.db.execute_query("""
                        INSERT INTO cursos (nombre, descripcion, tipo, costo_afiliado, costo_asociado, costo_no_asociado, costo_ccie, duracion, certificacion_conocer)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (data['nombre'], data['descripcion'], data['tipo'], costos['costo_afiliado'], costos['costo_asociado'], costos['costo_no_asociado'], costos['costo_ccie'], data['duracion'], certificacion))

                    messagebox.showinfo("✅ Éxito", "Curso registrado correctamente")
                    form.destroy()
                    self.load_cursos()
                except Exception as e:
                    mostrar_error(e)

            btn_frame = ttk.Frame(form)
            btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
            ttk.Button(btn_frame, text="💾 Guardar", command=save_curso, width=15).pack(side='left', padx=10)
            ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
        except Exception as e:
            mostrar_error(e)

    def edit_curso(self):
        try:
            selected = self.cursos_tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un curso")
                return

            item = self.cursos_tree.item(selected[0])
            curso_id = item['values'][0]

            curso = self.db.fetch_one_dict("SELECT * FROM cursos WHERE id = ?", (curso_id,))
            if not curso:
                messagebox.showerror("Error", "Curso no encontrado")
                return

            form = tk.Toplevel(self.main_window)
            form.title(f"Editar Curso - {curso['nombre']}")
            form.geometry("600x550")
            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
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
            tipos = ['Curso', 'Diplomado', 'Taller', 'Certificación', 'Seminario']

            for i, (key, label_text) in enumerate(fields):
                tk.Label(form, text=label_text, font=('Segoe UI', 10), bg=COLORS['background']).grid(row=i, column=0, sticky='w', padx=15, pady=5)

                if key == 'tipo':
                    widget = ttk.Combobox(form, values=tipos, state='readonly', width=38)
                    widget.set(curso[key] or 'Curso')
                elif key == 'certificacion_conocer':
                    widget = ttk.Combobox(form, values=['Sí', 'No'], state='readonly', width=38)
                    widget.set('Sí' if curso[key] else 'No')
                else:
                    widget = ttk.Entry(form, width=40, font=('Segoe UI', 10))
                    val = curso.get(key)
                    if val is not None:
                        widget.insert(0, str(val))

                widget.grid(row=i, column=1, padx=15, pady=5)
                entries[key] = widget

            def update_curso():
                try:
                    data = {}
                    for key, widget in entries.items():
                        if isinstance(widget, ttk.Entry): data[key] = widget.get().strip()
                        else: data[key] = widget.get()

                    if not data['nombre']:
                        messagebox.showerror("Error", "El nombre es obligatorio")
                        return

                    costos = {}
                    for c_key in ['costo_afiliado', 'costo_asociado', 'costo_no_asociado', 'costo_ccie']:
                        try: costos[c_key] = float(data[c_key].replace('$', '').replace(',', '')) if data[c_key] else 0.0
                        except: costos[c_key] = 0.0

                    certificacion = 1 if data['certificacion_conocer'] == 'Sí' else 0

                    self.db.execute_query("""
                        UPDATE cursos SET 
                        nombre=?, descripcion=?, tipo=?, costo_afiliado=?, costo_asociado=?, costo_no_asociado=?, costo_ccie=?, duracion=?, certificacion_conocer=?
                        WHERE id=?
                    """, (data['nombre'], data['descripcion'], data['tipo'], costos['costo_afiliado'], costos['costo_asociado'], costos['costo_no_asociado'], costos['costo_ccie'], data['duracion'], certificacion, curso_id))

                    messagebox.showinfo("✅ Éxito", "Curso actualizado correctamente")
                    form.destroy()
                    self.load_cursos()
                except Exception as e:
                    mostrar_error(e)

            btn_frame = ttk.Frame(form)
            btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
            ttk.Button(btn_frame, text="💾 Actualizar", command=update_curso, width=15).pack(side='left', padx=10)
            ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
        except Exception as e:
            mostrar_error(e)

    def delete_curso(self):
        try:
            selected = self.cursos_tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un curso")
                return

            item = self.cursos_tree.item(selected[0])
            curso_id = item['values'][0]
            nombre = item['values'][1]

            if messagebox.askyesno("Confirmar", f"¿Eliminar el curso '{nombre}'?"):
                self.db.execute_query("DELETE FROM cursos WHERE id = ?", (curso_id,))
                messagebox.showinfo("✅ Éxito", "Curso eliminado")
                self.load_cursos()
        except Exception as e:
            mostrar_error(e)

    # ==================== PESTAÑA DE USUARIOS ====================
    def create_usuarios_tab(self):
        try:
            main_frame = ttk.Frame(self.tab_usuarios)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            action_frame = ttk.Frame(main_frame)
            action_frame.pack(fill='x', pady=(0, 10))
            ttk.Button(action_frame, text="➕ Nuevo Usuario", command=self.create_usuario_form).pack(side='left', padx=5)
            ttk.Button(action_frame, text="✏️ Editar Usuario", command=self.edit_usuario).pack(side='left', padx=5)
            ttk.Button(action_frame, text="🗑️ Eliminar Usuario", command=self.delete_usuario).pack(side='left', padx=5)

            columns = ('ID', 'Nombre', 'Email', 'Perfil', 'Fecha Registro')
            self.usuarios_tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=18)

            col_widths = [50, 200, 280, 150, 180]
            for col, width in zip(columns, col_widths):
                self.usuarios_tree.heading(col, text=col)
                self.usuarios_tree.column(col, width=width, minwidth=50)

            scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=self.usuarios_tree.yview)
            self.usuarios_tree.configure(yscrollcommand=scrollbar.set)

            self.usuarios_tree.pack(side='left', fill='both', expand=True)
            scrollbar.pack(side='right', fill='y')

            self.load_usuarios()
        except Exception as e:
            mostrar_error(e)

    def load_usuarios(self):
        try:
            for item in self.usuarios_tree.get_children():
                self.usuarios_tree.delete(item)

            usuarios = self.db.fetch_all_dict("SELECT * FROM usuarios ORDER BY nombre")
            for usuario in usuarios:
                self.usuarios_tree.insert('', 'end', values=(
                    usuario['id'],
                    usuario['nombre'],
                    usuario['email'],
                    usuario['perfil'],
                    usuario['fecha_registro']
                ))
        except Exception as e:
            mostrar_error(e)

    def create_usuario_form(self):
        try:
            form = tk.Toplevel(self.main_window)
            form.title("Nuevo Usuario")
            form.geometry("500x400")
            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
            form.grab_set()
            form.focus_force()

            fields = [
                ('nombre', "Nombre Completo:*", tk.Entry),
                ('email', "Correo Electrónico:*", tk.Entry),
                ('contrasena', "Contraseña:*", tk.Entry),
                ('perfil', "Perfil:", ttk.Combobox)
            ]

            entries = {}

            for i, (key, label_text, widget_class) in enumerate(fields):
                tk.Label(form, text=label_text, font=('Segoe UI', 10), bg=COLORS['background']).grid(row=i, column=0,
                                                                                                     sticky='w',
                                                                                                     padx=15, pady=5)

                if key == 'perfil':
                    widget = ttk.Combobox(form, values=['administrador', 'directivo', 'asesor'], state='readonly',
                                          width=30)
                    widget.set('asesor')
                elif key == 'contrasena':
                    widget = ttk.Entry(form, show="*", width=35, font=('Segoe UI', 10))
                else:
                    widget = ttk.Entry(form, width=35, font=('Segoe UI', 10))

                widget.grid(row=i, column=1, padx=15, pady=5)
                entries[key] = widget

            def save_usuario():
                try:
                    data = {}
                    for key, widget in entries.items():
                        if isinstance(widget, ttk.Entry):
                            data[key] = widget.get().strip()
                        else:
                            data[key] = widget.get()

                    if not data['nombre'] or not data['email'] or not data['contrasena']:
                        messagebox.showerror("Error", "Todos los campos son obligatorios")
                        return

                    if not re.match(r"[^@]+@[^@]+\.[^@]+", data['email']):
                        messagebox.showerror("Error", "Correo electrónico inválido")
                        return

                    self.db.execute_query("""
                        INSERT INTO usuarios (nombre, email, contrasena, perfil)
                        VALUES (?, ?, ?, ?)
                    """, (data['nombre'], data['email'], data['contrasena'], data['perfil']))

                    messagebox.showinfo("✅ Éxito", "Usuario registrado correctamente")
                    form.destroy()
                    self.load_usuarios()
                except Exception as e:
                    mostrar_error(e)

            btn_frame = ttk.Frame(form)
            btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
            ttk.Button(btn_frame, text="💾 Guardar", command=save_usuario, width=15).pack(side='left', padx=10)
            ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
        except Exception as e:
            mostrar_error(e)

    def edit_usuario(self):
        try:
            selected = self.usuarios_tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un usuario")
                return

            item = self.usuarios_tree.item(selected[0])
            usuario_id = item['values'][0]

            usuario = self.db.fetch_one_dict("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))
            if not usuario:
                messagebox.showerror("Error", "Usuario no encontrado")
                return

            if usuario_id == self.auth.get_current_user()['id']:
                messagebox.showwarning("Advertencia", "No puedes editar tu propio usuario")
                return

            form = tk.Toplevel(self.main_window)
            form.title(f"Editar Usuario - {usuario['nombre']}")
            form.geometry("500x400")
            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
            form.grab_set()
            form.focus_force()

            fields = [
                ('nombre', "Nombre Completo:*"),
                ('email', "Correo Electrónico:*"),
                ('contrasena', "Contraseña (dejar vacío para no cambiar):"),
                ('perfil', "Perfil:")
            ]

            entries = {}

            for i, (key, label_text) in enumerate(fields):
                tk.Label(form, text=label_text, font=('Segoe UI', 10), bg=COLORS['background']).grid(row=i, column=0,
                                                                                                     sticky='w',
                                                                                                     padx=15, pady=5)

                if key == 'perfil':
                    widget = ttk.Combobox(form, values=['administrador', 'directivo', 'asesor'], state='readonly',
                                          width=30)
                    widget.set(usuario[key])
                elif key == 'contrasena':
                    widget = ttk.Entry(form, show="*", width=35, font=('Segoe UI', 10))
                    widget.insert(0, '')
                else:
                    widget = ttk.Entry(form, width=35, font=('Segoe UI', 10))
                    widget.insert(0, str(usuario[key] or ''))

                widget.grid(row=i, column=1, padx=15, pady=5)
                entries[key] = widget

            def update_usuario():
                try:
                    data = {}
                    for key, widget in entries.items():
                        if isinstance(widget, ttk.Entry):
                            data[key] = widget.get().strip()
                        else:
                            data[key] = widget.get()

                    if not data['nombre'] or not data['email']:
                        messagebox.showerror("Error", "Nombre y correo son obligatorios")
                        return

                    if not re.match(r"[^@]+@[^@]+\.[^@]+", data['email']):
                        messagebox.showerror("Error", "Correo electrónico inválido")
                        return

                    query = "UPDATE usuarios SET nombre=?, email=?, perfil=?"
                    params = [data['nombre'], data['email'], data['perfil']]

                    if data['contrasena']:
                        query += ", contrasena=?"
                        params.append(data['contrasena'])

                    query += " WHERE id=?"
                    params.append(usuario_id)

                    self.db.execute_query(query, tuple(params))
                    messagebox.showinfo("✅ Éxito", "Usuario actualizado correctamente")
                    form.destroy()
                    self.load_usuarios()
                except Exception as e:
                    mostrar_error(e)

            btn_frame = ttk.Frame(form)
            btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
            ttk.Button(btn_frame, text="💾 Actualizar", command=update_usuario, width=15).pack(side='left', padx=10)
            ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy, width=15).pack(side='left', padx=10)
        except Exception as e:
            mostrar_error(e)

    def delete_usuario(self):
        try:
            selected = self.usuarios_tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un usuario")
                return

            item = self.usuarios_tree.item(selected[0])
            usuario_id = item['values'][0]
            nombre = item['values'][1]

            if usuario_id == self.auth.get_current_user()['id']:
                messagebox.showwarning("Advertencia", "No puedes eliminar tu propio usuario")
                return

            if messagebox.askyesno("Confirmar", f"¿Eliminar al usuario '{nombre}'?"):
                self.db.execute_query("DELETE FROM usuarios WHERE id = ?", (usuario_id,))
                messagebox.showinfo("✅ Éxito", "Usuario eliminado")
                self.load_usuarios()
        except Exception as e:
            mostrar_error(e)

    # ==================== PESTAÑA DE DASHBOARD ====================
    def create_dashboard_tab(self):
        try:
            main_frame = ttk.Frame(self.tab_dashboard)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            # 1. CUADRO DE MÉTRICAS (Guardamos la referencia)
            self.admin_metrics_frame = ttk.LabelFrame(main_frame, text="📊 Métricas Generales")
            self.admin_metrics_frame.pack(fill='x', pady=(0, 10))

            # 2. TABLA DE VENTAS POR VENDEDOR Y METAS
            vendedores_frame = ttk.LabelFrame(main_frame, text="🏆 Ventas por Vendedor")
            vendedores_frame.pack(fill='x', pady=(0, 10))

            if self.auth.is_admin():
                action_frame_dash = ttk.Frame(vendedores_frame)
                action_frame_dash.pack(fill='x', padx=10, pady=5)
                ttk.Button(action_frame_dash, text="🎯 Definir Meta", command=self.set_meta_form).pack(side='right')

            self.vendedores_tree = ttk.Treeview(vendedores_frame, columns=('ID', 'Vendedor', 'Ventas', 'Total', 'Meta', 'Progreso'), show='headings', height=6)
            self.vendedores_tree.heading('ID', text='ID')
            self.vendedores_tree.heading('Vendedor', text='Vendedor')
            self.vendedores_tree.heading('Ventas', text='Número de Ventas')
            self.vendedores_tree.heading('Total', text='Total Vendido')
            self.vendedores_tree.heading('Meta', text='Meta Asignada')
            self.vendedores_tree.heading('Progreso', text='% Progreso')
            self.vendedores_tree.column('ID', width=40)
            self.vendedores_tree.column('Vendedor', width=200)
            self.vendedores_tree.column('Ventas', width=120)
            self.vendedores_tree.column('Total', width=150)
            self.vendedores_tree.column('Meta', width=150)
            self.vendedores_tree.column('Progreso', width=120, anchor='center')
            self.vendedores_tree.pack(fill='x', padx=10, pady=10)

            # 3. TABLA DE ÚLTIMOS PROSPECTOS
            seguimiento_frame = ttk.LabelFrame(main_frame, text="📋 Últimos Prospectos Activos")
            seguimiento_frame.pack(fill='both', expand=True)

            self.seguimiento_tree = ttk.Treeview(seguimiento_frame, columns=('Nombre', 'Estado', 'Vendedor', 'Fecha'), show='headings', height=8)
            self.seguimiento_tree.heading('Nombre', text='Nombre')
            self.seguimiento_tree.heading('Estado', text='Estado')
            self.seguimiento_tree.heading('Vendedor', text='Vendedor')
            self.seguimiento_tree.heading('Fecha', text='Fecha Registro')
            self.seguimiento_tree.column('Nombre', width=220)
            self.seguimiento_tree.column('Estado', width=130)
            self.seguimiento_tree.column('Vendedor', width=150)
            self.seguimiento_tree.column('Fecha', width=150)
            self.seguimiento_tree.pack(fill='both', expand=True, padx=10, pady=10)

            self.load_dashboard_data()
        except Exception as e:
            mostrar_error(e)

    def load_dashboard_data(self):
        try:
            if not hasattr(self, 'admin_metrics_frame') or not self.admin_metrics_frame.winfo_exists():
                return

            # --- 1. REFRESCAR MÉTRICAS DINÁMICAS ---
            for widget in self.admin_metrics_frame.winfo_children():
                widget.destroy()

            # Excluimos los que están en Papelera para no alterar las métricas
            activos = self.db.fetch_one("SELECT COUNT(*) FROM prospectos WHERE estado NOT IN ('Cerrado', 'Papelera')")[0] or 0
            historicos = self.db.fetch_one("SELECT COUNT(*) FROM prospectos WHERE estado != 'Papelera'")[0] or 0
            clientes = self.db.fetch_one("SELECT COUNT(*) FROM clientes")[0] or 0
            ventas = self.db.fetch_one("SELECT COUNT(*) FROM ventas")[0] or 0
            ingresos = self.db.fetch_one("SELECT SUM(monto) FROM ventas")[0] or 0.0

            metrics = [
                ("📋 P. Activos", activos, COLORS['warning']),
                ("🗃️ P. Históricos", historicos, '#757575'),
                ("👤 Clientes", clientes, COLORS['primary']),
                ("💰 Ventas", ventas, COLORS['secondary']),
                ("💵 Ingresos", f"${ingresos:,.2f}", COLORS['success'])
            ]

            for i, (label, value, color) in enumerate(metrics):
                frame = tk.Frame(self.admin_metrics_frame, bg=COLORS['white'], relief='solid', bd=1)
                frame.grid(row=0, column=i, padx=15, pady=15, sticky='nsew')
                tk.Label(frame, text=label, font=("Segoe UI", 12), bg=COLORS['white']).pack(pady=(10, 5))
                tk.Label(frame, text=str(value), font=("Segoe UI", 20, "bold"), bg=COLORS['white'], fg=color).pack(pady=(5, 10))

            # --- 2. REFRESCAR TABLA VENDEDORES ---
            for item in self.vendedores_tree.get_children():
                self.vendedores_tree.delete(item)

            ventas_vendedores = self.db.fetch_all_dict("""
                SELECT u.id, u.nombre as vendedor, u.meta_ventas, COUNT(v.id) as num_ventas, SUM(v.monto) as total
                FROM usuarios u
                LEFT JOIN ventas v ON u.id = v.vendedor_id
                WHERE u.perfil IN ('asesor', 'directivo', 'administrador')
                GROUP BY u.id ORDER BY total DESC
            """)

            for v in ventas_vendedores:
                total = v['total'] if v['total'] else 0.0
                meta = v['meta_ventas'] if v['meta_ventas'] else 0.0
                progreso = "0.0%"
                if meta > 0:
                    progreso = f"{(total / meta) * 100:.1f}%"
                elif total > 0 and meta == 0:
                    progreso = "Sin meta"
                self.vendedores_tree.insert('', 'end', values=(v['id'], v['vendedor'], v['num_ventas'], f"${total:,.2f}", f"${meta:,.2f}", progreso))

            # --- 3. REFRESCAR TABLA PROSPECTOS ---
            for item in self.seguimiento_tree.get_children():
                self.seguimiento_tree.delete(item)

            prospectos = self.db.fetch_all_dict("""
                SELECT p.nombre, p.estado, u.nombre as vendedor, p.fecha_registro
                FROM prospectos p
                LEFT JOIN usuarios u ON p.vendedor_id = u.id
                WHERE p.estado NOT IN ('Cerrado', 'Papelera')
                ORDER BY p.id DESC LIMIT 10
            """)
            for p in prospectos:
                self.seguimiento_tree.insert('', 'end', values=(p['nombre'], p['estado'], p['vendedor'] or 'Sin asignar', p['fecha_registro'] or ''))
        except Exception as e:
            mostrar_error(e)
    # ==================== PESTAÑAS PARA DIRECTIVO Y ASESOR ====================
    def create_executive_tabs(self):
        try:
            self.tab_prospectos = ttk.Frame(self.notebook)
            self.tab_clientes = ttk.Frame(self.notebook)
            self.tab_ventas = ttk.Frame(self.notebook)
            self.tab_dashboard = ttk.Frame(self.notebook)
            self.tab_clasificaciones = ttk.Frame(self.notebook) # NUEVO

            self.notebook.add(self.tab_prospectos, text="📋 Prospectos")
            self.notebook.add(self.tab_clientes, text="👤 Clientes")
            self.notebook.add(self.tab_ventas, text="💰 Ventas")
            self.notebook.add(self.tab_dashboard, text="📊 Dashboard")
            self.notebook.add(self.tab_clasificaciones, text="⭐ Clasificaciones") # NUEVO

            self.create_prospectos_tab()
            self.create_clientes_tab()
            self.create_ventas_tab()
            self.create_dashboard_tab()
            self.create_clasificaciones_tab() # NUEVO
        except Exception as e:
            mostrar_error(e)

    def create_advisor_tabs(self):
        try:
            self.tab_prospectos = ttk.Frame(self.notebook)
            self.tab_clientes = ttk.Frame(self.notebook)
            self.tab_dashboard = ttk.Frame(self.notebook)
            self.tab_clasificaciones = ttk.Frame(self.notebook) # NUEVO

            self.notebook.add(self.tab_prospectos, text="📋 Mis Prospectos")
            self.notebook.add(self.tab_clientes, text="👤 Mis Clientes")
            self.notebook.add(self.tab_dashboard, text="📊 Mi Dashboard")
            self.notebook.add(self.tab_clasificaciones, text="⭐ Clasificaciones") # NUEVO

            self.create_advisor_prospectos_tab()
            self.create_advisor_clientes_tab()
            self.create_advisor_dashboard_tab()
            self.create_clasificaciones_tab() # NUEVO
        except Exception as e:
            mostrar_error(e)

    def create_advisor_prospectos_tab(self):
        try:
            main_frame = ttk.Frame(self.tab_prospectos)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            action_frame = ttk.Frame(main_frame)
            action_frame.pack(fill='x', pady=(0, 10))

            ttk.Button(action_frame, text="➕ Nuevo Prospecto", command=self.create_prospecto_form).pack(side='left',
                                                                                                        padx=5)
            ttk.Button(action_frame, text="📝 Actualizar Estado", command=self.update_prospecto_form).pack(side='left',
                                                                                                          padx=5)
            ttk.Button(action_frame, text="✏️ Editar Prospecto", command=self.edit_prospecto_form).pack(side='left',
                                                                                                        padx=5)
            ttk.Button(action_frame, text="🗑️ Enviar a Papelera", command=self.delete_prospecto).pack(side='left',
                                                                                                        padx=5)
            ttk.Button(action_frame, text="🔄 Convertir a Cliente", command=self.convertir_prospecto_seleccionado).pack(
                side='left', padx=5)
            ttk.Button(action_frame, text="📖 Añadir Seguimiento", command=self.add_seguimiento_form).pack(side='left',
                                                                                                          padx=5)
            ttk.Button(action_frame, text="⭐ Puntuar (Scoring)", command=self.score_prospecto_form).pack(side='left',
                                                                                                         padx=5)
            ttk.Button(action_frame, text="📅 Mis Seguimientos de Hoy", command=self.ver_seguimientos_hoy).pack(
                side='left', padx=5)

            tree_frame = ttk.Frame(main_frame)
            tree_frame.pack(fill='both', expand=True)

            columns = (
                'ID', 'Nombre', 'Ap. Paterno', 'Ap. Materno', 'Edad', 'Teléfono', 'Correo',
                'Tipo / Sección', 'Estado', 'Seguimiento'
            )

            v_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical')
            v_scrollbar.pack(side='right', fill='y')
            h_scrollbar = ttk.Scrollbar(tree_frame, orient='horizontal')
            h_scrollbar.pack(side='bottom', fill='x')

            self.advisor_prospectos_tree = ttk.Treeview(tree_frame, columns=columns, displaycolumns=columns[1:],
                                                        show='headings', height=18,
                                                        yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

            v_scrollbar.config(command=self.advisor_prospectos_tree.yview)
            h_scrollbar.config(command=self.advisor_prospectos_tree.xview)

            # --- AGREGAMOS UN ANCHO DE 120 PARA LA COLUMNA ESTADO ---
            col_widths = [40, 120, 120, 120, 50, 100, 150, 280, 260, 500]

            for col, width in zip(columns, col_widths):
                self.advisor_prospectos_tree.heading(col, text=col)
                if col == 'Edad':
                    self.advisor_prospectos_tree.column(col, width=width, minwidth=40, anchor='center', stretch=False)
                else:
                    self.advisor_prospectos_tree.column(col, width=width, minwidth=100, stretch=False)

            self.advisor_prospectos_tree.pack(side='left', fill='both', expand=True)
            self.cargar_advisor_prospectos()
        except Exception as e:
            mostrar_error(e)

    def cargar_advisor_prospectos(self):
        try:
            vendedor_id = self.auth.get_current_user()['id']
            for item in self.advisor_prospectos_tree.get_children():
                self.advisor_prospectos_tree.delete(item)

            prospectos = self.db.fetch_all_dict("""
                SELECT p.*,
                       DATE_FORMAT(p.fecha_proxima_accion, '%d/%m/%Y - %H:%i h.') as prox_fecha_fmt
                FROM prospectos p 
                WHERE p.vendedor_id = ? AND p.estado NOT IN ('Cerrado', 'Papelera')   
                ORDER BY p.id DESC
            """, (vendedor_id,))

            for p in prospectos:
                tipo = p.get('tipo_prospecto') or 'Sin tipo'
                if tipo in ('Afiliado', 'Asociado') and p.get('numero_seccion') and p.get('nombre_seccion'):
                    tipo_str = f"{tipo} ({p['numero_seccion']} - {p['nombre_seccion']})"
                else:
                    tipo_str = tipo

                estado_base = p.get('estado') or 'Nuevo'
                prox_acc = p.get('proxima_accion')
                prox_fec = p.get('prox_fecha_fmt')
                if prox_acc and prox_fec:
                    estado_mostrar = f"{estado_base} → {prox_acc} ({prox_fec})"
                else:
                    estado_mostrar = estado_base

                bitacora_completa = str(p.get('bitacora') or '').strip()
                if bitacora_completa:
                    lineas = bitacora_completa.split('\n')
                    seguimiento_mostrar = f"({len(lineas)} reg.) Último: {lineas[-1]}"
                else:
                    seguimiento_mostrar = "Sin seguimientos registrados"

                self.advisor_prospectos_tree.insert('', 'end', values=(
                    p['id'],
                    p['nombre'],
                    p['apellido_paterno'],
                    p['apellido_materno'] or '',
                    p['edad'] if p['edad'] is not None else '',
                    p['telefono'] or '',
                    p['correo'] or '',
                    tipo_str,
                    estado_mostrar,
                    seguimiento_mostrar
                ))
        except Exception as e:
            mostrar_error(e)

    def update_advisor_prospecto(self):
        try:
            selected = self.advisor_prospectos_tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un prospecto")
                return
            self.update_prospecto_form()
        except Exception as e:
            mostrar_error(e)

    def convertir_prospecto_asesor(self):
        try:
            selected = self.advisor_prospectos_tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un prospecto")
                return

            item = self.advisor_prospectos_tree.item(selected[0])
            prospecto_id = item['values'][0]

            if messagebox.askyesno("Confirmar", f"¿Convertir a '{item['values'][1]}' en cliente?"):
                if self.convertir_prospecto_a_cliente(prospecto_id):
                    self.load_prospectos()
                    self.load_clientes()
                    self.cargar_advisor_prospectos()
        except Exception as e:
            mostrar_error(e)


    def create_advisor_clientes_tab(self):
        try:
            main_frame = ttk.Frame(self.tab_clientes)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            action_frame = ttk.Frame(main_frame)
            action_frame.pack(fill='x', pady=(0, 10))

            ttk.Button(action_frame, text="💰 Vender Curso", command=self.create_venta_form).pack(side='left', padx=5)
            ttk.Button(action_frame, text="📚 Ver Cursos", command=self.ver_cursos_cliente).pack(side='left', padx=5)
            ttk.Button(action_frame, text="📊 Exportar ventas (Excel)", command=self.exportar_ventas_csv).pack(side='right', padx=5)

            tree_frame = ttk.Frame(main_frame)
            tree_frame.pack(fill='both', expand=True)

            columns = ('N° Alumno', 'Nombre', 'Teléfono', 'Correo', 'Cursos')

            v_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical')
            v_scrollbar.pack(side='right', fill='y')
            h_scrollbar = ttk.Scrollbar(tree_frame, orient='horizontal')
            h_scrollbar.pack(side='bottom', fill='x')

            self.advisor_clientes_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=18,
                                                      yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

            v_scrollbar.config(command=self.advisor_clientes_tree.yview)
            h_scrollbar.config(command=self.advisor_clientes_tree.xview)

            col_widths = [120, 220, 130, 200, 900]

            for col, width in zip(columns, col_widths):
                self.advisor_clientes_tree.heading(col, text=col)
                self.advisor_clientes_tree.column(col, width=width, minwidth=100, stretch=False)

            self.advisor_clientes_tree.pack(side='left', fill='both', expand=True)
            self.cargar_advisor_clientes()
        except Exception as e:
            mostrar_error(e)

    def cargar_advisor_clientes(self):
        try:
            for item in self.advisor_clientes_tree.get_children():
                self.advisor_clientes_tree.delete(item)

            vendedor_id = self.auth.get_current_user()['id']

            try:
                # Plan A: Buscamos si el cliente está registrado a nombre de este asesor
                clientes = self.db.fetch_all_dict("""
                    SELECT c.id, c.numero_alumno, c.nombre, c.telefono, c.correo,
                           GROUP_CONCAT(CONCAT(cur.nombre, ' [', DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i'), ']') SEPARATOR '  |  ') as cursos
                    FROM clientes c
                    LEFT JOIN ventas v ON c.id = v.cliente_id
                    LEFT JOIN cursos cur ON v.curso_id = cur.id
                    WHERE c.vendedor_id = ?
                    GROUP BY c.id
                    ORDER BY c.numero_alumno
                """, (vendedor_id,))
            except:
                # Plan B: Si la tabla clientes no tiene vendedor_id, buscamos a los que este asesor les haya vendido algo
                clientes = self.db.fetch_all_dict("""
                    SELECT c.id, c.numero_alumno, c.nombre, c.telefono, c.correo,
                           GROUP_CONCAT(CONCAT(cur.nombre, ' [', DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i'), ']') SEPARATOR '  |  ') as cursos
                    FROM clientes c
                    LEFT JOIN ventas v ON c.id = v.cliente_id
                    LEFT JOIN cursos cur ON v.curso_id = cur.id
                    WHERE v.vendedor_id = ?
                    GROUP BY c.id
                    ORDER BY c.numero_alumno
                """, (vendedor_id,))

            for cliente in clientes:
                # --- LÓGICA DEL RESUMEN DE CURSOS ---
                cursos_completos = str(cliente['cursos'] or '').strip()
                if cursos_completos:
                    lista_cursos = cursos_completos.split('  |  ')
                    total_cursos = len(lista_cursos)
                    if total_cursos > 1:
                        cursos_mostrar = f"({total_cursos} cursos) Último: {lista_cursos[-1]}"
                    else:
                        cursos_mostrar = lista_cursos[0]
                else:
                    cursos_mostrar = "Sin cursos"

                self.advisor_clientes_tree.insert('', 'end', values=(
                    cliente['numero_alumno'],
                    cliente['nombre'],
                    cliente['telefono'] or '',
                    cliente['correo'] or '',
                    cursos_mostrar
                ))
        except Exception as e:
            mostrar_error(e)

    def create_advisor_dashboard_tab(self):
        try:
            main_frame = ttk.Frame(self.tab_dashboard)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            # 1. MÉTRICAS DEL ASESOR
            self.advisor_metrics_frame = ttk.LabelFrame(main_frame, text="📊 Mis Métricas")
            self.advisor_metrics_frame.pack(fill='x', pady=(0, 10))

            # 2. TABLA DE SEGUIMIENTO
            seguimiento_frame = ttk.LabelFrame(main_frame, text="📋 Mis Prospectos Activos")
            seguimiento_frame.pack(fill='both', expand=True)

            self.advisor_seguimiento_tree = ttk.Treeview(seguimiento_frame, columns=('Nombre', 'Estado', 'Fecha'), show='headings', height=8)
            self.advisor_seguimiento_tree.heading('Nombre', text='Nombre')
            self.advisor_seguimiento_tree.heading('Estado', text='Estado')
            self.advisor_seguimiento_tree.heading('Fecha', text='Fecha Registro')
            self.advisor_seguimiento_tree.column('Nombre', width=300)
            self.advisor_seguimiento_tree.column('Estado', width=150)
            self.advisor_seguimiento_tree.column('Fecha', width=200)
            self.advisor_seguimiento_tree.pack(fill='both', expand=True, padx=10, pady=10)

            self.load_advisor_dashboard_data()
        except Exception as e:
            mostrar_error(e)

    def load_advisor_dashboard_data(self):
        try:
            if not hasattr(self, 'advisor_metrics_frame') or not self.advisor_metrics_frame.winfo_exists():
                return

            vendedor_id = self.auth.get_current_user()['id']

            # --- 1. REFRESCAR MÉTRICAS ---
            for widget in self.advisor_metrics_frame.winfo_children():
                widget.destroy()

            # Excluimos los que están en Papelera
            mis_activos = self.db.fetch_one(
                "SELECT COUNT(*) FROM prospectos WHERE vendedor_id = ? AND estado NOT IN ('Cerrado', 'Papelera')",
                (vendedor_id,)
            )[0] or 0
            mis_historicos = self.db.fetch_one(
                "SELECT COUNT(*) FROM prospectos WHERE vendedor_id = ? AND estado != 'Papelera'",
                (vendedor_id,)
            )[0] or 0
            mis_clientes = self.db.fetch_one("SELECT COUNT(*) FROM clientes WHERE vendedor_id = ?", (vendedor_id,))[0] or 0
            mis_ventas = self.db.fetch_one("SELECT COUNT(*) FROM ventas WHERE vendedor_id = ?", (vendedor_id,))[0] or 0
            mis_ingresos = self.db.fetch_one("SELECT SUM(monto) FROM ventas WHERE vendedor_id = ?", (vendedor_id,))[0] or 0.0
            mi_meta = self.db.fetch_one("SELECT meta_ventas FROM usuarios WHERE id = ?", (vendedor_id,))[0] or 0.0

            metrics = [
                ("📋 P. Activos", mis_activos, COLORS['warning']),
                ("🗃️ P. Históricos", mis_historicos, '#757575'),
                ("👤 Clientes", mis_clientes, COLORS['primary']),
                ("💰 Ventas", mis_ventas, COLORS['secondary']),
                ("💵 Ingresos", f"${mis_ingresos:,.2f}", COLORS['success']),
                ("🎯 Mi Meta", f"${mi_meta:,.2f}", COLORS['gold'])
            ]

            for i, (label, value, color) in enumerate(metrics):
                frame = tk.Frame(self.advisor_metrics_frame, bg=COLORS['white'], relief='solid', bd=1)
                frame.grid(row=0, column=i, padx=12, pady=15, sticky='nsew')
                tk.Label(frame, text=label, font=("Segoe UI", 12), bg=COLORS['white']).pack(pady=(10, 5))
                tk.Label(frame, text=str(value), font=("Segoe UI", 20, "bold"), bg=COLORS['white'], fg=color).pack(pady=(5, 10))

            # --- 2. REFRESCAR TABLA PROSPECTOS ---
            for item in self.advisor_seguimiento_tree.get_children():
                self.advisor_seguimiento_tree.delete(item)

            prospectos = self.db.fetch_all_dict("""
                SELECT p.nombre, p.estado, p.fecha_registro
                FROM prospectos p
                WHERE p.vendedor_id = ? AND p.estado NOT IN ('Cerrado', 'Papelera')
                ORDER BY p.id DESC LIMIT 10
            """, (vendedor_id,))

            for p in prospectos:
                self.advisor_seguimiento_tree.insert('', 'end', values=(p['nombre'], p['estado'], p['fecha_registro'] or ''))
        except Exception as e:
            mostrar_error(e)

        # ==================== LEAD SCORING Y CLASIFICACIONES ====================

    def score_prospecto_form(self):
        try:
            tree = self.advisor_prospectos_tree if self.auth.is_advisor() else self.prospectos_tree
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un prospecto para puntuar")
                return

            item = tree.item(selected[0])
            prospecto_id = item['values'][0]
            nombre = item['values'][1]

            form = tk.Toplevel(self.main_window)
            form.title(f"Lead Scoring - {nombre}")
            form.geometry("380x420")
            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
            form.grab_set()
            form.focus_force()

            tk.Label(form, text="Lead Scoring", font=('Segoe UI', 18, 'bold', 'underline'),
                     bg=COLORS['background']).pack(pady=(15, 5))
            tk.Label(form, text=f"Prospecto: {nombre}", font=('Segoe UI', 10), bg=COLORS['background'], fg='gray').pack(
                pady=(0, 15))

            var_presupuesto = tk.IntVar()
            var_cotizacion = tk.IntVar()
            var_whatsapp = tk.IntVar()
            var_necesidad = tk.IntVar()
            var_visita = tk.IntVar()

            frame_checks = tk.Frame(form, bg='#E8F5E9', bd=2, relief='solid')
            frame_checks.pack(padx=30, pady=10, fill='x')

            opciones = [
                ("Tiene presupuesto: +20", var_presupuesto, 20),
                ("Solicitó cotización: +25", var_cotizacion, 25),
                ("Respondió WhatsApp: +10", var_whatsapp, 10),
                ("Tiene necesidad inmediata: +20", var_necesidad, 20),
                ("Visitó página de producto: +10", var_visita, 10)
            ]

            for texto, variable, valor in opciones:
                cb = tk.Checkbutton(frame_checks, text=texto, variable=variable, onvalue=valor, offvalue=0,
                                    font=('Segoe UI', 12), bg='#E8F5E9', activebackground='#C8E6C9', anchor='w')
                cb.pack(fill='x', padx=10, pady=5)

            def save_score():
                total = var_presupuesto.get() + var_cotizacion.get() + var_whatsapp.get() + var_necesidad.get() + var_visita.get()
                self.db.execute_query("UPDATE prospectos SET puntuacion = ? WHERE id = ?", (total, prospecto_id))
                messagebox.showinfo("✅ Éxito", f"Puntuación guardada: {total} puntos.")
                form.destroy()

                if hasattr(self, 'clasificaciones_tree') and self.clasificaciones_tree.winfo_exists():
                    self.load_clasificaciones()
                if self.auth.is_advisor():
                    self.cargar_advisor_prospectos()
                else:
                    self.load_prospectos()

            ttk.Button(form, text="💾 Guardar Puntuación", command=save_score).pack(pady=20)
        except Exception as e:
            mostrar_error(e)

    def create_clasificaciones_tab(self):
            try:
                main_frame = ttk.Frame(self.tab_clasificaciones)
                main_frame.pack(fill='both', expand=True, padx=10, pady=10)

                tk.Label(main_frame, text="🏆 Ranking de Prospectos Activos", font=('Segoe UI', 14, 'bold'),
                         bg=COLORS['background']).pack(anchor='w', pady=(0, 10))

                columns = ('ID', 'Nombre', 'Teléfono', 'Tipo / Sección', 'Vendedor', 'Puntuación', 'Termómetro')
                self.clasificaciones_tree = ttk.Treeview(main_frame, columns=columns, displaycolumns=columns[1:], show='headings', height=18)

                col_widths = [40, 200, 120, 280, 150, 100, 120]
                for col, width in zip(columns, col_widths):
                    self.clasificaciones_tree.heading(col, text=col)
                    # Centramos la puntuación y el termómetro para que se vea mejor
                    alineacion = 'center' if col in ['Puntuación', 'Termómetro'] else 'w'
                    self.clasificaciones_tree.column(col, width=width, minwidth=50, anchor=alineacion)

                scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=self.clasificaciones_tree.yview)
                self.clasificaciones_tree.configure(yscrollcommand=scrollbar.set)

                self.clasificaciones_tree.pack(side='left', fill='both', expand=True)
                scrollbar.pack(side='right', fill='y')

                self.load_clasificaciones()
            except Exception as e:
                mostrar_error(e)

    def load_clasificaciones(self):
        try:
            for item in self.clasificaciones_tree.get_children():
                self.clasificaciones_tree.delete(item)

            # 🔥 FILTRO POR SESIÓN: Si es asesor, solo ve sus propios prospectos. El Admin ve todos.
            if self.auth.is_advisor():
                vendedor_id = self.auth.get_current_user()['id']
                prospectos = self.db.fetch_all_dict("""
                    SELECT p.*, u.nombre as vendedor
                    FROM prospectos p
                    LEFT JOIN usuarios u ON p.vendedor_id = u.id
                    WHERE p.estado NOT IN ('Cerrado', 'Papelera') AND p.vendedor_id = ?
                    ORDER BY p.puntuacion DESC
                """, (vendedor_id,))
            else:
                prospectos = self.db.fetch_all_dict("""
                    SELECT p.*, u.nombre as vendedor
                    FROM prospectos p
                    LEFT JOIN usuarios u ON p.vendedor_id = u.id
                    WHERE p.estado NOT IN ('Cerrado', 'Papelera')
                    ORDER BY p.puntuacion DESC
                """)

            for p in prospectos:
                score = p.get('puntuacion') or 0

                # Termómetro de ventas
                if score >= 60:
                    nivel = "🔥 Caliente"
                elif score >= 30:
                    nivel = "☀️ Tibio"
                else:
                    nivel = "❄️ Frío"

                tipo = p.get('tipo_prospecto') or 'Sin tipo'
                if tipo in ('Afiliado', 'Asociado') and p.get('numero_seccion'):
                    if p.get('nombre_seccion'):
                        tipo_str = f"{tipo} ({p['numero_seccion']} - {p['nombre_seccion']})"
                    else:
                        tipo_str = f"{tipo} ({p['numero_seccion']})"
                else:
                    tipo_str = tipo

                self.clasificaciones_tree.insert('', 'end', values=(
                    p['id'],
                    p['nombre'],
                    p['telefono'] or '',
                    tipo_str,
                    p['vendedor'] or 'Sin asignar',
                    f"{score} pts",
                    nivel
                ))
        except Exception as e:
            mostrar_error(e)

    def set_meta_form(self):
        try:
            # Ya no necesitamos pedirle que seleccione a un vendedor de la tabla
            form = tk.Toplevel(self.main_window)
            form.title("Definir Meta General")
            form.geometry("400x250")
            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
            form.grab_set()
            form.focus_force()

            # Cambiamos el texto para que quede claro que es para todos
            tk.Label(form, text="Establecer meta general para:\nTodos los Vendedores", font=('Segoe UI', 12, 'bold'),
                     bg=COLORS['background'], fg=COLORS['primary']).pack(pady=15)

            tk.Label(form, text="Monto de la meta general ($):", font=('Segoe UI', 10), bg=COLORS['background']).pack(
                anchor='w', padx=40)
            monto_entry = ttk.Entry(form, width=30, font=('Segoe UI', 12))
            monto_entry.pack(padx=40, pady=5)

            # Buscamos la meta actual. Como será igual para todos, basta con traer la de 1 solo usuario
            current_meta = self.db.fetch_one("SELECT meta_ventas FROM usuarios LIMIT 1")
            if current_meta and current_meta[0]:
                monto_entry.insert(0, str(current_meta[0]))

            def save_meta():
                try:
                    nueva_meta = float(monto_entry.get().strip() or 0)

                    # ALERTA DE MAGIA: Le quitamos el WHERE al UPDATE.
                    # Al no ponerle un ID específico, SQL le aplica esta meta a TODOS en la tabla.
                    self.db.execute_query("UPDATE usuarios SET meta_ventas = ?", (nueva_meta,))

                    messagebox.showinfo("✅ Éxito", "Meta general actualizada para todos los vendedores")
                    form.destroy()

                    # Refrescamos el dashboard para que se vea el cambio en la tabla
                    self.load_dashboard_data()
                except ValueError:
                    messagebox.showerror("Error", "Ingresa un número válido")

            btn_frame = ttk.Frame(form)
            btn_frame.pack(pady=20)
            ttk.Button(btn_frame, text="💾 Guardar Meta", command=save_meta).pack(side='left', padx=10)
            ttk.Button(btn_frame, text="❌ Cancelar", command=form.destroy).pack(side='left', padx=10)

        except Exception as e:
            mostrar_error(e)

    def ver_cursos_cliente(self):
        try:
            # Detectamos si es asesor o admin para usar la tabla correcta
            tree = self.advisor_clientes_tree if self.auth.is_advisor() else self.clientes_tree
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un cliente de la tabla primero")
                return

            item = tree.item(selected[0])
            num_alumno = item['values'][0]
            nombre_cliente = item['values'][1]

            # Buscamos el ID real del cliente usando su N° de Alumno
            cliente = self.db.fetch_one_dict("SELECT id FROM clientes WHERE numero_alumno = ?", (num_alumno,))
            if not cliente:
                return

            cliente_id = cliente['id']

            # Consultamos todos sus cursos comprados (SQL ACTUALIZADO A MYSQL)
            cursos = self.db.fetch_all_dict("""
                SELECT cur.nombre, DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i') as fecha, v.monto
                FROM ventas v
                JOIN cursos cur ON v.curso_id = cur.id
                WHERE v.cliente_id = ?
                ORDER BY v.fecha_venta DESC
            """, (cliente_id,))

            form = tk.Toplevel(self.main_window)
            form.title(f"Cursos - {nombre_cliente}")
            form.geometry("550x400")
            form.configure(bg=COLORS['background'])
            form.transient(self.main_window)
            form.grab_set()
            form.focus_force()

            tk.Label(form, text=f"Historial de Cursos:\n{nombre_cliente}", font=('Segoe UI', 12, 'bold'),
                     bg=COLORS['background'], fg=COLORS['primary']).pack(pady=15)

            # Caja de texto tipo lista (color azul muy clarito)
            txt_cursos = scrolledtext.ScrolledText(form, height=12, width=60, font=('Segoe UI', 10), bg='#F0F8FF')
            txt_cursos.pack(padx=25, pady=5)

            if cursos:
                for idx, c in enumerate(cursos, 1):
                    monto_str = f"${c['monto']:,.2f}" if c['monto'] else "N/A"
                    txt_cursos.insert(tk.END,
                                      f"{idx}. {c['nombre']}\n    📅 Adquirido: {c['fecha']}  |  💰 Monto: {monto_str}\n\n")
            else:
                txt_cursos.insert(tk.END, "Este cliente aún no tiene cursos registrados.")

            txt_cursos.config(state='disabled')  # Lo bloqueamos para que no puedan borrar el texto

            ttk.Button(form, text="Cerrar", command=form.destroy, width=15).pack(pady=15)

        except Exception as e:
            mostrar_error(e)

        # ==================== PESTAÑA DE PAPELERA (SOLO ADMIN) ====================
    def create_papelera_tab(self):
        try:
            main_frame = ttk.Frame(self.tab_papelera)
            main_frame.pack(fill='both', expand=True, padx=10, pady=10)

            # 1. Mini-Dashboard de métricas de Papelera
            self.papelera_metrics_frame = ttk.LabelFrame(main_frame, text="🗑️ Control y Auditoría de Papelera")
            self.papelera_metrics_frame.pack(fill='x', pady=(0, 10))

            # 2. Botones exclusivos del Administrador
            action_frame = ttk.Frame(main_frame)
            action_frame.pack(fill='x', pady=(0, 10))

            ttk.Button(action_frame, text="♻️ Restaurar Prospecto", command=self.restaurar_prospecto_papelera).pack(
                side='left', padx=5)
            ttk.Button(action_frame, text="🔍 Ver Motivo Completo", command=self.ver_motivo_papelera).pack(
                 side='left', padx=5)
            ttk.Button(action_frame, text="🔥 Eliminar Permanentemente",
                command=self.eliminar_definitivo_papelera).pack(side='left', padx=5)
            ttk.Button(action_frame, text="🔄 Actualizar", command=self.load_papelera).pack(side='right', padx=5)

            # 3. Tabla de auditoría
            tree_frame = ttk.Frame(main_frame)
            tree_frame.pack(fill='both', expand=True)

            columns = (
            'ID', 'Prospecto', 'Teléfono', 'Tipo / Sección', 'Vendedor Asignado', 'Enviado por', 'Fecha y Hora',
            'Motivo')

            v_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical')
            v_scrollbar.pack(side='right', fill='y')
            h_scrollbar = ttk.Scrollbar(tree_frame, orient='horizontal')
            h_scrollbar.pack(side='bottom', fill='x')

            self.papelera_tree = ttk.Treeview(
                tree_frame, columns=columns, displaycolumns=columns[1:],
                show='headings', height=16,
                yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set
            )
            v_scrollbar.config(command=self.papelera_tree.yview)
            h_scrollbar.config(command=self.papelera_tree.xview)

            col_widths = [40, 200, 110, 220, 150, 180, 140, 450]
            for col, width in zip(columns, col_widths):
                self.papelera_tree.heading(col, text=col)
                self.papelera_tree.column(col, width=width, minwidth=80, stretch=False)

            self.papelera_tree.pack(side='left', fill='both', expand=True)
            self.load_papelera()
        except Exception as e:
            mostrar_error(e)

    def load_papelera(self):
        try:
            if not hasattr(self, 'papelera_tree') or not self.papelera_tree.winfo_exists():
                return

            for widget in self.papelera_metrics_frame.winfo_children():
                widget.destroy()

            total_papelera = self.db.fetch_one("SELECT COUNT(*) FROM prospectos WHERE estado = 'Papelera'")[0] or 0
            ultimo_envio = self.db.fetch_one(
                "SELECT DATE_FORMAT(fecha_papelera, '%d/%m/%Y %H:%i') FROM prospectos WHERE estado = 'Papelera' ORDER BY fecha_papelera DESC LIMIT 1"
            )
            fecha_ultimo = ultimo_envio[0] if ultimo_envio and ultimo_envio[0] else "Sin registros"

            cards = [
                ("🗑️ Total en Papelera", total_papelera, COLORS['danger']),
                ("🕒 Último enviado", fecha_ultimo, COLORS['warning'])
            ]
            for i, (titulo, valor, color) in enumerate(cards):
                card = tk.Frame(self.papelera_metrics_frame, bg=COLORS['white'], relief='solid', bd=1)
                card.grid(row=0, column=i, padx=15, pady=10, sticky='nsew')
                tk.Label(card, text=titulo, font=("Segoe UI", 11), bg=COLORS['white']).pack(padx=20, pady=(8, 2))
                tk.Label(card, text=str(valor), font=("Segoe UI", 16, "bold"), bg=COLORS['white'], fg=color).pack(
                    padx=20, pady=(2, 8))

            for item in self.papelera_tree.get_children():
                self.papelera_tree.delete(item)

            eliminados = self.db.fetch_all_dict("""
                SELECT p.*, u.nombre as vendedor,
                        DATE_FORMAT(p.fecha_papelera, '%d/%m/%Y %H:%i') as fecha_fmt
                FROM prospectos p
                LEFT JOIN usuarios u ON p.vendedor_id = u.id
                WHERE p.estado = 'Papelera'
                ORDER BY p.fecha_papelera DESC
            """)

            for p in eliminados:
                nombre_completo = f"{p['nombre']} {p.get('apellido_paterno') or ''} {p.get('apellido_materno') or ''}".strip()
                tipo = p.get('tipo_prospecto') or 'Sin tipo'
                if tipo in ('Afiliado', 'Asociado') and p.get('numero_seccion'):
                    if p.get('nombre_seccion'):
                        tipo_str = f"{tipo} ({p['numero_seccion']} - {p['nombre_seccion']})"
                    else:
                        tipo_str = f"{tipo} ({p['numero_seccion']})"
                else:
                    tipo_str = tipo

                self.papelera_tree.insert('', 'end', values=(
                    p['id'],
                    nombre_completo,
                    p.get('telefono') or '',
                    tipo_str,
                    p.get('vendedor') or 'Sin asignar',
                    p.get('eliminado_por') or 'Desconocido',
                    p.get('fecha_fmt') or '',
                    p.get('motivo_papelera') or 'Sin motivo especificado'
                ))
        except Exception as e:
            mostrar_error(e)

    def restaurar_prospecto_papelera(self):
        try:
            selected = self.papelera_tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un prospecto de la papelera para restaurarlo")
                return

            item = self.papelera_tree.item(selected[0])
            prospecto_id = item['values'][0]
            nombre = item['values'][1]

            if not messagebox.askyesno("Restaurar Prospecto",
                                        f"¿Deseas restaurar a '{nombre}' para que vuelva a estar activo en el CRM?"):
                return

            datos = self.db.fetch_one_dict("SELECT estado_anterior FROM prospectos WHERE id = ?", (prospecto_id,))
            estado_restaurar = datos.get('estado_anterior') if datos and datos.get('estado_anterior') else 'Nuevo'

            self.db.execute_query("""
                UPDATE prospectos 
                SET estado = ?, eliminado_por = NULL, fecha_papelera = NULL, motivo_papelera = NULL
                WHERE id = ?
            """, (estado_restaurar, prospecto_id))

            messagebox.showinfo("♻️ Restaurado",
                                f"El prospecto '{nombre}' ha sido restaurado con estado '{estado_restaurar}'.")
            self.load_papelera()
            self.load_prospectos()
            if hasattr(self, 'vendedores_tree'): self.load_dashboard_data()
            if hasattr(self, 'clasificaciones_tree'): self.load_clasificaciones()
        except Exception as e:
            mostrar_error(e)

    def ver_motivo_papelera(self):
        try:
            selected = self.papelera_tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un prospecto para ver el detalle")
                return

            vals = self.papelera_tree.item(selected[0])['values']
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

    def eliminar_definitivo_papelera(self):
        try:
            selected = self.papelera_tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Selecciona un prospecto para eliminarlo permanentemente")
                return

            item = self.papelera_tree.item(selected[0])
            prospecto_id = item['values'][0]
            nombre = item['values'][1]

            if messagebox.askyesno(
                    "🔥 Eliminar Permanentemente",
                    f"¿Estás SEGURO de eliminar definitivamente a '{nombre}' de la base de datos?\n\n"
                    "⚠️ Esta acción NO se puede deshacer."
            ):
                # Desvinculamos si algún cliente tenía su prospecto_id antes de borrarlo
                self.db.execute_query("UPDATE clientes SET prospecto_id = NULL WHERE prospecto_id = ?",
                                        (prospecto_id,))
                self.db.execute_query("DELETE FROM prospectos WHERE id = ?", (prospecto_id,))
                messagebox.showinfo("✅ Eliminado", f"El prospecto '{nombre}' fue eliminado permanentemente.")
                self.load_papelera()
                if hasattr(self, 'vendedores_tree'): self.load_dashboard_data()
        except Exception as e:
            mostrar_error(e)

    def exportar_ventas_csv(self):
        try:
            archivo = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("Archivos Excel/CSV", "*.csv"), ("Todos los archivos", "*.*")],
                title="Guardar Historial de Ventas"
            )
            if not archivo:
                return

            usuario_actual = self.auth.get_current_user()

            try:
                self.db.execute_query("ALTER TABLE ventas ADD COLUMN descuento VARCHAR(50) DEFAULT 'Sin descuento'")
            except:
                pass

            with open(archivo, mode='w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)

                if self.auth.is_advisor():
                    writer.writerow(['ID Venta', 'N° Alumno', 'Cliente', 'Curso', 'Fecha de Venta', 'Descuento', 'Monto Cobrado ($)'])
                    ventas = self.db.fetch_all_dict("""
                        SELECT v.id, c.numero_alumno, c.nombre as cliente, cur.nombre as curso, 
                               DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i') as fecha, v.descuento, v.monto
                        FROM ventas v
                        JOIN clientes c ON v.cliente_id = c.id
                        JOIN cursos cur ON v.curso_id = cur.id
                        WHERE v.vendedor_id = ?
                        ORDER BY v.fecha_venta DESC
                    """, (usuario_actual['id'],))

                    for v in ventas:
                        writer.writerow([v['id'], v['numero_alumno'], v['cliente'], v['curso'], v['fecha'], v.get('descuento', 'Sin descuento'), v.get('monto') or 0.0])

                else:
                    writer.writerow(['ID Venta', 'N° Alumno', 'Cliente', 'Curso', 'Vendedor', 'Fecha de Venta', 'Descuento', 'Monto Cobrado ($)'])
                    ventas = self.db.fetch_all_dict("""
                        SELECT v.id, c.numero_alumno, c.nombre as cliente, cur.nombre as curso, 
                               u.nombre as vendedor, DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i') as fecha, v.descuento, v.monto
                        FROM ventas v
                        JOIN clientes c ON v.cliente_id = c.id
                        JOIN cursos cur ON v.curso_id = cur.id
                        JOIN usuarios u ON v.vendedor_id = u.id
                        ORDER BY v.fecha_venta DESC
                    """)

                    for v in ventas:
                        writer.writerow([v['id'], v['numero_alumno'], v['cliente'], v['curso'], v['vendedor'], v['fecha'], v.get('descuento', 'Sin descuento'), v.get('monto') or 0.0])

            messagebox.showinfo("✅ Éxito", f"Reporte exportado correctamente.")
        except Exception as e:
            mostrar_error(e)

# ==================== EJECUCIÓN PRINCIPAL ====================
if __name__ == "__main__":
    try:
        app = MainApp()
    except Exception as e:
        mostrar_error(e)
        sys.exit(1)