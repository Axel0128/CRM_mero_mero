import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.utils import secure_filename

from config import (
    GRADOS_ESTUDIOS_CLIENTE,
    TIPOS_CURSO,
    TIPOS_PROSPECTO,
    ESTADOS_PROSPECTO,
    OPCIONES_EXPERIENCIA,
    ACCIONES_SEGUIMIENTO,
    OPCIONES_SCORING,
    SECCIONES_AMPI,
)
from database import DatabaseManager
from services.auth_service import AuthService
from services.prospectos_service import ProspectosService
from services.clientes_service import ClientesService
from services.cursos_service import CursosService
from services.usuarios_service import UsuariosService
from services.dashboard_service import DashboardService
from services.ventas_service import VentasService

app = Flask(__name__)
# Clave secreta necesaria en Flask para proteger la sesión del usuario y poder mostrar mensajes flash
app.secret_key = "clave_secreta_crm"

# Carpetas donde se guardan las imágenes subidas (banners de cursos y fotos de credenciales)
CARPETA_BANNERS = os.path.join(app.root_path, "static", "uploads", "banners")
CARPETA_FOTOS = os.path.join(app.root_path, "static", "uploads", "fotos")
os.makedirs(CARPETA_BANNERS, exist_ok=True)
os.makedirs(CARPETA_FOTOS, exist_ok=True)
EXTENSIONES_IMAGEN = {".png", ".jpg", ".jpeg", ".webp", ".svg"}
EXTENSIONES_FOTO = {".png", ".jpg", ".jpeg", ".webp"}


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

# Inicializamos la conexión a MySQL y los servicios donde tenemos todas las consultas SQL
db = DatabaseManager()
auth_service = AuthService(db)
prospectos_service = ProspectosService(db)
clientes_service = ClientesService(db)
cursos_service = CursosService(db)
usuarios_service = UsuariosService(db)
dashboard_service = DashboardService(db)
ventas_service = VentasService(db)


# ==================== LOGIN Y SESIÓN ====================
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect(url_for("inicio"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        if auth_service.login(email, password):
            session["user"] = auth_service.get_current_user()
            return redirect(url_for("inicio"))
        else:
            flash(auth_service.last_error or "Correo o contraseña incorrectos")

    return render_template("login.html")


# ==================== PANTALLA DE INICIO (INDEX) ====================
@app.route("/inicio")
@app.route("/panel")
def inicio():
    if "user" not in session:
        return redirect(url_for("login"))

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


# ==================== SECCIÓN DE PROSPECTOS ====================
@app.route("/prospectos")
def prospectos():
    if "user" not in session:
        return redirect(url_for("login"))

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


@app.route("/prospectos/crear", methods=["POST"])
def crear_prospecto():
    if "user" not in session:
        return redirect(url_for("login"))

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
    if "user" not in session:
        return redirect(url_for("login"))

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
    if "user" not in session:
        return redirect(url_for("login"))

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
    if "user" not in session:
        return redirect(url_for("login"))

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
    if "user" not in session:
        return redirect(url_for("login"))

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
    if "user" not in session:
        return redirect(url_for("login"))

    try:
        motivo = request.form.get("motivo", "").strip()
        prospectos_service.enviar_a_papelera(prospecto_id, motivo, session["user"])
        flash("Prospecto enviado a la papelera del Administrador para auditoría.", "danger")
    except ValueError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        flash(f"Error al enviar a papelera: {e}", "danger")

    return redirect(url_for("prospectos"))


# ==================== SECCIÓN DE CLIENTES (VISTA DE ADMINISTRADOR) ====================
@app.route("/clientes")
def clientes():
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("inicio"))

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

# ==================== SECCIÓN DE VENTAS (VISTA DE ADMINISTRADOR) ====================
@app.route("/ventas")
def ventas():
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("inicio"))

    lista_ventas = ventas_service.obtener_ventas()
    lista_clientes = clientes_service.obtener_todos_clientes_basico()
    lista_cursos = cursos_service.obtener_cursos()
    vendedores = usuarios_service.obtener_vendedores()

    total_ingresos = sum(float(v.get("monto") or 0) for v in lista_ventas)

    return render_template(
        "ventas.html",
        user=session["user"],
        ventas=lista_ventas,
        clientes=lista_clientes,
        cursos=lista_cursos,
        vendedores=vendedores,
        total_ingresos=total_ingresos
    )


@app.route("/ventas/registrar", methods=["POST"])
def registrar_venta():
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    try:
        cliente_ids_raw = request.form.getlist("cliente_ids")
        cliente_ids = [int(cid) for cid in cliente_ids_raw if cid.isdigit()]
        curso_id = int(request.form.get("curso_id") or 0)
        vendedor_id = int(request.form.get("vendedor_id") or 0)
        descuento = request.form.get("descuento", "").strip()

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
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    import tempfile
    from flask import send_file

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
    tmp.close()
    ventas_service.exportar_ventas_csv(tmp.name)

    return send_file(
        tmp.name,
        as_attachment=True,
        download_name=f"ventas_ccie_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
        mimetype="text/csv"
    )

# ==================== SECCIÓN DE CURSOS (VISTA DE ADMINISTRADOR) ====================
@app.route("/cursos")
def cursos():
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("inicio"))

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


# ==================== SECCIÓN DE USUARIOS Y CREDENCIALES (SOLO ADMIN) ====================
@app.route("/usuarios")
@app.route("/accesos")
def usuarios():
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("inicio"))

    lista_usuarios = usuarios_service.obtener_usuarios_web()

    return render_template(
        "accesos.html",
        user=session["user"],
        usuarios=lista_usuarios,
        total_usuarios=len(lista_usuarios)
    )


@app.route("/usuarios/guardar", methods=["POST"])
def guardar_usuario():
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    try:
        usuario_id = request.form.get("usuario_id", "").strip()
        foto_archivo = _guardar_foto_usuario(request.files.get("foto"))

        data = {
            "nombre": request.form.get("nombre", "").strip(),
            "email": request.form.get("email", "").strip(),
            "contrasena": request.form.get("contrasena", "").strip(),
            "perfil": request.form.get("perfil", "asesor"),
            "puesto": request.form.get("puesto", "").strip(),
            "telefono": request.form.get("telefono", "").strip(),
            "telefono_empresa": request.form.get("telefono_empresa", "").strip(),
            "foto_archivo": foto_archivo
        }

        if usuario_id:
            uid = int(usuario_id)
            es_propia_cuenta = (uid == session["user"]["id"])
            if es_propia_cuenta:
                # Permitimos al admin actualizar su propia credencial sin degradar su rol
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


# ==================== CREDENCIAL DIGITAL COMPARTIBLE (VISTA WEB / PDF) ====================
@app.route("/credencial/<int:usuario_id>")
def ver_credencial(usuario_id):
    credencial = usuarios_service.obtener_credencial_por_id(usuario_id)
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
        return redirect(url_for("inicio"))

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
        return redirect(url_for("inicio"))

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
