"""
Módulo de conexión a MySQL/MariaDB y creación/parcheo de tablas.
"""
import sys
import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG


class DatabaseManager:
    """Administrador centralizado de conexiones, consultas y migraciones en MySQL/MariaDB."""

    def __init__(self, db_name=None, init_schema=True):
        """
        Inicializa la configuración de conexión y opcionalmente crea/actualiza tablas.
        Parámetros:
            db_name (str|None): Nombre alternativo de base de datos; usa DB_CONFIG si es None.
            init_schema (bool): Si es True, ejecuta create_tables() e insert_default_data() al iniciar.
        """
        self.host = DB_CONFIG['host']                 # Host del servidor MySQL/MariaDB
        self.user = DB_CONFIG['user']                 # Usuario de autenticación en la BD
        self.password = DB_CONFIG['password']         # Contraseña del usuario de BD
        self.database = db_name or DB_CONFIG['database']  # Nombre de la base de datos activa
        self.connection = None                        # Objeto de conexión mysql.connector activo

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
        """Cierra la conexión activa con la base de datos si permanece abierta."""
        if self.connection and self.connection.is_connected():
            self.connection.close()

    def connect(self):
        """Abre una nueva conexión hacia el servidor MySQL/MariaDB con los atributos configurados."""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                autocommit=True
            )
            print("Conexión exitosa a la base de datos MySQL/MariaDB")
        except Error as e:
            raise Exception(f"Error de conexión a la base de datos: {e}")

    def execute_query(self, query, params=None):
        """
        Ejecuta una sentencia de escritura (INSERT, UPDATE, DELETE, ALTER) y confirma la transacción.
        Parámetros:
            query (str): Sentencia SQL (acepta placeholders '?' que se convierten a '%s').
            params (tuple|list|None): Valores parametrizados para evitar inyección SQL.
        """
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
        """
        Ejecuta un SELECT y devuelve todas las filas como lista de tuplas.
        Parámetros:
            query (str): Consulta SQL de lectura.
            params (tuple|list|None): Parámetros opcionales de filtrado.
        """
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
        """
        Ejecuta un SELECT y devuelve la primera fila como tupla (o None si no hay resultados).
        Parámetros:
            query (str): Consulta SQL de lectura.
            params (tuple|list|None): Parámetros opcionales de filtrado.
        """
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
        """
        Ejecuta un SELECT y devuelve todas las filas como lista de diccionarios {columna: valor}.
        Parámetros:
            query (str): Consulta SQL de lectura.
            params (tuple|list|None): Parámetros opcionales de filtrado.
        """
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
        """
        Ejecuta un SELECT y devuelve la primera fila como diccionario {columna: valor} (o None).
        Parámetros:
            query (str): Consulta SQL de lectura.
            params (tuple|list|None): Parámetros opcionales de filtrado.
        """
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
        """Crea las tablas principales del CRM si no existen y aplica parches de columnas nuevas."""
        try:
            if not self.connection or not self.connection.is_connected():
                self.connect()
            cursor = self.connection.cursor()

            # Lista de sentencias DDL para crear cada tabla del modelo relacional
            tables = [
                """CREATE TABLE IF NOT EXISTS usuarios (
                    id INT AUTO_INCREMENT PRIMARY KEY,                 -- Identificador único del usuario
                    nombre VARCHAR(255) NOT NULL,                      -- Nombre completo del usuario/colaborador
                    email VARCHAR(255) UNIQUE NOT NULL,                -- Correo institucional único para iniciar sesión
                    contrasena VARCHAR(255) NOT NULL,                  -- Contraseña de acceso al sistema
                    perfil VARCHAR(50) NOT NULL,                       -- Rol de acceso: administrador, directivo o asesor
                    meta_ventas DOUBLE DEFAULT 0,                      -- Meta económica mensual/general asignada al vendedor
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP -- Fecha y hora de alta del usuario
                )""",
                """CREATE TABLE IF NOT EXISTS prospectos (
                    id INT AUTO_INCREMENT PRIMARY KEY,                 -- Identificador único del prospecto
                    nombre VARCHAR(255) NOT NULL,                      -- Nombre(s) de pila del prospecto
                    apellido_paterno VARCHAR(255) NOT NULL,            -- Apellido paterno obligatorio
                    apellido_materno VARCHAR(255),                     -- Apellido materno opcional
                    telefono VARCHAR(50),                              -- Teléfono de contacto o WhatsApp
                    correo VARCHAR(255),                               -- Correo electrónico de contacto
                    direccion TEXT,                                    -- Domicilio o ubicación del prospecto
                    fecha_nacimiento VARCHAR(50),                      -- Fecha de nacimiento (texto DD/MM/AAAA)
                    edad INT,                                          -- Edad en años cumplidos
                    grado_estudios VARCHAR(100),                       -- Nivel de experiencia inmobiliaria del prospecto
                    rfc VARCHAR(50),                                   -- Registro Federal de Contribuyentes
                    vendedor_id INT,                                   -- FK al usuario (asesor/vendedor) responsable
                    tipo_prospecto VARCHAR(100) DEFAULT 'No Asociado', -- Clasificación comercial (Afiliado, Asociado, No Asociado, CCIE)
                    numero_seccion VARCHAR(100),                       -- Región AMPI a la que pertenece (si aplica)
                    nombre_seccion VARCHAR(100),                       -- Sección/ciudad AMPI específica (si aplica)
                    estado VARCHAR(50) DEFAULT 'Nuevo',                -- Etapa del embudo o 'Papelera' si fue descartado
                    fecha_contacto TIMESTAMP NULL DEFAULT NULL,        -- Fecha del primer contacto registrado
                    bitacora TEXT,                                     -- Historial cronológico de notas y seguimientos
                    puntuacion INT DEFAULT 0,                          -- Calificación Lead Scoring (0-85 pts)
                    eliminado_por VARCHAR(255) DEFAULT NULL,           -- Nombre y perfil de quien envió a papelera
                    fecha_papelera DATETIME DEFAULT NULL,              -- Fecha y hora de envío a papelera
                    motivo_papelera TEXT DEFAULT NULL,                 -- Justificación obligatoria del envío a papelera
                    estado_anterior VARCHAR(50) DEFAULT 'Nuevo',       -- Estado previo para poder restaurar desde papelera
                    proxima_accion VARCHAR(100) DEFAULT NULL,          -- Siguiente actividad comercial programada
                    fecha_proxima_accion DATETIME DEFAULT NULL,        -- Fecha y hora programada de la próxima acción
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,-- Fecha y hora de creación del prospecto
                    FOREIGN KEY (vendedor_id) REFERENCES usuarios(id)
                )""",
                """CREATE TABLE IF NOT EXISTS clientes (
                    id INT AUTO_INCREMENT PRIMARY KEY,                 -- Identificador único interno del cliente
                    numero_alumno VARCHAR(50) UNIQUE NOT NULL,         -- Matrícula única generada (ej. A-2026-0001)
                    nombre VARCHAR(255) NOT NULL,                      -- Nombre completo del alumno/cliente
                    telefono VARCHAR(50),                              -- Teléfono de contacto
                    correo VARCHAR(255),                               -- Correo electrónico del cliente
                    direccion TEXT,                                    -- Domicilio del cliente
                    fecha_nacimiento VARCHAR(50),                      -- Fecha de nacimiento
                    edad INT,                                          -- Edad del cliente
                    grado_estudios VARCHAR(100),                       -- Escolaridad o experiencia registrada
                    rfc VARCHAR(50),                                   -- RFC para constancias o facturación
                    vendedor_id INT,                                   -- FK al asesor que atendió o convirtió al cliente
                    prospecto_id INT,                                  -- FK al registro de prospecto original (si proviene de conversión)
                    tipo_cliente VARCHAR(100) DEFAULT 'No Asociado',   -- Tipo de membresía para calcular tarifas de cursos
                    numero_seccion VARCHAR(100),                       -- Región AMPI heredada del prospecto
                    nombre_seccion VARCHAR(100),                       -- Sección/ciudad AMPI heredada del prospecto
                    fecha_conversion TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- Fecha en que el prospecto pasó a cliente
                    FOREIGN KEY (vendedor_id) REFERENCES usuarios(id),
                    FOREIGN KEY (prospecto_id) REFERENCES prospectos(id)
                )""",
                """CREATE TABLE IF NOT EXISTS cursos (
                    id INT AUTO_INCREMENT PRIMARY KEY,                 -- Identificador único del curso
                    nombre VARCHAR(255) NOT NULL,                      -- Título oficial del programa académico
                    descripcion TEXT,                                  -- Reseña o descripción general del curso
                    tipo VARCHAR(100),                                 -- Categoría (Curso, Diplomado, Taller, Certificación, Seminario)
                    costo_afiliado DOUBLE DEFAULT 0,                   -- Tarifa preferencial para clientes Afiliados
                    costo_asociado DOUBLE DEFAULT 0,                   -- Tarifa para clientes Asociados
                    costo_no_asociado DOUBLE DEFAULT 0,                -- Tarifa para público general (No Asociado)
                    costo_ccie DOUBLE DEFAULT 0,                       -- Tarifa interna/especial para comunidad CCIE
                    duracion VARCHAR(100),                             -- Duración total (ej. '40 horas')
                    certificacion_conocer BOOLEAN DEFAULT 0            -- Bandera (1/0) indicando si cuenta con certificación CONOCER
                )""",
                """CREATE TABLE IF NOT EXISTS ventas (
                    id INT AUTO_INCREMENT PRIMARY KEY,                 -- Identificador único de la venta
                    cliente_id INT NOT NULL,                           -- FK al cliente/alumno comprador
                    curso_id INT NOT NULL,                             -- FK al curso adquirido
                    vendedor_id INT NOT NULL,                          -- FK al usuario vendedor que cerró la venta
                    fecha_venta TIMESTAMP DEFAULT CURRENT_TIMESTAMP,   -- Fecha y hora de registro de la venta
                    monto DOUBLE,                                      -- Importe final cobrado tras aplicar tipo y descuento
                    descuento VARCHAR(50) DEFAULT 'Sin descuento',     -- Descripción del descuento aplicado (ej. '10%', 'Sin descuento')
                    FOREIGN KEY (cliente_id) REFERENCES clientes(id),
                    FOREIGN KEY (curso_id) REFERENCES cursos(id),
                    FOREIGN KEY (vendedor_id) REFERENCES usuarios(id)
                )""",
                """CREATE TABLE IF NOT EXISTS cursos_tomados (
                    id INT AUTO_INCREMENT PRIMARY KEY,                 -- Identificador único de inscripción académica
                    cliente_id INT NOT NULL,                           -- FK al alumno inscrito
                    curso_id INT NOT NULL,                             -- FK al curso tomado
                    fecha_inicio DATE,                                 -- Fecha de inicio de cursado
                    fecha_termino DATE,                                -- Fecha de conclusión del curso
                    estatus VARCHAR(50) DEFAULT 'En curso',            -- Situación académica (En curso, Finalizado, etc.)
                    FOREIGN KEY (cliente_id) REFERENCES clientes(id),
                    FOREIGN KEY (curso_id) REFERENCES cursos(id)
                )""",
                """CREATE TABLE IF NOT EXISTS constancias (
                    id INT AUTO_INCREMENT PRIMARY KEY,                 -- Identificador único de la constancia
                    folio VARCHAR(50) UNIQUE NOT NULL,                 -- Folio único verificable de la constancia emitida
                    cliente_id INT NOT NULL,                           -- FK al alumno acreedor de la constancia
                    curso_id INT NOT NULL,                             -- FK al curso acreditado
                    venta_id INT DEFAULT NULL,                         -- FK opcional a la venta asociada
                    fecha_emision TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- Fecha y hora de generación del PDF
                    horas_acreditadas VARCHAR(50),                     -- Horas mostradas en el documento
                    archivo_pdf VARCHAR(255) NOT NULL,                 -- Nombre del archivo PDF generado en disco
                    enviado_correo BOOLEAN DEFAULT 0,                  -- Indica si ya fue enviada por correo al cliente
                    fecha_envio DATETIME DEFAULT NULL,                 -- Fecha y hora del último envío por correo
                    FOREIGN KEY (cliente_id) REFERENCES clientes(id),
                    FOREIGN KEY (curso_id) REFERENCES cursos(id)
                )""",
                """CREATE TABLE IF NOT EXISTS facturas (
                    id INT AUTO_INCREMENT PRIMARY KEY,                 -- Identificador único de la solicitud/factura
                    venta_id INT NOT NULL,                             -- FK a la venta que se factura
                    cliente_id INT NOT NULL,                           -- FK al cliente receptor del CFDI
                    rfc VARCHAR(20) NOT NULL,                          -- RFC del receptor fiscal
                    razon_social VARCHAR(255) NOT NULL,                -- Nombre o razón social fiscal del receptor
                    regimen_fiscal VARCHAR(150) NOT NULL,              -- Clave/descripción del régimen fiscal ante el SAT
                    codigo_postal VARCHAR(10) NOT NULL,                -- Código postal del domicilio fiscal
                    uso_cfdi VARCHAR(100) NOT NULL,                    -- Uso de CFDI solicitado (ej. G03)
                    forma_pago VARCHAR(100) DEFAULT '03 - Transferencia electrónica', -- Clave de forma de pago SAT
                    estatus VARCHAR(50) DEFAULT 'Solicitada',          -- Estado de facturación (Solicitada, Timbrada, etc.)
                    folio_fiscal_uuid VARCHAR(100) DEFAULT NULL,       -- UUID del timbre fiscal digital del SAT
                    archivo_pdf VARCHAR(255) DEFAULT NULL,             -- Nombre del archivo PDF de la factura timbrada
                    archivo_xml VARCHAR(255) DEFAULT NULL,             -- Nombre del archivo XML del CFDI timbrado
                    fecha_solicitud TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- Fecha en que se solicitó la factura
                    fecha_timbrado DATETIME DEFAULT NULL,              -- Fecha en que se cargó el timbrado
                    enviada_cliente BOOLEAN DEFAULT 0,                 -- Indica si los archivos ya fueron enviados por correo
                    FOREIGN KEY (venta_id) REFERENCES ventas(id),
                    FOREIGN KEY (cliente_id) REFERENCES clientes(id)
                )""",

                """CREATE TABLE IF NOT EXISTS agenda_eventos (
                    id INT AUTO_INCREMENT PRIMARY KEY,                 -- Identificador único del evento en calendario
                    titulo VARCHAR(255) NOT NULL,                      -- Título breve de la actividad o recordatorio
                    categoria VARCHAR(80) NOT NULL DEFAULT 'Tarea',    -- Categoría (Tarea, Reunión, Curso, Recordatorio)
                    descripcion TEXT,                                  -- Detalle o notas adicionales del evento
                    fecha_inicio DATETIME NOT NULL,                    -- Fecha y hora de inicio del evento
                    fecha_fin DATETIME DEFAULT NULL,                   -- Fecha y hora de fin opcional
                    usuario_id INT NOT NULL,                           -- FK al usuario creador/propietario del evento
                    visibilidad VARCHAR(30) DEFAULT 'Personal',        -- Alcance ('Personal' o 'Global'/compartido)
                    completado BOOLEAN DEFAULT 0,                      -- Estado de cumplimiento (1=completado, 0=pendiente)
                    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- Fecha de registro del evento
                    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
                )"""
            ]

            for table in tables:
                try:
                    cursor.execute(table)
                except Error as e:
                    print(f"Error al crear tabla: {e}")

            # Parches individuales por si alguna tabla ya existía con esquema anterior
            parches = [
                "ALTER TABLE clientes ADD COLUMN tipo_cliente VARCHAR(100) DEFAULT 'No Asociado'",  # Clasificación del cliente para tarifas
                "ALTER TABLE clientes ADD COLUMN prospecto_id INT",                                 # Referencia al prospecto de origen
                "ALTER TABLE clientes ADD COLUMN numero_seccion VARCHAR(100)",                      # Región AMPI del cliente
                "ALTER TABLE clientes ADD COLUMN nombre_seccion VARCHAR(100)",                      # Sección/ciudad AMPI del cliente
                "ALTER TABLE cursos CHANGE costo costo_afiliado DOUBLE DEFAULT 0",                  # Migra columna antigua 'costo' a 'costo_afiliado'
                "ALTER TABLE cursos ADD COLUMN costo_afiliado DOUBLE DEFAULT 0",                    # Tarifa Afiliado si no existía
                "ALTER TABLE cursos ADD COLUMN costo_asociado DOUBLE DEFAULT 0",                    # Tarifa Asociado
                "ALTER TABLE cursos ADD COLUMN costo_no_asociado DOUBLE DEFAULT 0",                 # Tarifa No Asociado
                "ALTER TABLE cursos ADD COLUMN costo_ccie DOUBLE DEFAULT 0",                        # Tarifa CCIE
                "ALTER TABLE ventas ADD COLUMN descuento VARCHAR(50) DEFAULT 'Sin descuento'",      # Descuento aplicado en la venta
                "ALTER TABLE prospectos ADD COLUMN eliminado_por VARCHAR(255) DEFAULT NULL",        # Auditoría: quién envió a papelera
                "ALTER TABLE prospectos ADD COLUMN fecha_papelera DATETIME DEFAULT NULL",           # Auditoría: cuándo se envió a papelera
                "ALTER TABLE prospectos ADD COLUMN motivo_papelera TEXT DEFAULT NULL",              # Auditoría: razón del envío a papelera
                "ALTER TABLE prospectos ADD COLUMN estado_anterior VARCHAR(50) DEFAULT 'Nuevo'",    # Estado previo para restaurar prospecto
                "ALTER TABLE prospectos ADD COLUMN proxima_accion VARCHAR(100) DEFAULT NULL",       # Próxima acción de seguimiento
                "ALTER TABLE prospectos ADD COLUMN fecha_proxima_accion DATETIME DEFAULT NULL",     # Fecha/hora programada de seguimiento
                "ALTER TABLE cursos ADD COLUMN modalidad VARCHAR(50) DEFAULT 'Virtual'",            # Modalidad del curso (Virtual, Presencial, Híbrida)
                "ALTER TABLE cursos ADD COLUMN estatus VARCHAR(50) DEFAULT 'En venta'",             # Disponibilidad comercial del curso
                "ALTER TABLE cursos ADD COLUMN cupo_minimo INT DEFAULT 15",                         # Mínimo de alumnos requeridos para apertura
                "ALTER TABLE cursos ADD COLUMN temario TEXT DEFAULT NULL",                          # Contenido/programa temático del curso
                "ALTER TABLE cursos ADD COLUMN banner_archivo VARCHAR(255) DEFAULT NULL",           # Nombre de archivo de imagen promocional del curso
                "ALTER TABLE usuarios ADD COLUMN puesto VARCHAR(150) DEFAULT NULL",                 # Puesto/cargo mostrado en la credencial digital
                "ALTER TABLE usuarios ADD COLUMN telefono VARCHAR(50) DEFAULT NULL",                # Teléfono personal/directo del usuario
                "ALTER TABLE usuarios ADD COLUMN telefono_empresa VARCHAR(50) DEFAULT NULL",        # Teléfono de oficina/empresa para credencial
                "ALTER TABLE usuarios ADD COLUMN foto_archivo VARCHAR(255) DEFAULT NULL",           # Nombre de archivo de foto de credencial del usuario
                "ALTER TABLE clientes ADD COLUMN puntuacion_recompra INT DEFAULT 0",                # Puntaje de probabilidad de recompra del cliente
                "ALTER TABLE clientes ADD COLUMN notas_comerciales TEXT DEFAULT NULL",              # Observaciones comerciales de postventa
                "ALTER TABLE clientes ADD COLUMN razon_social VARCHAR(255) DEFAULT NULL",           # Razón social fiscal guardada para facturación
                "ALTER TABLE clientes ADD COLUMN regimen_fiscal VARCHAR(150) DEFAULT NULL",         # Régimen fiscal SAT guardado en ficha de cliente
                "ALTER TABLE clientes ADD COLUMN codigo_postal VARCHAR(10) DEFAULT NULL",           # Código postal fiscal del cliente
                "ALTER TABLE clientes ADD COLUMN uso_cfdi VARCHAR(100) DEFAULT 'G03 - Gastos en general'", # Uso de CFDI predeterminado del cliente
                "ALTER TABLE ventas ADD COLUMN requiere_factura BOOLEAN DEFAULT 0"                  # Bandera indicando si la venta solicita factura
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
        """Inserta el usuario administrador inicial y el catálogo base de cursos si la BD está vacía."""
        try:
            if not self.connection or not self.connection.is_connected():
                self.connect()

            cursor = self.connection.cursor(buffered=True)

            cursor.execute("SELECT COUNT(*) FROM usuarios")
            if cursor.fetchone()[0] == 0:
                # Usuario administrador por defecto para el primer arranque
                cursor.execute(
                    "INSERT INTO usuarios (nombre, email, contrasena, perfil) VALUES (%s, %s, %s, %s)",
                    ("Administrador", "admin@ccie.com", "admin123", "administrador")
                )

                # Catálogo inicial de cursos de ejemplo: (nombre, descripcion, tipo, costo, duracion, certificacion_conocer)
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

