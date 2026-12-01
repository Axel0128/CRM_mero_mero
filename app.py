import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename

from config import GRADOS_ESTUDIOS_CLIENTE, TIPOS_CURSO
from database import DatabaseManager
from services.auth_service import AuthService
from services.prospectos_service import ProspectosService
from services.clientes_service import ClientesService
from services.cursos_service import CursosService
from services.usuarios_service import UsuariosService
from services.dashboard_service import DashboardService

app = Flask(__name__)
# Clave secreta necesaria en Flask para proteger la sesión del usuario y poder mostrar mensajes flash
app.secret_key = "clave_secreta_crm"

# Carpeta donde se guardan las imágenes de banners de los cursos
CARPETA_BANNERS = os.path.join(app.root_path, "static", "uploads", "banners")
os.makedirs(CARPETA_BANNERS, exist_ok=True)
EXTENSIONES_IMAGEN = {".png", ".jpg", ".jpeg", ".webp", ".svg"}

# Inicializamos la conexión a MySQL y los servicios donde tenemos todas las consultas SQL
db = DatabaseManager()
auth_service = AuthService(db)
prospectos_service = ProspectosService(db)
clientes_service = ClientesService(db)
cursos_service = CursosService(db)
usuarios_service = UsuariosService(db)
dashboard_service = DashboardService(db)


# ==================== LOGIN Y SESIÓN ====================
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect(url_for("panel"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        if auth_service.login(email, password):
            session["user"] = auth_service.get_current_user()
            return redirect(url_for("panel"))
        else:
            flash(auth_service.last_error or "Correo o contraseña incorrectos")

    return render_template("login.html")


@app.route("/panel")
def panel():
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("panel.html", user=session["user"])


# ==================== SECCIÓN DE CLIENTES (VISTA DE ADMINISTRADOR) ====================
@app.route("/clientes")
def clientes():
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("panel"))

    lista_clientes = clientes_service.obtener_clientes_detalle_web()
    return render_template(
        "clientes.html",
        user=session["user"],
        clientes=lista_clientes,
        grados_estudios=GRADOS_ESTUDIOS_CLIENTE
    )


@app.route("/clientes/editar/<numero_alumno>", methods=["POST"])
def editar_cliente(numero_alumno):
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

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
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    try:
        clientes_service.eliminar_cliente(numero_alumno)
        flash("Cliente y su historial de ventas eliminados correctamente.", "danger")
    except Exception as e:
        flash(f"Error al eliminar cliente: {e}", "danger")

    return redirect(url_for("clientes"))


# ==================== SECCIÓN DE CURSOS (VISTA DE ADMINISTRADOR) ====================
@app.route("/cursos")
def cursos():
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("panel"))

    lista_cursos = cursos_service.obtener_cursos_detalle_web()
    return render_template(
        "cursos.html",
        user=session["user"],
        cursos=lista_cursos,
        tipos_curso=TIPOS_CURSO
    )


@app.route("/cursos/guardar", methods=["POST"])
def guardar_curso():
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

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
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    try:
        cursos_service.eliminar_curso(curso_id)
        flash("Curso eliminado del catálogo.", "danger")
    except ValueError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        flash(f"No se pudo eliminar el curso: {e}", "danger")

    return redirect(url_for("cursos"))


# ==================== SECCIÓN DE USUARIOS, ACCESOS Y LICENCIAS (SOLO ADMIN) ====================
@app.route("/usuarios")
@app.route("/accesos")
def usuarios():
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("panel"))

    lista_usuarios = usuarios_service.obtener_usuarios_web()
    activos = sum(1 for u in lista_usuarios if u.get("estado_acceso") == "Activa")

    return render_template(
        "accesos.html",
        user=session["user"],
        usuarios=lista_usuarios,
        total_usuarios=len(lista_usuarios),
        activos_count=activos
    )


@app.route("/usuarios/guardar", methods=["POST"])
def guardar_usuario():
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    try:
        usuario_id = request.form.get("usuario_id", "").strip()
        data = {
            "nombre": request.form.get("nombre", "").strip(),
            "email": request.form.get("email", "").strip(),
            "contrasena": request.form.get("contrasena", "").strip(),
            "perfil": request.form.get("perfil", "asesor"),
            "tipo_licencia": request.form.get("tipo_licencia", "Anual Pro"),
            "vigencia_licencia": request.form.get("vigencia_licencia", "").strip(),
            "estado_acceso": request.form.get("estado_acceso", "Activa")
        }

        if usuario_id:
            if int(usuario_id) == session["user"]["id"]:
                flash("Por seguridad no puedes editar tu propia cuenta activa desde aquí.", "danger")
                return redirect(url_for("usuarios"))
            usuarios_service.actualizar_usuario(int(usuario_id), data)
            flash("Usuario y licencia actualizados correctamente.", "success")
        else:
            usuarios_service.crear_usuario(data)
            flash("Nuevo usuario y acceso registrados correctamente.", "success")
    except ValueError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        flash(f"Error al guardar usuario: {e}", "danger")

    return redirect(url_for("usuarios"))


@app.route("/usuarios/estado/<int:usuario_id>", methods=["POST"])
def alternar_estado_usuario(usuario_id):
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    if usuario_id == session["user"]["id"]:
        flash("No puedes suspender tu propia cuenta de Administrador.", "danger")
        return redirect(url_for("usuarios"))

    try:
        nuevo_estado = usuarios_service.alternar_estado_acceso(usuario_id)
        if nuevo_estado == "Activa":
            flash("Acceso reactivado correctamente.", "success")
        else:
            flash("Acceso revocado/suspendido correctamente.", "danger")
    except Exception as e:
        flash(f"Error al cambiar estado del acceso: {e}", "danger")

    return redirect(url_for("usuarios"))


@app.route("/usuarios/eliminar/<int:usuario_id>", methods=["POST"])
def eliminar_usuario(usuario_id):
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    if usuario_id == session["user"]["id"]:
        flash("No puedes eliminar tu propio usuario activo.", "danger")
        return redirect(url_for("usuarios"))

    try:
        usuarios_service.eliminar_usuario(usuario_id)
        flash("Usuario eliminado permanentemente.", "danger")
    except Exception as e:
        flash(f"No se pudo eliminar el usuario (puede tener ventas o prospectos ligados): {e}", "danger")

    return redirect(url_for("usuarios"))


# ==================== SECCIÓN DE DASHBOARD (VISTA DE ADMINISTRADOR) ====================
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("panel"))

    datos_dashboard = dashboard_service.obtener_datos_dashboard_admin_web()
    meta_actual = usuarios_service.obtener_meta_general()

    return render_template(
        "dashboard.html",
        user=session["user"],
        datos=datos_dashboard,
        meta_actual=meta_actual
    )


@app.route("/dashboard/meta", methods=["POST"])
def definir_meta_general():
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    try:
        nueva_meta = float(request.form.get("meta_ventas") or 0)
        usuarios_service.definir_meta_general(nueva_meta)
        flash(f"Meta general actualizada a ${nueva_meta:,.2f} para todos los vendedores.", "success")
    except ValueError:
        flash("Por favor ingresa un monto numérico válido para la meta.", "danger")

    return redirect(url_for("dashboard"))


# ==================== SECCIÓN DE PAPELERA (SOLO ADMINISTRADOR) ====================
@app.route("/papelera")
def papelera():
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("panel"))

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
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    nuevo_vendedor_id = request.form.get("vendedor_id")
    estado_restaurado = prospectos_service.restaurar_de_papelera(prospecto_id, nuevo_vendedor_id)
    flash(f"Prospecto restaurado al CRM (Estado: '{estado_restaurado}') y asignado correctamente.", "success")
    return redirect(url_for("papelera"))


@app.route("/papelera/eliminar/<int:prospecto_id>", methods=["POST"])
def eliminar_definitivo_prospecto(prospecto_id):
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    prospectos_service.eliminar_definitivamente(prospecto_id)
    flash("El prospecto fue eliminado permanentemente de la base de datos.", "danger")
    return redirect(url_for("papelera"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
