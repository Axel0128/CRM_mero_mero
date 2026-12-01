"""
Servicio de autenticación, sesión activa, roles y permisos (0% Tkinter).
"""


class AuthService:
    def __init__(self, db_manager):
        self.db = db_manager
        self.current_user = None
        self.current_user_profile = None

    def login(self, email, password):
        user = self.db.fetch_one_dict(
            "SELECT id, nombre, email, perfil FROM usuarios WHERE email = ? AND contrasena = ?",
            (email, password)
        )
        if user:
            self.current_user = user
            self.current_user_profile = user['perfil']
            return True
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

