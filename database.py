"""
Módulo de conexión a MySQL/MariaDB y creación/parcheo de tablas.
"""
import sys
import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG


class DatabaseManager:
    def __init__(self, db_name=None, init_schema=True):
        self.host = DB_CONFIG['host']
        self.user = DB_CONFIG['user']
        self.password = DB_CONFIG['password']
        self.database = db_name or DB_CONFIG['database']
        self.connection = None

        try:
            self.connect()
            if init_schema:
                self.create_tables()
        except Exception as e:
            print(f"Error inicial de base de datos: {e}")
            if init_schema:
                sys.exit(1)
            raise e

    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()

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
                    fecha_nacimiento VARCHAR(50),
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
                    eliminado_por VARCHAR(255) DEFAULT NULL,
                    fecha_papelera DATETIME DEFAULT NULL,
                    motivo_papelera TEXT DEFAULT NULL,
                    estado_anterior VARCHAR(50) DEFAULT 'Nuevo',
                    proxima_accion VARCHAR(100) DEFAULT NULL,
                    fecha_proxima_accion DATETIME DEFAULT NULL,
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
                    fecha_nacimiento VARCHAR(50),
                    edad INT,
                    grado_estudios VARCHAR(100),
                    rfc VARCHAR(50),
                    vendedor_id INT,
                    prospecto_id INT,
                    tipo_cliente VARCHAR(100) DEFAULT 'No Asociado',
                    numero_seccion VARCHAR(100),
                    nombre_seccion VARCHAR(100),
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

            # Parches individuales por si alguna tabla ya existía con esquema anterior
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
                "ALTER TABLE prospectos ADD COLUMN fecha_proxima_accion DATETIME DEFAULT NULL",
                "ALTER TABLE cursos ADD COLUMN modalidad VARCHAR(50) DEFAULT 'Virtual'",
                "ALTER TABLE cursos ADD COLUMN estatus VARCHAR(50) DEFAULT 'En venta'",
                "ALTER TABLE cursos ADD COLUMN cupo_minimo INT DEFAULT 15",
                "ALTER TABLE cursos ADD COLUMN temario TEXT DEFAULT NULL",
                "ALTER TABLE cursos ADD COLUMN banner_archivo VARCHAR(255) DEFAULT NULL",
                "ALTER TABLE usuarios ADD COLUMN puesto VARCHAR(150) DEFAULT NULL",
                "ALTER TABLE usuarios ADD COLUMN telefono VARCHAR(50) DEFAULT NULL",
                "ALTER TABLE usuarios ADD COLUMN telefono_empresa VARCHAR(50) DEFAULT NULL",
                "ALTER TABLE usuarios ADD COLUMN foto_archivo VARCHAR(255) DEFAULT NULL"
            ]
            for parche in parches:
                try:
                    cursor.execute(parche)
                except Exception:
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

                for nombre, desc, tipo, costo, duracion, conocer in cursos_ejemplo:
                    cursor.execute(
                        """INSERT INTO cursos
                        (nombre, descripcion, tipo, costo_afiliado, costo_asociado, costo_no_asociado, costo_ccie, duracion, certificacion_conocer)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                        (nombre, desc, tipo, costo, costo, costo, costo, duracion, conocer)
                    )

                self.connection.commit()

            cursor.close()

        except Error as e:
            print(f"Error al insertar datos por defecto: {e}")

