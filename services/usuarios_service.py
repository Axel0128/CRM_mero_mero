"""
Servicio de lógica de negocio para Usuarios, Accesos y Licencias:
Altas, edición, suspensión/reactivación, eliminación, consulta de vendedores y asignación de metas (0% Tkinter).
"""
from utils.helpers import validar_email


class UsuariosService:
    def __init__(self, db_manager):
        self.db = db_manager

    def obtener_usuarios(self):
        return self.db.fetch_all_dict("SELECT * FROM usuarios ORDER BY nombre")

    def obtener_usuarios_web(self):
        """Devuelve la lista de usuarios con metadatos de licencia, vigencia, estado e iniciales para la vista web."""
        usuarios = self.db.fetch_all_dict("""
            SELECT id, nombre, email, perfil, meta_ventas,
                   COALESCE(tipo_licencia, 'Anual Pro') as tipo_licencia,
                   DATE_FORMAT(vigencia_licencia, '%Y-%m-%d') as vigencia_iso,
                   DATE_FORMAT(vigencia_licencia, '%d/%m/%Y') as vigencia_fmt,
                   COALESCE(estado_acceso, 'Activa') as estado_acceso,
                   DATE_FORMAT(fecha_registro, '%d/%m/%Y') as fecha_registro_fmt
            FROM usuarios
            ORDER BY id DESC
        """)

        for u in usuarios:
            partes = (u.get('nombre') or 'US').strip().split()
            if len(partes) > 1:
                u['iniciales'] = (partes[0][0] + partes[1][0]).upper()
            else:
                u['iniciales'] = (u.get('nombre') or 'US')[:2].upper()
            u['codigo_licencia'] = f"LIC-2026-{u['id']:03d}"
            u['vigencia_mostrar'] = u['vigencia_fmt'] or 'Sin vencimiento'
            u['meta_ventas'] = float(u.get('meta_ventas') or 0.0)

        return usuarios

    def obtener_vendedores(self):
        return self.db.fetch_all_dict(
            "SELECT id, nombre FROM usuarios WHERE perfil IN ('asesor', 'directivo', 'administrador')"
        )

    def obtener_usuario_por_id(self, usuario_id):
        return self.db.fetch_one_dict("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))

    def crear_usuario(self, data):
        nombre = (data.get('nombre') or '').strip()
        email = (data.get('email') or '').strip()
        contrasena = (data.get('contrasena') or '').strip()
        perfil = (data.get('perfil') or 'asesor').strip().lower()
        tipo_licencia = (data.get('tipo_licencia') or 'Anual Pro').strip()
        vigencia_licencia = (data.get('vigencia_licencia') or '').strip() or None
        estado_acceso = (data.get('estado_acceso') or 'Activa').strip()

        if not nombre or not email or not contrasena:
            raise ValueError("Todos los campos obligatorios deben completarse (nombre, correo y contraseña)")

        if not validar_email(email):
            raise ValueError("Correo electrónico inválido")

        existente = self.db.fetch_one("SELECT id FROM usuarios WHERE email = ?", (email,))
        if existente:
            raise ValueError("Ya existe un usuario registrado con ese correo electrónico")

        self.db.execute_query("""
            INSERT INTO usuarios (nombre, email, contrasena, perfil, tipo_licencia, vigencia_licencia, estado_acceso)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (nombre, email, contrasena, perfil, tipo_licencia, vigencia_licencia, estado_acceso))

    def actualizar_usuario(self, usuario_id, data):
        nombre = (data.get('nombre') or '').strip()
        email = (data.get('email') or '').strip()
        contrasena = (data.get('contrasena') or '').strip()
        perfil = (data.get('perfil') or 'asesor').strip().lower()
        tipo_licencia = (data.get('tipo_licencia') or 'Anual Pro').strip()
        vigencia_licencia = (data.get('vigencia_licencia') or '').strip() or None
        estado_acceso = (data.get('estado_acceso') or 'Activa').strip()

        if not nombre or not email:
            raise ValueError("Nombre y correo son obligatorios")

        if not validar_email(email):
            raise ValueError("Correo electrónico inválido")

        query = """
            UPDATE usuarios
            SET nombre=?, email=?, perfil=?, tipo_licencia=?, vigencia_licencia=?, estado_acceso=?
        """
        params = [nombre, email, perfil, tipo_licencia, vigencia_licencia, estado_acceso]

        if contrasena:
            query += ", contrasena=?"
            params.append(contrasena)

        query += " WHERE id=?"
        params.append(usuario_id)

        self.db.execute_query(query, tuple(params))

    def alternar_estado_acceso(self, usuario_id):
        u = self.obtener_usuario_por_id(usuario_id)
        if not u:
            raise ValueError("Usuario no encontrado")
        estado_actual = u.get('estado_acceso') or 'Activa'
        nuevo_estado = 'Suspendida' if estado_actual == 'Activa' else 'Activa'
        self.db.execute_query(
            "UPDATE usuarios SET estado_acceso = ? WHERE id = ?",
            (nuevo_estado, usuario_id)
        )
        return nuevo_estado

    def eliminar_usuario(self, usuario_id):
        self.db.execute_query("DELETE FROM usuarios WHERE id = ?", (usuario_id,))

    def obtener_meta_general(self):
        row = self.db.fetch_one("SELECT meta_ventas FROM usuarios LIMIT 1")
        return float(row[0]) if row and row[0] else 0.0

    def definir_meta_general(self, nueva_meta):
        monto = float(nueva_meta or 0.0)
        self.db.execute_query("UPDATE usuarios SET meta_ventas = ?", (monto,))
