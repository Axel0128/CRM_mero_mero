"""
Servicio de autenticación, sesión activa, roles y permisos (0% Tkinter).
"""


class AuthService:
    def __init__(self, db_manager):
        self.db = db_manager
        self.current_user = None
        self.current_user_profile = None
        self.last_error = None

    def login(self, email, password):
        self.last_error = None
        user = self.db.fetch_one_dict(
            """SELECT id, nombre, email, perfil, puesto, telefono, telefono_empresa, foto_archivo
               FROM usuarios WHERE email = ? AND contrasena = ?""",
            (email, password)
        )
        if not user:
            # Fallback por si alguna BD antigua aún no tuviera las columnas de credencial
            user = self.db.fetch_one_dict(
                "SELECT id, nombre, email, perfil FROM usuarios WHERE email = ? AND contrasena = ?",
                (email, password)
            )
        if user:
            self.current_user = {
                'id': user['id'],
                'nombre': user['nombre'],
                'email': user['email'],
                'perfil': user['perfil'],
                'puesto': user.get('puesto') or '',
                'telefono': user.get('telefono') or '',
                'telefono_empresa': user.get('telefono_empresa') or '',
                'foto_archivo': user.get('foto_archivo') or ''
            }
            self.current_user_profile = user['perfil']
            return True

        self.last_error = "Correo o contraseña incorrectos"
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

    def is_accountant(self):
        return self.current_user_profile == "contador"

    def is_courses_manager(self):
        return self.current_user_profile == "cursos"
