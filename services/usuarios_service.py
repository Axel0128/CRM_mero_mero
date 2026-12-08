"""
Servicio de lógica de negocio para Usuarios y Credenciales Corporativas:
Altas, edición, eliminación, consulta de vendedores y asignación de metas (0% Tkinter).
"""
from utils.helpers import validar_email

PUESTO_POR_PERFIL = {
    'administrador': 'Administrador (Pruebas)',
    'directivo': 'Directivo CCIE',
    'asesor': 'Asesor Inmobiliario',
    'contador': 'Contador / Facturación',
    'cursos': 'Coordinación de Cursos'
}


def _calcular_iniciales(nombre):
    partes = (nombre or 'US').strip().split()
    if len(partes) > 1:
        return (partes[0][0] + partes[1][0]).upper()
    return (nombre or 'US')[:2].upper()


class UsuariosService:
    def __init__(self, db_manager):
        self.db = db_manager

    def obtener_usuarios(self):
        return self.db.fetch_all_dict("SELECT * FROM usuarios ORDER BY nombre")

    def obtener_usuarios_web(self):
        """Devuelve la lista de usuarios con sus datos de credencial y fecha de registro."""
        usuarios = self.db.fetch_all_dict("""
            SELECT id, nombre, email, perfil, meta_ventas,
                   COALESCE(puesto, '') as puesto,
                   COALESCE(telefono, '') as telefono,
                   COALESCE(telefono_empresa, '') as telefono_empresa,
                   COALESCE(foto_archivo, '') as foto_archivo,
                   DATE_FORMAT(fecha_registro, '%d/%m/%Y') as fecha_registro_fmt
            FROM usuarios
            ORDER BY id DESC
        """)

        for u in usuarios:
            u['iniciales'] = _calcular_iniciales(u.get('nombre'))
            u['codigo_credencial'] = f"CCIE-2026-{u['id']:03d}"
            u['meta_ventas'] = float(u.get('meta_ventas') or 0.0)
            u['puesto_mostrar'] = u['puesto'] or PUESTO_POR_PERFIL.get(u.get('perfil'), 'Colaborador CCIE')
            u['credencial_completa'] = bool(
                u.get('nombre') and u.get('email') and u.get('puesto')
                and u.get('telefono') and u.get('telefono_empresa') and u.get('foto_archivo')
            )

        return usuarios

    def obtener_credencial_por_id(self, usuario_id):
        """Devuelve todos los campos formateados para la credencial digital, PNG, PDF y vCard."""
        u = self.db.fetch_one_dict("""
            SELECT id, nombre, email, perfil,
                   COALESCE(puesto, '') as puesto,
                   COALESCE(telefono, '') as telefono,
                   COALESCE(telefono_empresa, '') as telefono_empresa,
                   COALESCE(foto_archivo, '') as foto_archivo
            FROM usuarios
            WHERE id = ?
        """, (usuario_id,))
        if not u:
            return None

        perfil = (u.get('perfil') or 'asesor').lower()
        return {
            'id': u['id'],
            'nombre': u['nombre'],
            'iniciales': _calcular_iniciales(u['nombre']),
            'email': u['email'],
            'perfil': perfil,
            'puesto': u['puesto'] or PUESTO_POR_PERFIL.get(perfil, 'Colaborador CCIE'),
            'puesto_raw': u['puesto'],
            'telefono': u['telefono'],
            'telefono_empresa': u['telefono_empresa'],
            'foto_archivo': u['foto_archivo'],
            'empresa': 'CCIE',
            'codigo_credencial': f"CCIE-2026-{u['id']:03d}",
            'credencial_completa': bool(
                u['nombre'] and u['email'] and u['puesto']
                and u['telefono'] and u['telefono_empresa'] and u['foto_archivo']
            )
        }

    def obtener_vendedores(self):
        return self.db.fetch_all_dict(
            "SELECT id, nombre, perfil FROM usuarios WHERE perfil IN ('asesor', 'directivo', 'administrador')"
        )

    def obtener_usuario_por_id(self, usuario_id):
        return self.db.fetch_one_dict("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))

    def crear_usuario(self, data, exigir_credencial=False):
        nombre = (data.get('nombre') or '').strip()
        email = (data.get('email') or '').strip()
        contrasena = (data.get('contrasena') or '').strip()
        perfil = (data.get('perfil') or 'asesor').strip().lower()

        puesto = (data.get('puesto') or '').strip()
        telefono = (data.get('telefono') or '').strip()
        telefono_empresa = (data.get('telefono_empresa') or '').strip()
        foto_archivo = (data.get('foto_archivo') or '').strip() or None

        if not nombre or not email or not contrasena:
            raise ValueError("Nombre, correo y contraseña son obligatorios.")

        if exigir_credencial:
            faltantes = []
            if not puesto:
                faltantes.append("puesto")
            if not telefono:
                faltantes.append("número de teléfono")
            if not telefono_empresa:
                faltantes.append("teléfono de la empresa")
            if not foto_archivo:
                faltantes.append("foto de perfil")
            if faltantes:
                raise ValueError(
                    "Para dar de alta un usuario debes completar todos los datos de su credencial: "
                    + ", ".join(faltantes) + "."
                )

        if not validar_email(email):
            raise ValueError("Correo electrónico inválido.")

        existente = self.db.fetch_one("SELECT id FROM usuarios WHERE email = ?", (email,))
        if existente:
            raise ValueError("Ya existe un usuario registrado con ese correo electrónico.")

        self.db.execute_query("""
            INSERT INTO usuarios
            (nombre, email, contrasena, perfil, puesto, telefono, telefono_empresa, foto_archivo)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            nombre, email, contrasena, perfil,
            puesto or None, telefono or None, telefono_empresa or None, foto_archivo
        ))

    def actualizar_usuario(self, usuario_id, data, exigir_credencial=False):
        nombre = (data.get('nombre') or '').strip()
        email = (data.get('email') or '').strip()
        contrasena = (data.get('contrasena') or '').strip()
        perfil = (data.get('perfil') or 'asesor').strip().lower()

        puesto = (data.get('puesto') or '').strip()
        telefono = (data.get('telefono') or '').strip()
        telefono_empresa = (data.get('telefono_empresa') or '').strip()
        foto_nueva = (data.get('foto_archivo') or '').strip() or None

        if not nombre or not email:
            raise ValueError("Nombre y correo son obligatorios.")

        if exigir_credencial:
            faltantes = []
            if not puesto:
                faltantes.append("puesto")
            if not telefono:
                faltantes.append("número de teléfono")
            if not telefono_empresa:
                faltantes.append("teléfono de la empresa")
            if faltantes:
                raise ValueError(
                    "Debes completar los datos obligatorios de la credencial: " + ", ".join(faltantes) + "."
                )

        if not validar_email(email):
            raise ValueError("Correo electrónico inválido.")

        duplicado = self.db.fetch_one(
            "SELECT id FROM usuarios WHERE email = ? AND id != ?",
            (email, usuario_id)
        )
        if duplicado:
            raise ValueError("Ya existe otro usuario registrado con ese correo electrónico.")

        query = """
            UPDATE usuarios
            SET nombre=?, email=?, perfil=?, puesto=?, telefono=?, telefono_empresa=?
        """
        params = [
            nombre, email, perfil,
            puesto or None, telefono or None, telefono_empresa or None
        ]

        if foto_nueva:
            query += ", foto_archivo=?"
            params.append(foto_nueva)

        if contrasena:
            query += ", contrasena=?"
            params.append(contrasena)

        query += " WHERE id=?"
        params.append(usuario_id)

        self.db.execute_query(query, tuple(params))

    def eliminar_usuario(self, usuario_id):
        self.db.execute_query("DELETE FROM usuarios WHERE id = ?", (usuario_id,))

    def obtener_meta_general(self):
        row = self.db.fetch_one("SELECT meta_ventas FROM usuarios LIMIT 1")
        return float(row[0]) if row and row[0] else 0.0

    def definir_meta_general(self, nueva_meta):
        monto = float(nueva_meta or 0.0)
        self.db.execute_query("UPDATE usuarios SET meta_ventas = ?", (monto,))
