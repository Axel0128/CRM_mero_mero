"""
Servicio de lógica de negocio para Usuarios:
Altas, edición, eliminación, consulta de vendedores y asignación de metas (0% Tkinter).
"""
from utils.helpers import validar_email


class UsuariosService:
    def __init__(self, db_manager):
        self.db = db_manager

    def obtener_usuarios(self):
        return self.db.fetch_all_dict("SELECT * FROM usuarios ORDER BY nombre")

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
        perfil = data.get('perfil') or 'asesor'

        if not nombre or not email or not contrasena:
            raise ValueError("Todos los campos son obligatorios")

        if not validar_email(email):
            raise ValueError("Correo electrónico inválido")

        self.db.execute_query("""
            INSERT INTO usuarios (nombre, email, contrasena, perfil)
            VALUES (?, ?, ?, ?)
        """, (nombre, email, contrasena, perfil))

    def actualizar_usuario(self, usuario_id, data):
        nombre = (data.get('nombre') or '').strip()
        email = (data.get('email') or '').strip()
        contrasena = (data.get('contrasena') or '').strip()
        perfil = data.get('perfil') or 'asesor'

        if not nombre or not email:
            raise ValueError("Nombre y correo son obligatorios")

        if not validar_email(email):
            raise ValueError("Correo electrónico inválido")

        query = "UPDATE usuarios SET nombre=?, email=?, perfil=?"
        params = [nombre, email, perfil]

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

