"""
Router de base de datos con Entorno Sandbox aislado para el rol Administrador.
- Producción (`crm_ccie`): usada por Directivo, Asesor, Contador, Cursos y Login.
- Pruebas (`crm_ccie_pruebas`): usada automáticamente por el rol Administrador para hacer
  pruebas de funcionalidad sin afectar ni contaminar los datos reales del sistema.
"""
import mysql.connector
from flask import has_request_context, session

from config import DB_CONFIG
from database import DatabaseManager

TABLAS_CRM = [
    "usuarios",
    "cursos",
    "prospectos",
    "clientes",
    "ventas",
    "cursos_tomados",
    "constancias",
    "facturas",
    "agenda_eventos",
]


class SandboxDatabaseRouter:
    """Enruta consultas a `crm_ccie` (producción) o `crm_ccie_pruebas` (sandbox del administrador)."""

    def __init__(self, prod_db_name=None, sandbox_db_name=None):
        self.prod_db_name = prod_db_name or DB_CONFIG["database"]
        self.sandbox_db_name = sandbox_db_name or f"{self.prod_db_name}_pruebas"

        self._asegurar_bd_sandbox()
        self.prod_db = DatabaseManager(db_name=self.prod_db_name, init_schema=True)
        self.sandbox_db = DatabaseManager(db_name=self.sandbox_db_name, init_schema=True)

        # Si el sandbox recién se creó vacío, cargamos una copia inicial desde producción
        if self._sandbox_esta_inicial():
            try:
                self.clonar_produccion_a_sandbox()
            except Exception as e:
                print(f"Aviso: no se pudo clonar copia inicial al sandbox: {e}")

    def _asegurar_bd_sandbox(self):
        conn = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
        )
        cursor = conn.cursor()
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{self.sandbox_db_name}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        conn.commit()
        cursor.close()
        conn.close()

    def _sandbox_esta_inicial(self):
        """Devuelve True si el sandbox está recién inicializado (sin prospectos, clientes ni ventas)."""
        p = self.sandbox_db.fetch_one("SELECT COUNT(*) FROM prospectos")
        c = self.sandbox_db.fetch_one("SELECT COUNT(*) FROM clientes")
        v = self.sandbox_db.fetch_one("SELECT COUNT(*) FROM ventas")
        u = self.sandbox_db.fetch_one("SELECT COUNT(*) FROM usuarios")
        prod_p = self.prod_db.fetch_one("SELECT COUNT(*) FROM prospectos")
        prod_c = self.prod_db.fetch_one("SELECT COUNT(*) FROM clientes")
        return (
            (p[0] if p else 0) == 0
            and (c[0] if c else 0) == 0
            and (v[0] if v else 0) == 0
            and (u[0] if u else 0) <= 1
            and ((prod_p[0] if prod_p else 0) > 0 or (prod_c[0] if prod_c else 0) > 0)
        )

    def es_modo_sandbox(self):
        """Indica si la petición actual corresponde a una sesión de Administrador operando en Sandbox.
        El Administrador inicia siempre en Sandbox por seguridad y puede alternar a Producción con el switch."""
        if not has_request_context():
            return False
        user = session.get("user")
        if not user or user.get("perfil") != "administrador":
            return False
        return session.get("admin_entorno", "sandbox") != "produccion"

    def es_admin_en_produccion(self):
        """Indica si el Administrador activó el switch para trabajar directamente en la BD real (Producción)."""
        if not has_request_context():
            return False
        user = session.get("user")
        return bool(
            user
            and user.get("perfil") == "administrador"
            and session.get("admin_entorno", "sandbox") == "produccion"
        )

    def _active_db(self):
        return self.sandbox_db if self.es_modo_sandbox() else self.prod_db

    # ==================== MÉTODOS COMPATIBLES CON DatabaseManager ====================
    @property
    def connection(self):
        return self._active_db().connection

    def execute_query(self, query, params=None):
        return self._active_db().execute_query(query, params)

    def fetch_all(self, query, params=None):
        return self._active_db().fetch_all(query, params)

    def fetch_one(self, query, params=None):
        return self._active_db().fetch_one(query, params)

    def fetch_all_dict(self, query, params=None):
        return self._active_db().fetch_all_dict(query, params)

    def fetch_one_dict(self, query, params=None):
        return self._active_db().fetch_one_dict(query, params)

    def close(self):
        self.prod_db.close()
        self.sandbox_db.close()

    # ==================== OPERACIONES DE CONTROL DEL SANDBOX ====================
    def sincronizar_admin_en_sandbox(self, admin_id):
        """Garantiza que la cuenta de administrador autenticada exista también en `crm_ccie_pruebas`."""
        u_prod = self.prod_db.fetch_one_dict("SELECT * FROM usuarios WHERE id = ?", (admin_id,))
        if not u_prod:
            return

        existe = self.sandbox_db.fetch_one("SELECT id FROM usuarios WHERE id = ?", (admin_id,))
        if not existe:
            self.sandbox_db.execute_query(
                """
                INSERT INTO usuarios
                (id, nombre, email, contrasena, perfil, meta_ventas, puesto, telefono, telefono_empresa, foto_archivo)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    u_prod["id"],
                    u_prod["nombre"],
                    u_prod["email"],
                    u_prod["contrasena"],
                    u_prod["perfil"],
                    u_prod.get("meta_ventas") or 0,
                    u_prod.get("puesto"),
                    u_prod.get("telefono"),
                    u_prod.get("telefono_empresa"),
                    u_prod.get("foto_archivo"),
                ),
            )

    def clonar_produccion_a_sandbox(self):
        """
        Copia una fotografía completa de `crm_ccie` hacia `crm_ccie_pruebas` sin modificar producción.
        Usa conexión dedicada con autocommit y DELETE FROM (evita bloqueos Metadata Lock de TRUNCATE).
        """
        # Liberar cualquier transacción pendiente en las conexiones persistentes
        for mgr in (self.prod_db, self.sandbox_db):
            try:
                if mgr.connection and mgr.connection.is_connected():
                    mgr.connection.commit()
            except Exception:
                pass

        conn = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=self.sandbox_db_name,
            autocommit=True,
        )
        cursor = conn.cursor(buffered=True)
        try:
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
            for tabla in reversed(TABLAS_CRM):
                cursor.execute(f"DELETE FROM `{self.sandbox_db_name}`.`{tabla}`")

            for tabla in TABLAS_CRM:
                cursor.execute(f"SHOW COLUMNS FROM `{self.prod_db_name}`.`{tabla}`")
                cols_prod = [r[0] for r in cursor.fetchall()]
                cursor.execute(f"SHOW COLUMNS FROM `{self.sandbox_db_name}`.`{tabla}`")
                cols_sand = [r[0] for r in cursor.fetchall()]
                comunes = [c for c in cols_sand if c in cols_prod]
                if not comunes:
                    continue
                cols_sql = ", ".join(f"`{c}`" for c in comunes)
                cursor.execute(
                    f"INSERT INTO `{self.sandbox_db_name}`.`{tabla}` ({cols_sql}) "
                    f"SELECT {cols_sql} FROM `{self.prod_db_name}`.`{tabla}`"
                )
        finally:
            try:
                cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
            except Exception:
                pass
            cursor.close()
            conn.close()

    def vaciar_sandbox(self, admin_id=None, conservar_cursos=True):
        """
        Limpia todos los datos de prueba en `crm_ccie_pruebas` dejando el entorno listo desde cero.
        Nunca toca la base de datos de producción (`crm_ccie`) ni usa TRUNCATE bloqueante.
        """
        for mgr in (self.prod_db, self.sandbox_db):
            try:
                if mgr.connection and mgr.connection.is_connected():
                    mgr.connection.commit()
            except Exception:
                pass

        tablas_vaciar = [
            "facturas",
            "constancias",
            "cursos_tomados",
            "ventas",
            "clientes",
            "prospectos",
            "agenda_eventos",
        ]
        if not conservar_cursos:
            tablas_vaciar.append("cursos")

        conn = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=self.sandbox_db_name,
            autocommit=True,
        )
        cursor = conn.cursor(buffered=True)
        try:
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
            for tabla in tablas_vaciar:
                cursor.execute(f"DELETE FROM `{self.sandbox_db_name}`.`{tabla}`")

            if admin_id:
                cursor.execute("DELETE FROM usuarios WHERE id != %s", (admin_id,))
        finally:
            try:
                cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
            except Exception:
                pass
            cursor.close()
            conn.close()

        if admin_id:
            self.sincronizar_admin_en_sandbox(admin_id)
