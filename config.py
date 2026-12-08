"""
Configuración global del sistema CRM CCIE-AMPI.
Credenciales de BD (leídas desde variables de entorno / .env), paleta de colores y constantes del dominio.
"""
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ==================== CREDENCIALES DE BASE DE DATOS ====================
# Clave secreta global usada para firmar sesiones/cookies en Flask (sobrescribir con CRM_SECRET_KEY en producción)
SECRET_KEY = os.environ.get('CRM_SECRET_KEY', 'ccie_ampi_crm_secret_key_dev_2026')

# Parámetros de conexión al servidor de base de datos MySQL/MariaDB (leídos de .env / entorno)
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),        # Dirección IP o Endpoint RDS
    'user': os.environ.get('DB_USER', 'root'),             # Usuario de acceso a la base de datos
    'password': os.environ.get('DB_PASSWORD', ''),         # Contraseña del usuario de base de datos
    'database': os.environ.get('DB_NAME', 'crm_ccie')      # Nombre del esquema/base de datos del CRM
}

# ==================== CONFIGURACIÓN DE COLORES ====================
# Paleta corporativa de colores (en hexadecimal) utilizada en la interfaz Tkinter y temas visuales
COLORS = {
    'primary': '#1B5E20',      # Verde institucional oscuro (color principal de encabezados y botones)
    'secondary': '#2E7D32',    # Verde medio (hover, botones secundarios y barras)
    'accent': '#4CAF50',       # Verde brillante para acentos y estados positivos
    'light': '#E8F5E9',        # Verde muy claro para fondos suaves y contenedores
    'background': '#F5F5F5',   # Gris claro para el fondo general de ventanas y formularios
    'white': '#FFFFFF',        # Blanco puro para tarjetas y campos de entrada
    'text_dark': '#1A1A1A',    # Negro/gris muy oscuro para texto principal legible
    'text_light': '#FFFFFF',   # Blanco para texto sobre fondos oscuros o botones primarios
    'success': '#2E7D32',      # Color semántico para mensajes o indicadores de éxito
    'danger': '#C62828',       # Rojo para alertas críticas, errores o acciones destructivas
    'warning': '#F57F17',      # Ámbar/naranja para advertencias y pendientes
    'gold': '#C9A96E'          # Dorado corporativo para subtítulos, metas y distintivos
}

# ==================== CATÁLOGOS Y CONSTANTES GLOBALES ====================
# Clasificación comercial del prospecto/cliente; determina la tarifa aplicada en cursos
TIPOS_PROSPECTO = ['Afiliado', 'Asociado', 'No Asociado', 'CCIE']

# Etapas secuenciales del embudo de ventas (pipeline) para un prospecto
ESTADOS_PROSPECTO = ['Nuevo', 'Contactado', 'En seguimiento', 'Negociación', 'Cerrado']

# Niveles de experiencia inmobiliaria capturados en el campo grado_estudios de prospectos
OPCIONES_EXPERIENCIA = [
    'Sin experiencia',
    'Principiante 1-5 años',
    'Intermedio 5-10 años',
    'Avanzado +10 años'
]

# Catálogo de escolaridad académica utilizado al editar la ficha detallada de clientes
GRADOS_ESTUDIOS_CLIENTE = [
    'Primaria',
    'Secundaria',
    'Preparatoria',
    'Licenciatura',
    'Maestría',
    'Doctorado',
    'Otro'
]

# Catálogo de acciones disponibles para programar la próxima actividad de seguimiento comercial
ACCIONES_SEGUIMIENTO = [
    'Llamar',
    'WhatsApp',
    'Correo',
    'Reunión',
    'Enviar información',
    'Enviar cotización',
    'Dar seguimiento',
    'Sin acción pendiente (Finalizado)'  # Cierra el recordatorio dejando sin acción futura
]

# Criterios de calificación (Lead Scoring) como tuplas (etiqueta descriptiva, puntaje otorgado)
OPCIONES_SCORING = [
    ("Tiene presupuesto: +20", 20),           # El prospecto confirmó contar con presupuesto
    ("Solicitó cotización: +25", 25),         # Pidió cotización formal de un curso/servicio
    ("Respondió WhatsApp: +10", 10),          # Mostró interacción activa por WhatsApp
    ("Tiene necesidad inmediata: +20", 20),   # Requiere capacitación o certificación a corto plazo
    ("Visitó página de producto: +10", 10)    # Consultó el sitio o ficha informativa del curso
]

# Tipos o modalidades académicas permitidas al dar de alta un curso en el catálogo
TIPOS_CURSO = ['Curso', 'Diplomado', 'Taller', 'Certificación', 'Seminario']

# Opciones predefinidas de descuento aplicables al registrar una venta
DESCUENTOS_DISPONIBLES = ['Sin descuento', '10%', '15%', '20%', '25%', '30%', '50%', '100%']

# Roles de acceso permitidos en la tabla usuarios (controlan permisos en web y escritorio)
PERFILES_USUARIO = ['administrador', 'directivo', 'asesor', 'contador', 'cursos']

# Diccionario de regiones AMPI (clave: número y nombre de región; valor: lista de secciones/ciudades)
SECCIONES_AMPI = {
    "1 - BAJA CALIFORNIA": [
        "ENSENADA", "MEXICALI", "PLAYAS DEL ROSARITO", "SAN FELIPE BAJA CALIFORNIA",
        "TIJUANA", "TECATE", "SAN QUINTÍN"
    ],
    "2 - SONORA CENTRO": [
        "GUAYMAS - SAN CARLOS", "NOGALES", "HERMOSILLO", "PUERTO PEÑASCO"
    ],
    "3 - CHIHUAHUA": [
        "CHIHUAHUA", "CD. CUAUHTÉMOC", "CD. JUÁREZ", "HIDALGO DEL PARRAL",
        "NOROESTE DE CHIHUAHUA"
    ],
    "4 - NORTE NORESTE": [
        "MONTERREY", "MATAMOROS", "NUEVO LAREDO", "REYNOSA", "TAMPICO", "CD. VICTORIA"
    ],
    "5 - REGIÓN 5": [
        "LAGUNA", "MONCLOVA", "SALTILLO", "PIEDRAS NEGRAS", "DURANGO", "GÓMEZ LERDO"
    ],
    "6 - PACÍFICO NORTE": [
        "LA PAZ, B.C.S.", "LOS CABOS", "CULIACÁN", "LOS MOCHIS", "MAZATLÁN"
    ],
    "7 - CENTRAL": [
        "AGUASCALIENTES", "SAN LUIS POTOSÍ", "ZACATECAS", "ALTIPLANO POTOSINO"
    ],
    "8 - QUERÉTARO": [
        "METROPOLITANA DE COLÓN", "QUERÉTARO", "SAN JUAN DEL RÍO", "MUNICIPIOS MÁGICOS"
    ],
    "9 - MICHOACÁN": [
        "MORELIA", "URUAPAN", "ZAMORA", "LA PIEDAD", "LÁZARO CÁRDENAS"
    ],
    "10 - OCCIDENTE": [
        "COLIMA", "GUADALAJARA", "MANZANILLO - COSTALEGRE", "PUERTO VALLARTA",
        "CHAPALA", "TEPATITLÁN"
    ],
    "11 - NAYARIT": [
        "TEPIC", "RIVIERA NAYARITA", "COMPOSTELA", "CABO BAHÍA SUR"
    ],
    "12 - GUANAJUATO": [
        "CELAYA", "GUANAJUATO CAPITAL", "IRAPUATO", "LEÓN", "SAN MIGUEL DE ALLENDE",
        "SALAMANCA", "DOLORES HIDALGO"
    ],
    "13 - ORIENTE": [
        "CIUDAD DE PUEBLA", "CIUDAD DE TLAXCALA", "PACHUCA REGIONAL", "TULA METROPOLITANA"
    ],
    "14 - VALLE DE MÉXICO": [
        "CIUDAD DE MÉXICO", "CUERNAVACA"
    ],
    "15 - ESTADO DE MÉXICO": [
        "METROPOLITANA DEL ESTADO DE MÉXICO (MEM)", "NORESTE DEL VALLE DE MÉXICO (NOVA)",
        "HUIXQUILUCAN", "ZONA ESMERALDA", "TOLUCA METROPOLITANA", "VALLE DE BRAVO",
        "VALLE DE ANÁHUAC", "IXTAPAN DE LA SAL", "ATLACOMULCO DE FABELA"
    ],
    "16 - ISTMO": [
        "COATZACOALCOS - MINATITLÁN", "OAXACA DE JUÁREZ", "VERACRUZ", "CORREDOR PACÍFICO SUR"
    ],
    "17 - CHIAPAS": [
        "SAN CRISTÓBAL DE LAS CASAS", "TUXTLA GUTIÉRREZ", "TAPACHULA"
    ],
    "18 - SURESTE": [
        "CAMPECHE", "CARMELITA", "VILLAHERMOSA"
    ],
    "19 - GUERRERO": [
        "ACAPULCO", "CHILPANCINGO", "IXTAPA ZIHUATANEJO"
    ],
    "20 - PENÍNSULA": [
        "CANCÚN", "CARIBE MAYA - CHETUMAL", "COZUMEL", "MÉRIDA", "PLAYA DEL CARMEN",
        "PUERTO MORELOS", "TULUM", "BACALAR"
    ]

    
}

# Configuración del servidor SMTP saliente para envío de constancias y facturas por correo electrónico
SMTP_CONFIG = {
    "host": os.environ.get("SMTP_HOST", "smtp.gmail.com"),
    "port": int(os.environ.get("SMTP_PORT", 587)),
    "user": os.environ.get("SMTP_USER", "tu_correo@ccievirtual.org"),
    "password": os.environ.get("SMTP_PASSWORD", ""),
    "from_name": os.environ.get("SMTP_FROM_NAME", "CCIE - Centro de Capacitación")
}

