import os
import secrets
import time
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.utils import secure_filename

from config import (
    SECRET_KEY,
    GRADOS_ESTUDIOS_CLIENTE,
    TIPOS_CURSO,
    TIPOS_PROSPECTO,
    ESTADOS_PROSPECTO,
    OPCIONES_EXPERIENCIA,
    ACCIONES_SEGUIMIENTO,
    OPCIONES_SCORING,
    SECCIONES_AMPI,
    PERFILES_USUARIO,
    SMTP_CONFIG,
)
from services.sandbox_db import SandboxDatabaseRouter
from services.auth_service import AuthService
from services.prospectos_service import ProspectosService
from services.clientes_service import ClientesService
from services.cursos_service import CursosService
from services.usuarios_service import UsuariosService
from services.dashboard_service import DashboardService
from services.ventas_service import VentasService
from services.administracion_service import AdministracionService, OPCIONES_SCORING_CLIENTES

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)
app.secret_key = os.environ.get("CRM_SECRET_KEY") or SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = bool(os.environ.get("CRM_SECRET_KEY"))

# Cada arranque del servidor genera un identificador único que invalida cookies de sesiones anteriores
if os.environ.get("CRM_BOOT_ID"):
    SERVER_BOOT_ID = os.environ["CRM_BOOT_ID"]
elif os.environ.get("CRM_SECRET_KEY"):
    SERVER_BOOT_ID = "prod"
else:
    os.environ["CRM_BOOT_ID"] = secrets.token_hex(16)
    SERVER_BOOT_ID = os.environ["CRM_BOOT_ID"]

SESSION_TIMEOUT_SECONDS = int(os.environ.get("CRM_SESSION_TIMEOUT", 60 * 60 * 2))  # 2 horas de inactividad

# Carpetas donde se guardan las imágenes subidas (banners de cursos y fotos de credenciales)
CARPETA_BANNERS = os.path.join(app.root_path, "static", "uploads", "banners")
CARPETA_FOTOS = os.path.join(app.root_path, "static", "uploads", "fotos")
os.makedirs(CARPETA_BANNERS, exist_ok=True)
os.makedirs(CARPETA_FOTOS, exist_ok=True)
EXTENSIONES_IMAGEN = {".png", ".jpg", ".jpeg", ".webp", ".svg"}
EXTENSIONES_FOTO = {".png", ".jpg", ".jpeg", ".webp"}

# ==================== GRUPOS DE PERMISOS POR ROL (5 LOGINS) ====================
# - administrador : Acceso total con switch entre Sandbox aislado (`*_pruebas`) y Producción real
# - directivo     : Producción real (`crm_ccie`) con acceso y edición total
# - asesor        : Cartera propia (prospectos, clientes, clasificaciones, ventas, constancias/facturas propias, cursos lectura, mi dashboard)
# - contador      : Facturación CFDI completa, ventas consulta/CSV, clientes fiscal (solo lectura), dashboard financiero, calendario
# - cursos        : Catálogo de cursos completo (CRUD), constancias completo, clientes/alumnos consulta, calendario
ROLES_DIRECCION = ("administrador", "directivo")
ROLES_COMERCIALES = ("administrador", "directivo", "asesor")
ROLES_CLIENTES_VER = ("administrador", "directivo", "asesor", "contador", "cursos")
ROLES_CLIENTES_EDIT = ("administrador", "directivo", "asesor")
ROLES_VENTAS_VER = ("administrador", "directivo", "asesor", "contador")
ROLES_VENTAS_REGISTRAR = ("administrador", "directivo", "asesor")
ROLES_CURSOS_VER = ("administrador", "directivo", "asesor", "cursos")
ROLES_CURSOS_EDIT = ("administrador", "directivo", "cursos")
ROLES_CONSTANCIAS_VER = ("administrador", "directivo", "asesor", "cursos")
ROLES_CONSTANCIAS_EDIT = ("administrador", "directivo", "cursos")
ROLES_FACTURACION_VER = ("administrador", "directivo", "asesor", "contador")
ROLES_FACTURACION_SOLICITAR = ("administrador", "directivo", "asesor", "contador")
ROLES_FACTURACION_TIMBRAR = ("administrador", "directivo", "contador")
ROLES_DASHBOARD = ("administrador", "directivo", "asesor", "contador")


def _guardar_foto_usuario(archivo):
    """Valida y guarda la foto de perfil/credencial de un usuario en static/uploads/fotos/."""
    if not archivo or not archivo.filename:
        return None
    nombre_seguro = secure_filename(archivo.filename)
    ext = os.path.splitext(nombre_seguro)[1].lower()
    if ext not in EXTENSIONES_FOTO:
        raise ValueError("La foto de credencial debe ser una imagen PNG, JPG, JPEG o WEBP.")
    nombre_final = f"foto_{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{nombre_seguro}"
    archivo.save(os.path.join(CARPETA_FOTOS, nombre_final))
    return nombre_final


def _verificar_acceso(roles_permitidos=None):
    """Devuelve una redirección si no hay sesión o si el perfil no tiene permiso; None si puede continuar."""
    if "user" not in session:
        return redirect(url_for("login"))
    if roles_permitidos is not None and session["user"].get("perfil") not in roles_permitidos:
        flash("No tienes permisos para acceder a esa sección.", "warning")
        return redirect(url_for("inicio"))
    return None


# ==================== CONEXIÓN ROUTER (PRODUCCIÓN + SANDBOX ADMIN) ====================
db = SandboxDatabaseRouter()
auth_service = AuthService(db.prod_db)              # El login siempre valida contra la BD real `crm_ccie`
prospectos_service = ProspectosService(db)
clientes_service = ClientesService(db)
cursos_service = CursosService(db)
usuarios_service = UsuariosService(db)
dashboard_service = DashboardService(db)
ventas_service = VentasService(db)
admin_service = AdministracionService(db)


@app.context_processor
def inyectar_contexto_global():
    """Expone a todas las plantillas el entorno activo del Administrador (Sandbox vs Producción)."""
    return {
        "es_modo_sandbox": db.es_modo_sandbox(),
        "es_admin_produccion": db.es_admin_en_produccion(),
        "perfiles_disponibles": PERFILES_USUARIO,
    }


@app.before_request
def _validar_sesion_activa():
    """Descarta cookies heredadas de ejecuciones pasadas o expiradas por inactividad."""
    if request.endpoint == "static":
        return
    if "user" in session:
        ahora = int(time.time())
        boot_ok = session.get("boot_id") == SERVER_BOOT_ID
        ultima = session.get("last_activity") or 0
        inactiva = (ahora - ultima) > SESSION_TIMEOUT_SECONDS
        if not boot_ok or inactiva:
            session.clear()
            return
        session["last_activity"] = ahora


@app.after_request
def _evitar_cache_sesion(response):
    """Evita que el navegador muestre páginas cacheadas de otra cuenta al volver atrás o reabrir."""
    if request.endpoint != "static":
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response


# ==================== LOGIN Y SESIÓN ====================
@app.route("/", methods=["GET"])
def raiz():
    if "user" in session:
        return redirect(url_for("inicio"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect(url_for("inicio"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        if auth_service.login(email, password):
            usuario = auth_service.get_current_user()
            session.clear()
            session.permanent = False
            session["user"] = usuario
            session["boot_id"] = SERVER_BOOT_ID
            session["last_activity"] = int(time.time())
            if usuario.get("perfil") == "administrador":
                # Por seguridad, el Administrador siempre inicia en Modo Pruebas (Sandbox)
                session["admin_entorno"] = "sandbox"
                db.sincronizar_admin_en_sandbox(usuario["id"])
            return redirect(url_for("inicio"))
        else:
            flash(auth_service.last_error or "Correo o contraseña incorrectos")

    return render_template("login.html")


# ==================== CONTROLES DEL ENTORNO SANDBOX / PRODUCCIÓN (SOLO ADMINISTRADOR) ====================
@app.route("/sandbox/entorno", methods=["POST"])
def cambiar_entorno_admin():
    guard = _verificar_acceso(("administrador",))
    if guard:
        return guard

    destino = request.form.get("entorno", "sandbox").strip().lower()
    if destino == "produccion":
        session["admin_entorno"] = "produccion"
        session.modified = True
        flash(
            "Modo Producción (BD real) activado: todos los cambios que realices ahora SÍ se guardan en el sistema real.",
            "warning"
        )
    else:
        session["admin_entorno"] = "sandbox"
        session.modified = True
        db.sincronizar_admin_en_sandbox(session["user"]["id"])
        flash(
            "Modo Pruebas (Sandbox) activado: tus cambios vuelven a estar aislados y no afectan la BD real.",
            "info"
        )

    destino_url = request.referrer or url_for("inicio")
    if "/credencial/" in destino_url:
        destino_url = url_for("inicio")
    return redirect(destino_url)
@app.route("/sandbox/clonar", methods=["POST"])
def sandbox_clonar():
    guard = _verificar_acceso(("administrador",))
    if guard:
        return guard

    try:
        db.clonar_produccion_a_sandbox()
        db.sincronizar_admin_en_sandbox(session["user"]["id"])
        flash("Se clonó una copia fresca de los datos reales al entorno de pruebas (Sandbox).", "success")
    except Exception as e:
        flash(f"Error al clonar datos al Sandbox: {e}", "danger")

    return redirect(request.referrer or url_for("inicio"))


@app.route("/sandbox/limpiar", methods=["POST"])
def sandbox_limpiar():
    guard = _verificar_acceso(("administrador",))
    if guard:
        return guard

    try:
        conservar_cursos = request.form.get("conservar_cursos", "1") == "1"
        db.vaciar_sandbox(admin_id=session["user"]["id"], conservar_cursos=conservar_cursos)
        flash("Entorno de pruebas (Sandbox) limpiado. El sistema real permanece intacto.", "info")
    except Exception as e:
        flash(f"Error al limpiar el Sandbox: {e}", "danger")

    return redirect(request.referrer or url_for("inicio"))


# ==================== PANTALLA DE INICIO (INDEX ADAPTADA A LOS 5 ROLES) ====================
@app.route("/inicio")
@app.route("/panel")
def inicio():
    guard = _verificar_acceso()
    if guard:
        return guard

    datos_inicio = dashboard_service.obtener_datos_inicio_web(session["user"])
    u_ref = datos_inicio.get("usuario")
    if u_ref:
        session["user"] = {
            "id": u_ref["id"],
            "nombre": u_ref["nombre"],
            "email": u_ref["email"],
            "perfil": u_ref["perfil"],
            "puesto": u_ref.get("puesto_raw", ""),
            "telefono": u_ref.get("telefono", ""),
            "telefono_empresa": u_ref.get("telefono_empresa", ""),
            "foto_archivo": u_ref.get("foto_archivo", "")
        }
        session.modified = True

    return render_template(
        "inicio.html",
        user=session["user"],
        datos=datos_inicio
    )


# ==================== SECCIÓN DE PROSPECTOS (ADMIN, DIRECTIVO, ASESOR) ====================
@app.route("/prospectos")
def prospectos():
    guard = _verificar_acceso(ROLES_COMERCIALES)
    if guard:
        return guard

    es_asesor = session["user"]["perfil"] == "asesor"
    vendedor_id = session["user"]["id"] if es_asesor else None

    lista_prospectos = prospectos_service.obtener_prospectos_web(vendedor_id)
    vendedores = usuarios_service.obtener_vendedores()

    return render_template(
        "prospectos.html",
        user=session["user"],
        prospectos=lista_prospectos,
        vendedores=vendedores,
        tipos_prospecto=TIPOS_PROSPECTO,
        estados_prospecto=[e for e in ESTADOS_PROSPECTO if e != "Cerrado"],
        opciones_experiencia=OPCIONES_EXPERIENCIA,
        acciones_seguimiento=ACCIONES_SEGUIMIENTO,
        opciones_scoring=OPCIONES_SCORING,
        secciones_ampi=SECCIONES_AMPI
    )


def _asesor_puede_tocar_prospecto(prospecto_id):
    if session["user"]["perfil"] != "asesor":
        return True
    p = prospectos_service.obtener_prospecto_por_id(prospecto_id)
    return bool(p and p.get("vendedor_id") == session["user"]["id"])


@app.route("/prospectos/crear", methods=["POST"])
def crear_prospecto():
    guard = _verificar_acceso(ROLES_COMERCIALES)
    if guard:
        return guard

    try:
        es_asesor = session["user"]["perfil"] == "asesor"
        vendedor_id = session["user"]["id"] if es_asesor else (request.form.get("vendedor_id") or None)
        if vendedor_id:
            vendedor_id = int(vendedor_id)

        fecha_nac_raw = request.form.get("fecha_nacimiento", "").strip()
        fecha_nac = None
        if fecha_nac_raw:
            try:
                fecha_nac = datetime.strptime(fecha_nac_raw, "%Y-%m-%d").strftime("%d/%m/%Y")
            except ValueError:
                fecha_nac = fecha_nac_raw

        data = {
            "nombre": request.form.get("nombre", "").strip(),
            "apellido_paterno": request.form.get("apellido_paterno", "").strip(),
            "apellido_materno": request.form.get("apellido_materno", "").strip(),
            "telefono": request.form.get("telefono", "").strip(),
            "correo": request.form.get("correo", "").strip(),
            "direccion": request.form.get("direccion", "").strip(),
            "fecha_nacimiento": fecha_nac,
            "edad": request.form.get("edad", "").strip() or None,
            "grado_estudios": request.form.get("grado_estudios", "Sin experiencia"),
            "rfc": request.form.get("rfc", "").strip(),
            "tipo_prospecto": request.form.get("tipo_prospecto", "No Asociado"),
            "numero_seccion": request.form.get("numero_seccion", "").strip(),
            "nombre_seccion": request.form.get("nombre_seccion", "").strip(),
            "vendedor_id": vendedor_id,
            "estado": request.form.get("estado", "Nuevo")
        }
        prospectos_service.crear_prospecto(data)
        flash("Prospecto registrado correctamente.", "success")
    except ValueError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        flash(f"Error al registrar prospecto: {e}", "danger")

    return redirect(url_for("prospectos"))


@app.route("/prospectos/editar/<int:prospecto_id>", methods=["POST"])
def editar_prospecto(prospecto_id):
    guard = _verificar_acceso(ROLES_COMERCIALES)
    if guard:
        return guard

    if not _asesor_puede_tocar_prospecto(prospecto_id):
        flash("Solo puedes editar tus propios prospectos.", "danger")
        return redirect(url_for("prospectos"))

    try:
        es_asesor = session["user"]["perfil"] == "asesor"
        vendedor_id = session["user"]["id"] if es_asesor else (request.form.get("vendedor_id") or None)
        if vendedor_id:
            vendedor_id = int(vendedor_id)

        fecha_nac_raw = request.form.get("fecha_nacimiento", "").strip()
        fecha_nac = None
        if fecha_nac_raw:
            try:
                fecha_nac = datetime.strptime(fecha_nac_raw, "%Y-%m-%d").strftime("%d/%m/%Y")
            except ValueError:
                fecha_nac = fecha_nac_raw

        data = {
            "nombre": request.form.get("nombre", "").strip(),
            "apellido_paterno": request.form.get("apellido_paterno", "").strip(),
            "apellido_materno": request.form.get("apellido_materno", "").strip(),
            "telefono": request.form.get("telefono", "").strip(),
            "correo": request.form.get("correo", "").strip(),
            "direccion": request.form.get("direccion", "").strip(),
            "fecha_nacimiento": fecha_nac,
            "edad": request.form.get("edad", "").strip() or None,
            "grado_estudios": request.form.get("grado_estudios", "Sin experiencia"),
            "rfc": request.form.get("rfc", "").strip(),
            "tipo_prospecto": request.form.get("tipo_prospecto", "No Asociado"),
            "numero_seccion": request.form.get("numero_seccion", "").strip(),
            "nombre_seccion": request.form.get("nombre_seccion", "").strip(),
            "vendedor_id": vendedor_id,
            "estado": request.form.get("estado", "Nuevo")
        }
        prospectos_service.actualizar_prospecto(prospecto_id, data)
        flash("Datos del prospecto actualizados correctamente.", "success")
    except ValueError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        flash(f"Error al actualizar prospecto: {e}", "danger")

    return redirect(url_for("prospectos"))


@app.route("/prospectos/seguimiento/<int:prospecto_id>", methods=["POST"])
def registrar_seguimiento_prospecto(prospecto_id):
    guard = _verificar_acceso(ROLES_COMERCIALES)
    if guard:
        return guard

    if not _asesor_puede_tocar_prospecto(prospecto_id):
        flash("Solo puedes registrar seguimiento en tus propios prospectos.", "danger")
        return redirect(url_for("prospectos"))

    try:
        nuevo_estado = request.form.get("estado", "").strip()
        accion_realizada = request.form.get("accion_realizada", "").strip()
        comentarios = request.form.get("comentarios", "").strip()
        proxima_accion = request.form.get("proxima_accion", "Sin acción pendiente (Finalizado)")
        fecha_str = request.form.get("fecha_proxima", "").strip()
        hora_str = request.form.get("hora_proxima", "11:00").strip() or "11:00"

        nota_completa = f"[{accion_realizada}] {comentarios}" if accion_realizada else comentarios

        fecha_dt = None
        if proxima_accion != "Sin acción pendiente (Finalizado)":
            if not fecha_str:
                fecha_str = datetime.now().strftime("%Y-%m-%d")
            fecha_dt = datetime.strptime(f"{fecha_str} {hora_str}", "%Y-%m-%d %H:%M")

        prospectos_service.registrar_seguimiento(prospecto_id, nota_completa, proxima_accion, fecha_dt)

        if nuevo_estado:
            prospectos_service.actualizar_estado(prospecto_id, nuevo_estado)

        flash("Seguimiento comercial y próxima acción guardados correctamente.", "success")
    except ValueError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        flash(f"Error al guardar seguimiento: {e}", "danger")

    return redirect(url_for("prospectos"))


@app.route("/prospectos/scoring/<int:prospecto_id>", methods=["POST"])
def guardar_scoring_prospecto(prospecto_id):
    guard = _verificar_acceso(ROLES_COMERCIALES)
    if guard:
        return guard

    if not _asesor_puede_tocar_prospecto(prospecto_id):
        flash("Solo puedes calificar tus propios prospectos.", "danger")
        return redirect(url_for("prospectos"))

    try:
        puntos_lista = request.form.getlist("criterios")
        total_puntos = sum(int(p) for p in puntos_lista)
        prospectos_service.guardar_scoring(prospecto_id, total_puntos)
        flash(f"Lead Scoring actualizado: {total_puntos} puntos.", "success")
    except Exception as e:
        flash(f"Error al actualizar puntuación: {e}", "danger")

    return redirect(url_for("prospectos"))


@app.route("/prospectos/convertir/<int:prospecto_id>", methods=["POST"])
def convertir_prospecto(prospecto_id):
    guard = _verificar_acceso(ROLES_COMERCIALES)
    if guard:
        return guard

    if not _asesor_puede_tocar_prospecto(prospecto_id):
        flash("Solo puedes convertir tus propios prospectos.", "danger")
        return redirect(url_for("prospectos"))

    try:
        res = prospectos_service.convertir_a_cliente(prospecto_id)
        if res.get("exito"):
            flash(
                f"¡{res['nombre']} fue convertido a Cliente! N° de Alumno: {res['numero_alumno']} ({res['tipo_cliente']}).",
                "success"
            )
        else:
            flash(res.get("mensaje", "El prospecto ya fue convertido."), "info")
    except Exception as e:
        flash(f"Error al convertir a cliente: {e}", "danger")

    return redirect(url_for("prospectos"))


@app.route("/prospectos/papelera/<int:prospecto_id>", methods=["POST"])
def enviar_prospecto_a_papelera(prospecto_id):
    guard = _verificar_acceso(ROLES_COMERCIALES)
    if guard:
        return guard

    if not _asesor_puede_tocar_prospecto(prospecto_id):
        flash("Solo puedes enviar a papelera tus propios prospectos.", "danger")
        return redirect(url_for("prospectos"))

    try:
        motivo = request.form.get("motivo", "").strip()
        prospectos_service.enviar_a_papelera(prospecto_id, motivo, session["user"])
        flash("Prospecto enviado a la papelera para auditoría.", "danger")
    except ValueError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        flash(f"Error al enviar a papelera: {e}", "danger")

    return redirect(url_for("prospectos"))


# ==================== SECCIÓN DE CLIENTES / ALUMNOS (LOS 5 ROLES CON PERMISOS PROPIOS) ====================
@app.route("/clientes")
def clientes():
    guard = _verificar_acceso(ROLES_CLIENTES_VER)
    if guard:
        return guard

    perfil = session["user"]["perfil"]
    vendedor_id = session["user"]["id"] if perfil == "asesor" else None
    lista_clientes = clientes_service.obtener_clientes_detalle_web(vendedor_id)

    return render_template(
        "clientes.html",
        user=session["user"],
        clientes=lista_clientes,
        grados_estudios=GRADOS_ESTUDIOS_CLIENTE,
        puede_editar_cliente=(perfil in ROLES_CLIENTES_EDIT),
        puede_eliminar_cliente=(perfil in ROLES_DIRECCION)
    )


@app.route("/clientes/editar/<numero_alumno>", methods=["POST"])
def editar_cliente(numero_alumno):
    guard = _verificar_acceso(ROLES_CLIENTES_EDIT)
    if guard:
        return guard

    if session["user"]["perfil"] == "asesor":
        cli = clientes_service.obtener_cliente_por_numero(numero_alumno)
        if not cli or cli.get("vendedor_id") != session["user"]["id"]:
            flash("Solo puedes editar clientes asignados a tu cartera.", "danger")
            return redirect(url_for("clientes"))

    try:
        data = {
            "nombre": request.form.get("nombre", "").strip(),
            "telefono": request.form.get("telefono", "").strip(),
            "correo": request.form.get("correo", "").strip(),
            "direccion": request.form.get("direccion", "").strip(),
            "fecha_nacimiento": request.form.get("fecha_nacimiento", "").strip() or None,
            "edad": request.form.get("edad", "").strip() or None,
            "grado_estudios": request.form.get("grado_estudios", "").strip(),
            "rfc": request.form.get("rfc", "").strip()
        }
        clientes_service.actualizar_cliente(numero_alumno, data)
        flash("Datos del cliente actualizados correctamente.", "success")
    except ValueError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        flash(f"Error al actualizar cliente: {e}", "danger")

    return redirect(url_for("clientes"))


@app.route("/clientes/eliminar/<numero_alumno>", methods=["POST"])
def eliminar_cliente(numero_alumno):
    guard = _verificar_acceso(ROLES_DIRECCION)
    if guard:
        return guard

    try:
        clientes_service.eliminar_cliente(numero_alumno)
        flash("Cliente y su historial de ventas eliminados correctamente.", "danger")
    except Exception as e:
        flash(f"Error al eliminar cliente: {e}", "danger")

    return redirect(url_for("clientes"))


# ==================== SECCIÓN DE VENTAS (ADMIN, DIRECTIVO, ASESOR, CONTADOR) ====================
@app.route("/ventas")
def ventas():
    guard = _verificar_acceso(ROLES_VENTAS_VER)
    if guard:
        return guard

    perfil = session["user"]["perfil"]
    es_asesor = perfil == "asesor"
    vendedor_id = session["user"]["id"] if es_asesor else None

    lista_ventas = ventas_service.obtener_ventas(vendedor_id)
    lista_clientes = clientes_service.obtener_todos_clientes_basico(vendedor_id)
    lista_cursos = cursos_service.obtener_cursos()
    vendedores = (
        [{"id": session["user"]["id"], "nombre": session["user"]["nombre"]}]
        if es_asesor else usuarios_service.obtener_vendedores()
    )

    total_ingresos = sum(float(v.get("monto") or 0) for v in lista_ventas)

    return render_template(
        "ventas.html",
        user=session["user"],
        ventas=lista_ventas,
        clientes=lista_clientes,
        cursos=lista_cursos,
        vendedores=vendedores,
        total_ingresos=total_ingresos,
        puede_registrar_venta=(perfil in ROLES_VENTAS_REGISTRAR)
    )


@app.route("/ventas/registrar", methods=["POST"])
def registrar_venta():
    guard = _verificar_acceso(ROLES_VENTAS_REGISTRAR)
    if guard:
        return guard

    try:
        es_asesor = session["user"]["perfil"] == "asesor"
        cliente_ids_raw = request.form.getlist("cliente_ids")
        cliente_ids = [int(cid) for cid in cliente_ids_raw if cid.isdigit()]
        curso_id = int(request.form.get("curso_id") or 0)
        vendedor_id = session["user"]["id"] if es_asesor else int(request.form.get("vendedor_id") or 0)
        descuento = request.form.get("descuento", "").strip()

        if es_asesor and cliente_ids:
            mis_ids = {c["id"] for c in clientes_service.obtener_todos_clientes_basico(session["user"]["id"])}
            if not set(cliente_ids).issubset(mis_ids):
                raise ValueError("Solo puedes registrar ventas para clientes de tu propia cartera.")

        total_cobrado = ventas_service.registrar_ventas(
            cliente_ids=cliente_ids,
            curso_id=curso_id,
            vendedor_id=vendedor_id,
            descuento_aplicado=descuento,
            clientes_service=clientes_service,
            cursos_service=cursos_service
        )

        flash(
            f"Venta registrada exitosamente ({len(cliente_ids)} alumno(s)). Total cobrado: ${total_cobrado:,.2f} MXN.",
            "success"
        )
    except ValueError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        flash(f"Error al registrar la venta: {e}", "danger")

    return redirect(url_for("ventas"))


@app.route("/ventas/exportar")
def exportar_ventas():
    guard = _verificar_acceso(ROLES_VENTAS_VER)
    if guard:
        return guard

    import tempfile
    from flask import send_file

    es_asesor = session["user"]["perfil"] == "asesor"
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
    tmp.close()
    ventas_service.exportar_ventas_csv(
        tmp.name,
        es_asesor=es_asesor,
        vendedor_id=session["user"]["id"] if es_asesor else None
    )

    return send_file(
        tmp.name,
        as_attachment=True,
        download_name=f"ventas_ccie_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
        mimetype="text/csv"
    )


# ==================== SECCIÓN DE CURSOS (ADMIN, DIRECTIVO, CURSOS [EDIT]; ASESOR [LECTURA]) ====================
@app.route("/cursos")
def cursos():
    guard = _verificar_acceso(ROLES_CURSOS_VER)
    if guard:
        return guard

    perfil = session["user"]["perfil"]
    lista_cursos = cursos_service.obtener_cursos_detalle_web()
    return render_template(
        "cursos.html",
        user=session["user"],
        cursos=lista_cursos,
        tipos_curso=TIPOS_CURSO,
        puede_editar_cursos=(perfil in ROLES_CURSOS_EDIT)
    )


@app.route("/cursos/guardar", methods=["POST"])
def guardar_curso():
    guard = _verificar_acceso(ROLES_CURSOS_EDIT)
    if guard:
        return guard

    try:
        curso_id = request.form.get("curso_id", "").strip()
        banner_filename = None

        archivo_banner = request.files.get("banner_file")
        if archivo_banner and archivo_banner.filename:
            nombre_seguro = secure_filename(archivo_banner.filename)
            _, ext = os.path.splitext(nombre_seguro.lower())
            if ext in EXTENSIONES_IMAGEN:
                marca_tiempo = datetime.now().strftime("%Y%m%d%H%M%S")
                banner_filename = f"{marca_tiempo}_{nombre_seguro}"
                archivo_banner.save(os.path.join(CARPETA_BANNERS, banner_filename))

        data = {
            "nombre": request.form.get("nombre", "").strip(),
            "descripcion": request.form.get("descripcion", "").strip(),
            "tipo": request.form.get("tipo", "Curso"),
            "modalidad": request.form.get("modalidad", "Virtual"),
            "estatus": request.form.get("estatus", "En venta"),
            "duracion": request.form.get("duracion", "").strip(),
            "cupo_minimo": request.form.get("cupo_minimo", "15"),
            "certificacion_conocer": request.form.get("certificacion_conocer", "No"),
            "costo_afiliado": request.form.get("costo_afiliado", "0"),
            "costo_asociado": request.form.get("costo_asociado", "0"),
            "costo_no_asociado": request.form.get("costo_no_asociado", "0"),
            "costo_ccie": request.form.get("costo_ccie", "0"),
            "temario": request.form.get("temario", "").strip(),
            "banner_archivo": banner_filename
        }

        if curso_id:
            cursos_service.actualizar_curso(int(curso_id), data)
            flash("Curso actualizado correctamente.", "success")
        else:
            cursos_service.crear_curso(data)
            flash("Curso registrado correctamente en el catálogo.", "success")
    except ValueError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        flash(f"Error al guardar el curso: {e}", "danger")

    return redirect(url_for("cursos"))


@app.route("/cursos/eliminar/<int:curso_id>", methods=["POST"])
def eliminar_curso(curso_id):
    guard = _verificar_acceso(ROLES_CURSOS_EDIT)
    if guard:
        return guard

    try:
        cursos_service.eliminar_curso(curso_id)
        flash("Curso eliminado del catálogo.", "danger")
    except ValueError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        flash(f"No se pudo eliminar el curso: {e}", "danger")

    return redirect(url_for("cursos"))


# ==================== SECCIÓN DE USUARIOS Y CREDENCIALES (DIRECTIVO REAL / ADMIN SANDBOX) ====================
@app.route("/usuarios")
@app.route("/accesos")
def usuarios():
    guard = _verificar_acceso(ROLES_DIRECCION)
    if guard:
        return guard

    lista_usuarios = usuarios_service.obtener_usuarios_web()

    return render_template(
        "accesos.html",
        user=session["user"],
        usuarios=lista_usuarios,
        total_usuarios=len(lista_usuarios)
    )


@app.route("/usuarios/guardar", methods=["POST"])
def guardar_usuario():
    guard = _verificar_acceso(ROLES_DIRECCION)
    if guard:
        return guard

    try:
        usuario_id = request.form.get("usuario_id", "").strip()
        foto_archivo = _guardar_foto_usuario(request.files.get("foto"))
        perfil_solicitado = request.form.get("perfil", "asesor").strip().lower()
        if perfil_solicitado not in PERFILES_USUARIO:
            raise ValueError("El rol seleccionado no es válido.")

        data = {
            "nombre": request.form.get("nombre", "").strip(),
            "email": request.form.get("email", "").strip(),
            "contrasena": request.form.get("contrasena", "").strip(),
            "perfil": perfil_solicitado,
            "puesto": request.form.get("puesto", "").strip(),
            "telefono": request.form.get("telefono", "").strip(),
            "telefono_empresa": request.form.get("telefono_empresa", "").strip(),
            "foto_archivo": foto_archivo
        }

        if usuario_id:
            uid = int(usuario_id)
            es_propia_cuenta = (uid == session["user"]["id"])
            if es_propia_cuenta:
                data["perfil"] = session["user"]["perfil"]

            usuarios_service.actualizar_usuario(uid, data, exigir_credencial=True)

            if es_propia_cuenta:
                cred = usuarios_service.obtener_credencial_por_id(uid)
                if cred:
                    session["user"] = {
                        "id": cred["id"],
                        "nombre": cred["nombre"],
                        "email": cred["email"],
                        "perfil": cred["perfil"],
                        "puesto": cred["puesto_raw"],
                        "telefono": cred["telefono"],
                        "telefono_empresa": cred["telefono_empresa"],
                        "foto_archivo": cred["foto_archivo"]
                    }
                    session.modified = True

            flash("Datos del usuario y su credencial actualizados correctamente.", "success")
        else:
            usuarios_service.crear_usuario(data, exigir_credencial=True)
            flash("Nuevo usuario y credencial registrados correctamente.", "success")
    except ValueError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        flash(f"Error al guardar usuario: {e}", "danger")

    return redirect(url_for("usuarios"))


@app.route("/usuarios/eliminar/<int:usuario_id>", methods=["POST"])
def eliminar_usuario(usuario_id):
    guard = _verificar_acceso(ROLES_DIRECCION)
    if guard:
        return guard

    if usuario_id == session["user"]["id"]:
        flash("No puedes eliminar tu propio usuario activo.", "danger")
        return redirect(url_for("usuarios"))

    try:
        usuarios_service.eliminar_usuario(usuario_id)
        flash("Usuario eliminado permanentemente.", "danger")
    except Exception as e:
        flash(f"No se pudo eliminar el usuario (puede tener ventas o prospectos ligados): {e}", "danger")

    return redirect(url_for("usuarios"))


# ==================== CREDENCIAL DIGITAL COMPARTIBLE (VISTA WEB / PDF) ====================
@app.route("/credencial/<int:usuario_id>")
def ver_credencial(usuario_id):
    credencial = usuarios_service.obtener_credencial_por_id(usuario_id)
    if not credencial and db.es_modo_sandbox():
        # Fallback por si el admin consulta una credencial existente solo en producción
        credencial = UsuariosService(db.prod_db).obtener_credencial_por_id(usuario_id)
    if not credencial:
        abort(404)

    url_publica = url_for("ver_credencial", usuario_id=usuario_id, _external=True)
    auto_print = request.args.get("print") == "1"

    return render_template(
        "credencial.html",
        cred=credencial,
        url_publica=url_publica,
        auto_print=auto_print,
        esta_logueado=("user" in session)
    )


# ==================== SECCIÓN DE DASHBOARD (ADMIN, DIRECTIVO, ASESOR, CONTADOR) ====================
@app.route("/dashboard")
def dashboard():
    guard = _verificar_acceso(ROLES_DASHBOARD)
    if guard:
        return guard

    perfil = session["user"]["perfil"]
    datos_dashboard = dashboard_service.obtener_datos_dashboard_web(session["user"])
    meta_actual = usuarios_service.obtener_meta_general()

    return render_template(
        "dashboard.html",
        user=session["user"],
        datos=datos_dashboard,
        meta_actual=meta_actual,
        puede_editar_meta=(perfil in ROLES_DIRECCION)
    )


@app.route("/dashboard/meta", methods=["POST"])
def definir_meta_general():
    guard = _verificar_acceso(ROLES_DIRECCION)
    if guard:
        return guard

    try:
        nueva_meta = float(request.form.get("meta_ventas") or 0)
        usuarios_service.definir_meta_general(nueva_meta)
        flash(f"Meta general actualizada a ${nueva_meta:,.2f} para todos los vendedores.", "success")
    except ValueError:
        flash("Por favor ingresa un monto numérico válido para la meta.", "danger")

    return redirect(url_for("dashboard"))


# ==================== SECCIÓN DE PAPELERA (DIRECTIVO REAL / ADMIN SANDBOX) ====================
@app.route("/papelera")
def papelera():
    guard = _verificar_acceso(ROLES_DIRECCION)
    if guard:
        return guard

    datos_papelera = prospectos_service.obtener_datos_papelera()
    vendedores = usuarios_service.obtener_vendedores()

    return render_template(
        "papelera.html",
        user=session["user"],
        datos=datos_papelera,
        vendedores=vendedores
    )


@app.route("/papelera/restaurar/<int:prospecto_id>", methods=["POST"])
def restaurar_prospecto(prospecto_id):
    guard = _verificar_acceso(ROLES_DIRECCION)
    if guard:
        return guard

    nuevo_vendedor_id = request.form.get("vendedor_id")
    estado_restaurado = prospectos_service.restaurar_de_papelera(prospecto_id, nuevo_vendedor_id)
    flash(f"Prospecto restaurado al CRM (Estado: '{estado_restaurado}') y asignado correctamente.", "success")
    return redirect(url_for("papelera"))


@app.route("/papelera/eliminar/<int:prospecto_id>", methods=["POST"])
def eliminar_definitivo_prospecto(prospecto_id):
    guard = _verificar_acceso(ROLES_DIRECCION)
    if guard:
        return guard

    prospectos_service.eliminar_definitivamente(prospecto_id)
    flash("El prospecto fue eliminado permanentemente de la base de datos.", "danger")
    return redirect(url_for("papelera"))


# ==================== CLASIFICACIONES (ADMIN, DIRECTIVO, ASESOR) ====================
@app.route("/clasificaciones")
def clasificaciones():
    guard = _verificar_acceso(ROLES_COMERCIALES)
    if guard:
        return guard

    es_asesor = session["user"]["perfil"] == "asesor"
    vendedor_id = session["user"]["id"] if es_asesor else None

    ranking_prospectos = prospectos_service.obtener_clasificaciones(vendedor_id)
    ranking_clientes = admin_service.obtener_ranking_clientes(vendedor_id)

    return render_template(
        "clasificaciones.html",
        user=session["user"],
        prospectos=ranking_prospectos,
        clientes=ranking_clientes,
        opciones_scoring_clientes=OPCIONES_SCORING_CLIENTES
    )


@app.route("/clientes/scoring/<int:cliente_id>", methods=["POST"])
def guardar_scoring_cliente(cliente_id):
    guard = _verificar_acceso(ROLES_COMERCIALES)
    if guard:
        return guard

    if session["user"]["perfil"] == "asesor":
        cli = db.fetch_one_dict("SELECT vendedor_id FROM clientes WHERE id = ?", (cliente_id,))
        if not cli or cli.get("vendedor_id") != session["user"]["id"]:
            flash("Solo puedes calificar clientes de tu cartera.", "danger")
            return redirect(url_for("clasificaciones"))

    try:
        puntos = sum(int(p) for p in request.form.getlist("criterios"))
        notas = request.form.get("notas_comerciales", "")
        admin_service.guardar_scoring_cliente(cliente_id, puntos, notas)
        flash(f"Calificación comercial de recompra actualizada: {puntos} pts.", "success")
    except Exception as e:
        flash(f"Error al guardar calificación del cliente: {e}", "danger")

    return redirect(url_for("clasificaciones"))


# ==================== CONSTANCIAS (ADMIN, DIRECTIVO, CURSOS [EDIT]; ASESOR [VER SUS CONSTANCIAS]) ====================
@app.route("/constancias")
def constancias():
    guard = _verificar_acceso(ROLES_CONSTANCIAS_VER)
    if guard:
        return guard

    perfil = session["user"]["perfil"]
    vendedor_id = session["user"]["id"] if perfil == "asesor" else None
    puede_gestionar = perfil in ROLES_CONSTANCIAS_EDIT

    return render_template(
        "constancias.html",
        user=session["user"],
        constancias=admin_service.obtener_constancias(vendedor_id),
        ventas_pendientes=admin_service.obtener_ventas_sin_constancia(vendedor_id),
        clientes=clientes_service.obtener_todos_clientes_basico(vendedor_id) if puede_gestionar else [],
        cursos=cursos_service.obtener_cursos() if puede_gestionar else [],
        puede_gestionar_constancias=puede_gestionar
    )


@app.route("/constancias/generar", methods=["POST"])
def generar_constancia():
    guard = _verificar_acceso(ROLES_CONSTANCIAS_EDIT)
    if guard:
        return guard

    try:
        cliente_id = int(request.form.get("cliente_id"))
        curso_id = int(request.form.get("curso_id"))
        venta_id = request.form.get("venta_id") or None
        horas = request.form.get("horas_acreditadas", "").strip() or None
        enviar_ahora = request.form.get("enviar_ahora") == "1"

        res = admin_service.generar_constancia_pdf(
            cliente_id, curso_id,
            venta_id=int(venta_id) if venta_id else None,
            horas_custom=horas,
            url_base=request.host_url.rstrip("/")
        )
        msg = f"Constancia {res['folio']} generada correctamente."

        if enviar_ahora:
            row = db.fetch_one_dict("SELECT id FROM constancias WHERE folio = ?", (res["folio"],))
            if row:
                correo_dest = admin_service.enviar_constancia_por_correo(row["id"], SMTP_CONFIG)
                msg += f" Enviada por correo a {correo_dest}."

        flash(msg, "success")
    except Exception as e:
        flash(f"Error al generar/enviar constancia: {e}", "danger")

    return redirect(url_for("constancias"))


@app.route("/constancias/enviar/<int:constancia_id>", methods=["POST"])
def enviar_constancia(constancia_id):
    guard = _verificar_acceso(ROLES_CONSTANCIAS_EDIT)
    if guard:
        return guard

    try:
        correo = admin_service.enviar_constancia_por_correo(constancia_id, SMTP_CONFIG)
        flash(f"Constancia enviada exitosamente a {correo}.", "success")
    except Exception as e:
        flash(f"Error al enviar correo: {e}", "danger")

    return redirect(url_for("constancias"))


# ==================== FACTURACIÓN (ADMIN, DIRECTIVO, CONTADOR [GESTIÓN]; ASESOR [VER Y SOLICITAR PROPIAS]) ====================
@app.route("/facturacion")
def facturacion():
    guard = _verificar_acceso(ROLES_FACTURACION_VER)
    if guard:
        return guard

    perfil = session["user"]["perfil"]
    vendedor_id = session["user"]["id"] if perfil == "asesor" else None

    return render_template(
        "facturacion.html",
        user=session["user"],
        facturas=admin_service.obtener_facturas(vendedor_id),
        ventas_facturables=admin_service.obtener_ventas_facturables(vendedor_id),
        puede_solicitar_factura=(perfil in ROLES_FACTURACION_SOLICITAR),
        puede_timbrar_factura=(perfil in ROLES_FACTURACION_TIMBRAR)
    )


@app.route("/facturacion/solicitar", methods=["POST"])
def solicitar_factura():
    guard = _verificar_acceso(ROLES_FACTURACION_SOLICITAR)
    if guard:
        return guard

    try:
        if session["user"]["perfil"] == "asesor":
            venta_id = int(request.form.get("venta_id") or 0)
            venta = db.fetch_one_dict(
                """SELECT v.vendedor_id, c.vendedor_id as cli_vendedor
                   FROM ventas v JOIN clientes c ON v.cliente_id = c.id
                   WHERE v.id = ?""",
                (venta_id,)
            )
            uid = session["user"]["id"]
            if not venta or (venta.get("vendedor_id") != uid and venta.get("cli_vendedor") != uid):
                raise ValueError("Solo puedes solicitar facturas para tus propias ventas.")

        admin_service.solicitar_factura(request.form)
        flash("Solicitud de factura registrada y datos fiscales guardados.", "success")
    except Exception as e:
        flash(f"Error al registrar factura: {e}", "danger")

    return redirect(url_for("facturacion"))


@app.route("/facturacion/timbrar/<int:factura_id>", methods=["POST"])
def timbrar_factura(factura_id):
    guard = _verificar_acceso(ROLES_FACTURACION_TIMBRAR)
    if guard:
        return guard

    try:
        uuid_sat = request.form.get("folio_fiscal_uuid", "")
        pdf_file = request.files.get("archivo_pdf")
        xml_file = request.files.get("archivo_xml")

        pdf_nombre = None
        xml_nombre = None
        if pdf_file and pdf_file.filename:
            pdf_nombre = f"FAC_{factura_id}_{secure_filename(pdf_file.filename)}"
            pdf_file.save(os.path.join(admin_service.dir_facturas, pdf_nombre))
        if xml_file and xml_file.filename:
            xml_nombre = f"FAC_{factura_id}_{secure_filename(xml_file.filename)}"
            xml_file.save(os.path.join(admin_service.dir_facturas, xml_nombre))

        admin_service.timbrar_y_subir_factura(factura_id, uuid_sat, pdf_nombre, xml_nombre)

        if request.form.get("enviar_ahora") == "1":
            correo = admin_service.enviar_factura_por_correo(factura_id, SMTP_CONFIG)
            flash(f"Factura cargada y enviada por correo a {correo}.", "success")
        else:
            flash("Factura CFDI (PDF/XML) cargada correctamente.", "success")
    except Exception as e:
        flash(f"Error al cargar factura: {e}", "danger")

    return redirect(url_for("facturacion"))


@app.route("/facturacion/enviar/<int:factura_id>", methods=["POST"])
def enviar_factura(factura_id):
    guard = _verificar_acceso(ROLES_FACTURACION_TIMBRAR)
    if guard:
        return guard

    try:
        correo = admin_service.enviar_factura_por_correo(factura_id, SMTP_CONFIG)
        flash(f"Factura enviada por correo a {correo}.", "success")
    except Exception as e:
        flash(f"Error al enviar factura: {e}", "danger")

    return redirect(url_for("facturacion"))


# ==================== CALENDARIO Y AGENDA OPERATIVA (TODOS LOS 5 ROLES) ====================
@app.route("/calendario")
def calendario():
    guard = _verificar_acceso()
    if guard:
        return guard

    eventos = admin_service.obtener_eventos_calendario(
        session["user"]["id"],
        session["user"]["perfil"]
    )
    return render_template(
        "calendario.html",
        user=session["user"],
        eventos=eventos
    )


@app.route("/calendario/crear", methods=["POST"])
def crear_evento_calendario():
    guard = _verificar_acceso()
    if guard:
        return guard

    try:
        admin_service.crear_evento_calendario(request.form, session["user"]["id"])
        flash("Actividad agregada al calendario correctamente.", "success")
    except Exception as e:
        flash(f"Error al guardar actividad: {e}", "danger")

    return redirect(url_for("calendario"))


@app.route("/calendario/completar/<int:evento_id>", methods=["POST"])
def completar_evento_calendario(evento_id):
    guard = _verificar_acceso()
    if guard:
        return guard

    if session["user"]["perfil"] not in ROLES_DIRECCION:
        ev = db.fetch_one_dict("SELECT usuario_id, visibilidad FROM agenda_eventos WHERE id = ?", (evento_id,))
        if not ev or (ev.get("usuario_id") != session["user"]["id"] and ev.get("visibilidad") != "Equipo"):
            flash("No tienes permiso para modificar esa actividad.", "danger")
            return redirect(url_for("calendario"))

    admin_service.alternar_completado_evento(evento_id)
    return redirect(url_for("calendario"))


@app.route("/calendario/eliminar/<int:evento_id>", methods=["POST"])
def eliminar_evento_calendario(evento_id):
    guard = _verificar_acceso()
    if guard:
        return guard

    if session["user"]["perfil"] not in ROLES_DIRECCION:
        ev = db.fetch_one_dict("SELECT usuario_id FROM agenda_eventos WHERE id = ?", (evento_id,))
        if not ev or ev.get("usuario_id") != session["user"]["id"]:
            flash("Solo puedes eliminar actividades creadas por ti.", "danger")
            return redirect(url_for("calendario"))

    admin_service.eliminar_evento_calendario(evento_id)
    flash("Actividad eliminada del calendario.", "danger")
    return redirect(url_for("calendario"))


@app.route("/logout")
def logout():

    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
