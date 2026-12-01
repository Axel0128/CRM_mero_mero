"""
Configuración global del sistema CRM CCIE-AMPI.
Credenciales de BD, paleta de colores y constantes del dominio.
"""

# ==================== CREDENCIALES DE BASE DE DATOS ====================
SECRET_KEY = 'ccie_ampi_crm_secret_key_dev_2026'

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'crm_ccie'
}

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

# ==================== CATÁLOGOS Y CONSTANTES GLOBALES ====================
TIPOS_PROSPECTO = ['Afiliado', 'Asociado', 'No Asociado', 'CCIE']

ESTADOS_PROSPECTO = ['Nuevo', 'Contactado', 'En seguimiento', 'Negociación', 'Cerrado']

OPCIONES_EXPERIENCIA = [
    'Sin experiencia',
    'Principiante 1-5 años',
    'Intermedio 5-10 años',
    'Avanzado +10 años'
]

GRADOS_ESTUDIOS_CLIENTE = [
    'Primaria',
    'Secundaria',
    'Preparatoria',
    'Licenciatura',
    'Maestría',
    'Doctorado',
    'Otro'
]

ACCIONES_SEGUIMIENTO = [
    'Llamar',
    'WhatsApp',
    'Correo',
    'Reunión',
    'Enviar información',
    'Enviar cotización',
    'Dar seguimiento',
    'Sin acción pendiente (Finalizado)'
]

OPCIONES_SCORING = [
    ("Tiene presupuesto: +20", 20),
    ("Solicitó cotización: +25", 25),
    ("Respondió WhatsApp: +10", 10),
    ("Tiene necesidad inmediata: +20", 20),
    ("Visitó página de producto: +10", 10)
]

TIPOS_CURSO = ['Curso', 'Diplomado', 'Taller', 'Certificación', 'Seminario']

DESCUENTOS_DISPONIBLES = ['Sin descuento', '10%', '15%', '20%', '25%', '30%', '50%', '100%']

PERFILES_USUARIO = ['administrador', 'directivo', 'asesor']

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

