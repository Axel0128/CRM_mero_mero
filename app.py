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
    SMTP_CONFIG,
)
from database import DatabaseManager
from services.auth_service import AuthService
from services.prospectos_service import ProspectosService
from services.clientes_service import ClientesService
from services.cursos_service import CursosService
from services.usuarios_service import UsuariosService
from services.dashboard_service import DashboardService
from services.ventas_service import VentasService
from services.administracion_service import AdministracionService, OPCIONES_SCORING_CLIENTES

app = Flask(__name__)
# Clave secreta necesaria en Flask para proteger la sesión del usuario y poder mostrar mensajes flash
app.secret_key = "clave_secreta_crm"

# Carpetas donde se guardan las imágenes subidas (banners de cursos y fotos de credenciales)
CARPETA_BANNERS = os.path.join(app.root_path, "static", "uploads", "banners")  # Ruta física para banners promocionales de cursos
CARPETA_FOTOS = os.path.join(app.root_path, "static", "uploads", "fotos")      # Ruta física para fotos de perfil/credenciales
os.makedirs(CARPETA_BANNERS, exist_ok=True)
os.makedirs(CARPETA_FOTOS, exist_ok=True)
EXTENSIONES_IMAGEN = {".png", ".jpg", ".jpeg", ".webp", ".svg"}  # Formatos de imagen permitidos para banners de cursos
EXTENSIONES_FOTO = {".png", ".jpg", ".jpeg", ".webp"}           # Formatos de imagen permitidos para fotos de credenciales


def _guardar_foto_usuario(archivo):
    """
    Valida y guarda la foto de perfil/credencial de un usuario en static/uploads/fotos/.
    Parámetros:
        archivo (FileStorage|None): Archivo recibido desde request.files.get('foto').
    """
    if not archivo or not archivo.filename:
        return None
    nombre_seguro = secure_filename(archivo.filename)  # Nombre saneado para evitar rutas maliciosas
    ext = os.path.splitext(nombre_seguro)[1].lower()   # Extensión en minúsculas del archivo subido
    if ext not in EXTENSIONES_FOTO:
        raise ValueError("La foto de credencial debe ser una imagen PNG, JPG, JPEG o WEBP.")
    nombre_final = f"foto_{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{nombre_seguro}"  # Nombre único con timestamp
    archivo.save(os.path.join(CARPETA_FOTOS, nombre_final))
    return nombre_final

# Inicializamos la conexión a MySQL y los servicios donde tenemos todas las consultas SQL
db = DatabaseManager()                              # Administrador de conexión MySQL/MariaDB
auth_service = AuthService(db)                      # Servicio de autenticación y validación de credenciales
prospectos_service = ProspectosService(db)          # Servicio de CRUD, seguimiento, scoring y papelera de prospectos
clientes_service = ClientesService(db)              # Servicio de administración de clientes/alumnos
cursos_service = CursosService(db)                  # Servicio de administración del catálogo de cursos
usuarios_service = UsuariosService(db)              # Servicio de usuarios, credenciales digitales y metas
dashboard_service = DashboardService(db)            # Servicio de métricas para inicio y dashboard administrativo
ventas_service = VentasService(db)                  # Servicio de registro y exportación de ventas
ventas_service = VentasService(db)                  # Instancia de servicio de ventas
admin_service = AdministracionService(db)           # Servicio administrativo (constancias, facturación, calendario y ranking)


# ==================== LOGIN Y SESIÓN ====================
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    """Muestra el formulario de acceso (GET) y autentica credenciales de usuario (POST)."""
    # session["user"]: diccionario con los datos del usuario autenticado actualmente
    if "user" in session:
        return redirect(url_for("inicio"))

    if request.method == "POST":
        # Campos del formulario de inicio de sesión
        email = request.form.get("email", "").strip()        # Correo electrónico ingresado por el usuario
        password = request.form.get("password", "").strip()  # Contraseña ingresada por el usuario

        if auth_service.login(email, password):
            session["user"] = auth_service.get_current_user()  # Almacena perfil e identidad en la sesión Flask
            return redirect(url_for("inicio"))
        else:
            flash(auth_service.last_error or "Correo o contraseña incorrectos")

    return render_template("login.html")


# ==================== PANTALLA DE INICIO (INDEX) ====================
@app.route("/inicio")
@app.route("/panel")
def inicio():
    """Renderiza el panel principal de bienvenida con KPIs del usuario y sincroniza sus datos de sesión."""
    if "user" not in session:
        return redirect(url_for("login"))

    datos_inicio = dashboard_service.obtener_datos_inicio_web(session["user"])
    u_ref = datos_inicio.get("usuario")  # Registro actualizado del usuario desde BD para refrescar la sesión
    if u_ref:
        # Actualiza session["user"] con campos de perfil y credencial digital vigentes
        session["user"] = {
            "id": u_ref["id"],                                     # ID interno del usuario en tabla usuarios
            "nombre": u_ref["nombre"],                             # Nombre completo del usuario
            "email": u_ref["email"],                               # Correo institucional
            "perfil": u_ref["perfil"],                             # Rol ('administrador', 'directivo', 'asesor')
            "puesto": u_ref.get("puesto_raw", ""),                 # Puesto laboral configurado
            "telefono": u_ref.get("telefono", ""),                 # Teléfono directo del usuario
            "telefono_empresa": u_ref.get("telefono_empresa", ""), # Teléfono corporativo
            "foto_archivo": u_ref.get("foto_archivo", "")          # Nombre de archivo de foto de credencial
        }
        session.modified = True

    return render_template(
        "inicio.html",
        user=session["user"],  # Datos del usuario en sesión
        datos=datos_inicio     # Métricas y accesos rápidos para la vista de inicio
    )


# ==================== SECCIÓN DE PROSPECTOS ====================
@app.route("/prospectos")
def prospectos():
    """Lista los prospectos activos (filtrados por vendedor si el perfil es asesor) y catálogos del formulario."""
    if "user" not in session:
        return redirect(url_for("login"))

    es_asesor = session["user"]["perfil"] == "asesor"
    vendedor_id = session["user"]["id"] if es_asesor else None  # Filtra solo prospectos propios si es asesor

    lista_prospectos = prospectos_service.obtener_prospectos_web(vendedor_id)
    vendedores = usuarios_service.obtener_vendedores()

    return render_template(
        "prospectos.html",
        user=session["user"],
        prospectos=lista_prospectos,                                        # Lista de prospectos activos a mostrar en tabla
        vendedores=vendedores,                                              # Lista de vendedores para asignación
        tipos_prospecto=TIPOS_PROSPECTO,                                    # Catálogo de tipos comerciales
        estados_prospecto=[e for e in ESTADOS_PROSPECTO if e != "Cerrado"], # Estados permitidos antes de convertir a cliente
        opciones_experiencia=OPCIONES_EXPERIENCIA,                          # Niveles de experiencia inmobiliaria
        acciones_seguimiento=ACCIONES_SEGUIMIENTO,                          # Catálogo de próximas acciones
        opciones_scoring=OPCIONES_SCORING,                                  # Criterios y puntajes de Lead Scoring
        secciones_ampi=SECCIONES_AMPI                                       # Diccionario de regiones y secciones AMPI
    )


@app.route("/prospectos/crear", methods=["POST"])
def crear_prospecto():
    """Procesa el alta de un nuevo prospecto desde el formulario web."""
    if "user" not in session:
        return redirect(url_for("login"))

    try:
        es_asesor = session["user"]["perfil"] == "asesor"
        # Campo request.form['vendedor_id']: ID del vendedor asignado (para asesores se fuerza su propio ID)
        vendedor_id = session["user"]["id"] if es_asesor else (request.form.get("vendedor_id") or None)
        if vendedor_id:
            vendedor_id = int(vendedor_id)

        # Campo request.form['fecha_nacimiento']: fecha en formato HTML YYYY-MM-DD convertida a DD/MM/YYYY
        fecha_nac_raw = request.form.get("fecha_nacimiento", "").strip()
        fecha_nac = None
        if fecha_nac_raw:
            try:
                fecha_nac = datetime.strptime(fecha_nac_raw, "%Y-%m-%d").strftime("%d/%m/%Y")
            except ValueError:
                fecha_nac = fecha_nac_raw

        # Diccionario de campos capturados del formulario de creación de prospecto
        data = {
            "nombre": request.form.get("nombre", "").strip(),                     # Nombre(s) del prospecto (obligatorio)
            "apellido_paterno": request.form.get("apellido_paterno", "").strip(), # Apellido paterno (obligatorio)
            "apellido_materno": request.form.get("apellido_materno", "").strip(), # Apellido materno (opcional)
            "telefono": request.form.get("telefono", "").strip(),                 # Teléfono de contacto
            "correo": request.form.get("correo", "").strip(),                     # Correo electrónico
            "direccion": request.form.get("direccion", "").strip(),               # Domicilio
            "fecha_nacimiento": fecha_nac,                                        # Fecha de nacimiento formateada
            "edad": request.form.get("edad", "").strip() or None,                 # Edad calculada o ingresada
            "grado_estudios": request.form.get("grado_estudios", "Sin experiencia"), # Nivel de experiencia inmobiliaria
            "rfc": request.form.get("rfc", "").strip(),                           # RFC del prospecto
            "tipo_prospecto": request.form.get("tipo_prospecto", "No Asociado"),  # Clasificación AMPI/CCIE
            "numero_seccion": request.form.get("numero_seccion", "").strip(),     # Región AMPI (si es Afiliado/Asociado)
            "nombre_seccion": request.form.get("nombre_seccion", "").strip(),     # Ciudad/sección AMPI
            "vendedor_id": vendedor_id,                                           # ID del vendedor responsable
            "estado": request.form.get("estado", "Nuevo")                         # Etapa inicial del embudo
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
    """
    Actualiza los datos de un prospecto existente.
    Parámetros de ruta:
        prospecto_id (int): ID del prospecto a modificar.
    """
    if "user" not in session:
        return redirect(url_for("login"))

    try:
        es_asesor = session["user"]["perfil"] == "asesor"
        # Campo request.form['vendedor_id']: nuevo vendedor asignado (bloqueado al propio ID si es asesor)
        vendedor_id = session["user"]["id"] if es_asesor else (request.form.get("vendedor_id") or None)
        if vendedor_id:
            vendedor_id = int(vendedor_id)

        # Campo request.form['fecha_nacimiento']: fecha YYYY-MM-DD convertida a DD/MM/YYYY
        fecha_nac_raw = request.form.get("fecha_nacimiento", "").strip()
        fecha_nac = None
        if fecha_nac_raw:
            try:
                fecha_nac = datetime.strptime(fecha_nac_raw, "%Y-%m-%d").strftime("%d/%m/%Y")
            except ValueError:
                fecha_nac = fecha_nac_raw

        # Campos del formulario de edición de prospecto
        data = {
            "nombre": request.form.get("nombre", "").strip(),                     # Nombre(s) del prospecto
            "apellido_paterno": request.form.get("apellido_paterno", "").strip(), # Apellido paterno
            "apellido_materno": request.form.get("apellido_materno", "").strip(), # Apellido materno
            "telefono": request.form.get("telefono", "").strip(),                 # Teléfono de contacto
            "correo": request.form.get("correo", "").strip(),                     # Correo electrónico
            "direccion": request.form.get("direccion", "").strip(),               # Domicilio
            "fecha_nacimiento": fecha_nac,                                        # Fecha de nacimiento
            "edad": request.form.get("edad", "").strip() or None,                 # Edad del prospecto
            "grado_estudios": request.form.get("grado_estudios", "Sin experiencia"), # Experiencia inmobiliaria
            "rfc": request.form.get("rfc", "").strip(),                           # RFC
            "tipo_prospecto": request.form.get("tipo_prospecto", "No Asociado"),  # Tipo comercial
            "numero_seccion": request.form.get("numero_seccion", "").strip(),     # Región AMPI
            "nombre_seccion": request.form.get("nombre_seccion", "").strip(),     # Sección/ciudad AMPI
            "vendedor_id": vendedor_id,                                           # ID del vendedor asignado
            "estado": request.form.get("estado", "Nuevo")                         # Etapa actual en el embudo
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
    """
    Agrega una nota a la bitácora del prospecto, programa la próxima acción y actualiza su estado.
    Parámetros de ruta:
        prospecto_id (int): ID del prospecto al que se registra el seguimiento.
    """
    if "user" not in session:
        return redirect(url_for("login"))

    try:
        # Campos del formulario de seguimiento comercial
        nuevo_estado = request.form.get("estado", "").strip()                               # Nuevo estado opcional en el embudo
        accion_realizada = request.form.get("accion_realizada", "").strip()                 # Medio de contacto usado (Llamada, WhatsApp, etc.)
        comentarios = request.form.get("comentarios", "").strip()                           # Resumen de lo conversado con el prospecto
        proxima_accion = request.form.get("proxima_accion", "Sin acción pendiente (Finalizado)") # Siguiente acción a programar
        fecha_str = request.form.get("fecha_proxima", "").strip()                           # Fecha programada (YYYY-MM-DD)
        hora_str = request.form.get("hora_proxima", "11:00").strip() or "11:00"             # Hora programada (HH:MM, por defecto 11:00)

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
    """
    Calcula y guarda el puntaje de Lead Scoring de un prospecto según criterios marcados.
    Parámetros de ruta:
        prospecto_id (int): ID del prospecto evaluado.
    """
    if "user" not in session:
        return redirect(url_for("login"))

    try:
        # request.form.getlist('criterios'): lista de puntajes numéricos seleccionados en checkboxes
        puntos_lista = request.form.getlist("criterios")
        total_puntos = sum(int(p) for p in puntos_lista)
        prospectos_service.guardar_scoring(prospecto_id, total_puntos)
        flash(f"Lead Scoring actualizado: {total_puntos} puntos.", "success")
    except Exception as e:
        flash(f"Error al actualizar puntuación: {e}", "danger")

    return redirect(url_for("prospectos"))


@app.route("/prospectos/convertir/<int:prospecto_id>", methods=["POST"])
def convertir_prospecto(prospecto_id):
    """
    Convierte un prospecto activo en cliente generando su matrícula A-AAAA-NNNN.
    Parámetros de ruta:
        prospecto_id (int): ID del prospecto a convertir.
    """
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
    """
    Mueve un prospecto a la papelera de auditoría guardando usuario y motivo.
    Parámetros de ruta:
        prospecto_id (int): ID del prospecto enviado a papelera.
    """
    if "user" not in session:
        return redirect(url_for("login"))

    try:
        # request.form['motivo']: justificación obligatoria del descarte del prospecto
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
    """Muestra el directorio completo de clientes/alumnos y su historial de cursos (solo administrador)."""
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("inicio"))

    lista_clientes = clientes_service.obtener_clientes_detalle_web()
    return render_template(
        "clientes.html",
        user=session["user"],
        clientes=lista_clientes,                        # Lista de clientes con cursos comprados
        grados_estudios=GRADOS_ESTUDIOS_CLIENTE         # Catálogo de escolaridad para edición
    )


@app.route("/clientes/editar/<numero_alumno>", methods=["POST"])
def editar_cliente(numero_alumno):
    """
    Actualiza los datos generales de un cliente identificado por su matrícula.
    Parámetros de ruta:
        numero_alumno (str): Matrícula única del cliente (ej. 'A-2026-0001').
    """
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    try:
        # Campos del formulario de edición de cliente
        data = {
            "nombre": request.form.get("nombre", "").strip(),                     # Nombre completo del alumno
            "telefono": request.form.get("telefono", "").strip(),                 # Teléfono de contacto
            "correo": request.form.get("correo", "").strip(),                     # Correo electrónico
            "direccion": request.form.get("direccion", "").strip(),               # Domicilio
            "fecha_nacimiento": request.form.get("fecha_nacimiento", "").strip() or None, # Fecha de nacimiento
            "edad": request.form.get("edad", "").strip() or None,                 # Edad en años
            "grado_estudios": request.form.get("grado_estudios", "").strip(),     # Nivel de estudios
            "rfc": request.form.get("rfc", "").strip()                            # RFC del cliente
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
    """
    Elimina permanentemente un cliente y su historial asociado (solo administrador).
    Parámetros de ruta:
        numero_alumno (str): Matrícula única del cliente a eliminar.
    """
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
    """Muestra el historial de ventas e ingresos y los catálogos para registrar nuevas ventas."""
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("inicio"))

    lista_ventas = ventas_service.obtener_ventas()
    lista_clientes = clientes_service.obtener_todos_clientes_basico()
    lista_cursos = cursos_service.obtener_cursos()
    vendedores = usuarios_service.obtener_vendedores()

    total_ingresos = sum(float(v.get("monto") or 0) for v in lista_ventas)  # Suma acumulada de todas las ventas

    return render_template(
        "ventas.html",
        user=session["user"],
        ventas=lista_ventas,              # Lista de ventas registradas
        clientes=lista_clientes,          # Lista básica de clientes para el selector múltiple
        cursos=lista_cursos,              # Catálogo de cursos con sus 4 tarifas
        vendedores=vendedores,            # Lista de vendedores disponibles
        total_ingresos=total_ingresos     # Total monetario recaudado en MXN
    )


@app.route("/ventas/registrar", methods=["POST"])
def registrar_venta():
    """Registra una venta para uno o varios clientes calculando tarifa por tipo y descuento."""
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    try:
        # Campos del formulario de registro de venta
        cliente_ids_raw = request.form.getlist("cliente_ids")               # IDs de clientes seleccionados (soporta venta múltiple)
        cliente_ids = [int(cid) for cid in cliente_ids_raw if cid.isdigit()]
        curso_id = int(request.form.get("curso_id") or 0)                   # ID del curso vendido
        vendedor_id = int(request.form.get("vendedor_id") or 0)             # ID del vendedor que cierra la venta
        descuento = request.form.get("descuento", "").strip()               # Porcentaje o monto de descuento aplicado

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
    """Genera y descarga un archivo CSV con el historial completo de ventas."""
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    import tempfile
    from flask import send_file

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")  # Archivo temporal para construir el CSV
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
    """Muestra el catálogo de cursos con sus tarifas, modalidades, cupos y banners."""
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("inicio"))

    lista_cursos = cursos_service.obtener_cursos_detalle_web()
    return render_template(
        "cursos.html",
        user=session["user"],
        cursos=lista_cursos,     # Lista de cursos con detalle extendido
        tipos_curso=TIPOS_CURSO  # Catálogo de tipos de programa académico
    )


@app.route("/cursos/guardar", methods=["POST"])
def guardar_curso():
    """Crea o actualiza un curso del catálogo, incluyendo la subida opcional de su imagen banner."""
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    try:
        # request.form['curso_id']: vacío si es alta nueva; ID numérico si es edición
        curso_id = request.form.get("curso_id", "").strip()
        banner_filename = None

        # request.files['banner_file']: imagen promocional opcional del curso
        archivo_banner = request.files.get("banner_file")
        if archivo_banner and archivo_banner.filename:
            nombre_seguro = secure_filename(archivo_banner.filename)
            _, ext = os.path.splitext(nombre_seguro.lower())
            if ext in EXTENSIONES_IMAGEN:
                marca_tiempo = datetime.now().strftime("%Y%m%d%H%M%S")
                banner_filename = f"{marca_tiempo}_{nombre_seguro}"
                archivo_banner.save(os.path.join(CARPETA_BANNERS, banner_filename))

        # Campos del formulario de creación/edición de curso
        data = {
            "nombre": request.form.get("nombre", "").strip(),                     # Nombre del curso (obligatorio)
            "descripcion": request.form.get("descripcion", "").strip(),           # Descripción resumida
            "tipo": request.form.get("tipo", "Curso"),                            # Categoría (Curso, Diplomado, Taller, etc.)
            "modalidad": request.form.get("modalidad", "Virtual"),                # Modalidad (Virtual, Presencial, Híbrida)
            "estatus": request.form.get("estatus", "En venta"),                   # Disponibilidad comercial
            "duracion": request.form.get("duracion", "").strip(),                 # Duración en horas o sesiones
            "cupo_minimo": request.form.get("cupo_minimo", "15"),                # Mínimo de alumnos para apertura
            "certificacion_conocer": request.form.get("certificacion_conocer", "No"), # 'Sí' o 'No' si otorga CONOCER
            "costo_afiliado": request.form.get("costo_afiliado", "0"),          # Tarifa para Afiliado
            "costo_asociado": request.form.get("costo_asociado", "0"),          # Tarifa para Asociado
            "costo_no_asociado": request.form.get("costo_no_asociado", "0"),    # Tarifa para No Asociado
            "costo_ccie": request.form.get("costo_ccie", "0"),                  # Tarifa especial CCIE
            "temario": request.form.get("temario", "").strip(),                   # Temario o contenido detallado
            "banner_archivo": banner_filename                                     # Nombre del archivo de banner guardado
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
    """
    Elimina un curso del catálogo si no tiene restricciones referenciales.
    Parámetros de ruta:
        curso_id (int): ID del curso a eliminar.
    """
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
    """Muestra la gestión de cuentas de acceso y credenciales digitales del equipo (solo administrador)."""
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("inicio"))

    lista_usuarios = usuarios_service.obtener_usuarios_web()

    return render_template(
        "accesos.html",
        user=session["user"],
        usuarios=lista_usuarios,             # Lista de usuarios registrados con datos de credencial
        total_usuarios=len(lista_usuarios)   # Conteo total de cuentas activas
    )


@app.route("/usuarios/guardar", methods=["POST"])
def guardar_usuario():
    """Crea o actualiza un usuario y su credencial digital (foto, puesto y teléfonos)."""
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    try:
        # request.form['usuario_id']: vacío para usuario nuevo; ID para edición
        usuario_id = request.form.get("usuario_id", "").strip()
        # request.files['foto']: imagen opcional para la credencial digital del usuario
        foto_archivo = _guardar_foto_usuario(request.files.get("foto"))

        # Campos del formulario de usuario y credencial
        data = {
            "nombre": request.form.get("nombre", "").strip(),                     # Nombre completo del usuario
            "email": request.form.get("email", "").strip(),                       # Correo único de acceso
            "contrasena": request.form.get("contrasena", "").strip(),             # Contraseña (opcional al editar para conservar la actual)
            "perfil": request.form.get("perfil", "asesor"),                       # Rol ('administrador', 'directivo', 'asesor')
            "puesto": request.form.get("puesto", "").strip(),                     # Cargo o puesto mostrado en credencial
            "telefono": request.form.get("telefono", "").strip(),                 # Teléfono directo/personal
            "telefono_empresa": request.form.get("telefono_empresa", "").strip(), # Teléfono de empresa/oficina
            "foto_archivo": foto_archivo                                          # Nombre de la foto guardada (o None)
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
                    # Sincroniza los nuevos datos de credencial dentro de session["user"]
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
    """
    Vista pública/imprimible de la credencial digital del colaborador con código QR.
    Parámetros de ruta:
        usuario_id (int): ID del usuario cuya credencial se consulta.
    Parámetros query (request.args):
        print (str): Si es '1', activa la impresión automática al cargar la página.
    """
    credencial = usuarios_service.obtener_credencial_por_id(usuario_id)
    if not credencial:
        abort(404)

    url_publica = url_for("ver_credencial", usuario_id=usuario_id, _external=True)  # URL absoluta compartible/QR
    auto_print = request.args.get("print") == "1"  # Bandera para disparar window.print() en la plantilla

    return render_template(
        "credencial.html",
        cred=credencial,                       # Datos de la credencial del usuario
        url_publica=url_publica,               # Enlace público codificado en el QR
        auto_print=auto_print,                 # Indica si se imprime automáticamente
        esta_logueado=("user" in session)      # Indica si hay sesión activa para mostrar botón de regreso
    )


@app.route("/usuarios/eliminar/<int:usuario_id>", methods=["POST"])
def eliminar_usuario(usuario_id):
    """
    Elimina permanentemente una cuenta de usuario distinta a la del administrador activo.
    Parámetros de ruta:
        usuario_id (int): ID del usuario a eliminar.
    """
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
    """Muestra el tablero ejecutivo con métricas globales, rendimiento por vendedor y últimos prospectos."""
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("inicio"))

    datos_dashboard = dashboard_service.obtener_datos_dashboard_admin_web()
    meta_actual = usuarios_service.obtener_meta_general()

    return render_template(
        "dashboard.html",
        user=session["user"],
        datos=datos_dashboard,    # Métricas consolidadas, ventas por vendedor y últimos prospectos
        meta_actual=meta_actual   # Meta general vigente en MXN
    )


@app.route("/dashboard/meta", methods=["POST"])
def definir_meta_general():
    """Actualiza la meta general de ventas para todo el equipo comercial."""
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    try:
        # request.form['meta_ventas']: monto objetivo en MXN asignado a todos los vendedores
        nueva_meta = float(request.form.get("meta_ventas") or 0)
        usuarios_service.definir_meta_general(nueva_meta)
        flash(f"Meta general actualizada a ${nueva_meta:,.2f} para todos los vendedores.", "success")
    except ValueError:
        flash("Por favor ingresa un monto numérico válido para la meta.", "danger")

    return redirect(url_for("dashboard"))


# ==================== SECCIÓN DE PAPELERA (SOLO ADMINISTRADOR) ====================
@app.route("/papelera")
def papelera():
    """Muestra la papelera de prospectos descartados con datos de auditoría (solo administrador)."""
    if "user" not in session:
        return redirect(url_for("login"))

    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("inicio"))

    datos_papelera = prospectos_service.obtener_datos_papelera()
    vendedores = usuarios_service.obtener_vendedores()

    return render_template(
        "papelera.html",
        user=session["user"],
        datos=datos_papelera,    # Lista de prospectos en papelera y métricas de auditoría
        vendedores=vendedores    # Vendedores disponibles para reasignación al restaurar
    )


@app.route("/papelera/restaurar/<int:prospecto_id>", methods=["POST"])
def restaurar_prospecto(prospecto_id):
    """
    Restaura un prospecto desde la papelera a su estado anterior y lo reasigna a un vendedor.
    Parámetros de ruta:
        prospecto_id (int): ID del prospecto a restaurar.
    """
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    # request.form['vendedor_id']: ID del vendedor al que se reasignará el prospecto restaurado
    nuevo_vendedor_id = request.form.get("vendedor_id")
    estado_restaurado = prospectos_service.restaurar_de_papelera(prospecto_id, nuevo_vendedor_id)
    flash(f"Prospecto restaurado al CRM (Estado: '{estado_restaurado}') y asignado correctamente.", "success")
    return redirect(url_for("papelera"))


@app.route("/papelera/eliminar/<int:prospecto_id>", methods=["POST"])
def eliminar_definitivo_prospecto(prospecto_id):
    """
    Elimina de manera definitiva un prospecto de la base de datos.
    Parámetros de ruta:
        prospecto_id (int): ID del prospecto a borrar permanentemente.
    """
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    prospectos_service.eliminar_definitivamente(prospecto_id)
    flash("El prospecto fue eliminado permanentemente de la base de datos.", "danger")
    return redirect(url_for("papelera"))

# ==================== CLASIFICACIONES (SCORING PROSPECTOS Y CLIENTES) ====================
@app.route("/clasificaciones")
def clasificaciones():
    """Muestra el ranking de calificación (Lead Scoring) de prospectos y scoring de recompra de clientes."""
    if "user" not in session:
        return redirect(url_for("login"))

    es_asesor = session["user"]["perfil"] == "asesor"
    vendedor_id = session["user"]["id"] if es_asesor else None

    ranking_prospectos = prospectos_service.obtener_clasificaciones(vendedor_id)
    ranking_clientes = admin_service.obtener_ranking_clientes(vendedor_id)

    return render_template(
        "clasificaciones.html",
        user=session["user"],
        prospectos=ranking_prospectos,                           # Prospectos ordenados por puntuación
        clientes=ranking_clientes,                               # Clientes ordenados por puntuación de recompra
        opciones_scoring_clientes=OPCIONES_SCORING_CLIENTES      # Criterios de scoring de recompra
    )


@app.route("/clientes/scoring/<int:cliente_id>", methods=["POST"])
def guardar_scoring_cliente(cliente_id):
    """
    Guarda la puntuación de recompra y notas comerciales de un cliente.
    Parámetros de ruta:
        cliente_id (int): ID del cliente evaluado.
    """
    if "user" not in session:
        return redirect(url_for("login"))

    try:
        # request.form.getlist('criterios'): puntajes seleccionados de recompra
        puntos = sum(int(p) for p in request.form.getlist("criterios"))
        # request.form['notas_comerciales']: observaciones comerciales sobre futuras oportunidades
        notas = request.form.get("notas_comerciales", "")
        admin_service.guardar_scoring_cliente(cliente_id, puntos, notas)
        flash(f"Calificación comercial de recompra actualizada: {puntos} pts.", "success")
    except Exception as e:
        flash(f"Error al guardar calificación del cliente: {e}", "danger")

    return redirect(url_for("clasificaciones"))


# ==================== CONSTANCIAS (GENERACIÓN PDF Y ENVÍO DIRECTO) ====================
@app.route("/constancias")
def constancias():
    """Muestra el módulo de constancias emitidas y ventas pendientes de constancia (admin y directivo)."""
    if "user" not in session or session["user"]["perfil"] not in ["administrador", "directivo"]:
        return redirect(url_for("inicio"))

    return render_template(
        "constancias.html",
        user=session["user"],
        constancias=admin_service.obtener_constancias(),                # Historial de constancias generadas
        ventas_pendientes=admin_service.obtener_ventas_sin_constancia(), # Ventas sin constancia emitida aún
        clientes=clientes_service.obtener_todos_clientes_basico(),      # Catálogo de clientes para emisión manual
        cursos=cursos_service.obtener_cursos()                          # Catálogo de cursos acreditables
    )


@app.route("/constancias/generar", methods=["POST"])
def generar_constancia():
    """Genera el PDF de una constancia y opcionalmente la envía por correo electrónico al cliente."""
    if "user" not in session or session["user"]["perfil"] not in ["administrador", "directivo"]:
        return redirect(url_for("inicio"))

    try:
        # Campos del formulario de emisión de constancia
        cliente_id = int(request.form.get("cliente_id"))                      # ID del alumno receptor
        curso_id = int(request.form.get("curso_id"))                          # ID del curso acreditado
        venta_id = request.form.get("venta_id") or None                       # ID opcional de la venta vinculada
        horas = request.form.get("horas_acreditadas", "").strip() or None     # Horas personalizadas a imprimir
        enviar_ahora = request.form.get("enviar_ahora") == "1"                # '1' si se debe enviar inmediatamente por SMTP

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
    """
    Envía por correo electrónico una constancia PDF ya generada.
    Parámetros de ruta:
        constancia_id (int): ID de la constancia en la tabla constancias.
    """
    if "user" not in session or session["user"]["perfil"] not in ["administrador", "directivo"]:
        return redirect(url_for("inicio"))

    try:
        correo = admin_service.enviar_constancia_por_correo(constancia_id, SMTP_CONFIG)
        flash(f"Constancia enviada exitosamente a {correo}.", "success")
    except Exception as e:
        flash(f"Error al enviar correo: {e}", "danger")

    return redirect(url_for("constancias"))


# ==================== FACTURACIÓN (CONTROL Y ENVÍO DE CFDI) ====================
@app.route("/facturacion")
def facturacion():
    """Muestra el listado de solicitudes/facturas CFDI y las ventas disponibles para facturar."""
    if "user" not in session or session["user"]["perfil"] not in ["administrador", "directivo"]:
        return redirect(url_for("inicio"))

    return render_template(
        "facturacion.html",
        user=session["user"],
        facturas=admin_service.obtener_facturas(),                 # Historial de facturas solicitadas y timbradas
        ventas_facturables=admin_service.obtener_ventas_facturables() # Ventas pendientes de solicitud de factura
    )


@app.route("/facturacion/solicitar", methods=["POST"])
def solicitar_factura():
    """Registra una solicitud de factura CFDI usando los datos fiscales enviados en request.form."""
    if "user" not in session or session["user"]["perfil"] not in ["administrador", "directivo"]:
        return redirect(url_for("inicio"))

    try:
        # request.form contiene: venta_id, cliente_id, rfc, razon_social, regimen_fiscal, codigo_postal, uso_cfdi, forma_pago
        admin_service.solicitar_factura(request.form)
        flash("Solicitud de factura registrada y datos fiscales guardados.", "success")
    except Exception as e:
        flash(f"Error al registrar factura: {e}", "danger")

    return redirect(url_for("facturacion"))


@app.route("/facturacion/timbrar/<int:factura_id>", methods=["POST"])
def timbrar_factura(factura_id):
    """
    Carga el UUID fiscal y los archivos PDF/XML de una factura timbrada, con envío opcional por correo.
    Parámetros de ruta:
        factura_id (int): ID de la factura en la tabla facturas.
    """
    if "user" not in session or session["user"]["perfil"] not in ["administrador", "directivo"]:
        return redirect(url_for("inicio"))

    try:
        # Campos y archivos del formulario de timbrado CFDI
        uuid_sat = request.form.get("folio_fiscal_uuid", "")  # Folio fiscal UUID asignado por el SAT
        pdf_file = request.files.get("archivo_pdf")           # Representación impresa en PDF de la factura
        xml_file = request.files.get("archivo_xml")           # Comprobante XML timbrado del CFDI

        pdf_nombre = None
        xml_nombre = None
        if pdf_file and pdf_file.filename:
            pdf_nombre = f"FAC_{factura_id}_{secure_filename(pdf_file.filename)}"
            pdf_file.save(os.path.join(admin_service.dir_facturas, pdf_nombre))
        if xml_file and xml_file.filename:
            xml_nombre = f"FAC_{factura_id}_{secure_filename(xml_file.filename)}"
            xml_file.save(os.path.join(admin_service.dir_facturas, xml_nombre))

        admin_service.timbrar_y_subir_factura(factura_id, uuid_sat, pdf_nombre, xml_nombre)

        # request.form['enviar_ahora']: si es '1', envía de inmediato el PDF y XML al cliente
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
    """
    Envía por correo los archivos PDF y XML de una factura timbrada al cliente.
    Parámetros de ruta:
        factura_id (int): ID de la factura a enviar.
    """
    if "user" not in session or session["user"]["perfil"] not in ["administrador", "directivo"]:
        return redirect(url_for("inicio"))

    try:
        correo = admin_service.enviar_factura_por_correo(factura_id, SMTP_CONFIG)
        flash(f"Factura enviada por correo a {correo}.", "success")
    except Exception as e:
        flash(f"Error al enviar factura: {e}", "danger")

    return redirect(url_for("facturacion"))

    # ==================== CALENDARIO Y AGENDA OPERATIVA ====================
@app.route("/calendario")
def calendario():
    """Muestra la agenda de eventos personales, globales y seguimientos de prospectos."""
    if "user" not in session:
        return redirect(url_for("login"))

    eventos = admin_service.obtener_eventos_calendario(
        session["user"]["id"],
        session["user"]["perfil"]
    )
    return render_template(
        "calendario.html",
        user=session["user"],
        eventos=eventos  # Lista unificada de eventos de agenda y seguimientos
    )


@app.route("/calendario/crear", methods=["POST"])
def crear_evento_calendario():
    """Registra una nueva actividad en agenda_eventos con los datos de request.form."""
    if "user" not in session:
        return redirect(url_for("login"))

    try:
        # request.form contiene: titulo, categoria, descripcion, fecha_inicio, fecha_fin, visibilidad
        admin_service.crear_evento_calendario(request.form, session["user"]["id"])
        flash("Actividad agregada al calendario correctamente.", "success")
    except Exception as e:
        flash(f"Error al guardar actividad: {e}", "danger")

    return redirect(url_for("calendario"))


@app.route("/calendario/completar/<int:evento_id>", methods=["POST"])
def completar_evento_calendario(evento_id):
    """
    Alterna el estado completado/pendiente de un evento del calendario.
    Parámetros de ruta:
        evento_id (int): ID del evento en agenda_eventos.
    """
    if "user" not in session:
        return redirect(url_for("login"))

    admin_service.alternar_completado_evento(evento_id)
    return redirect(url_for("calendario"))


@app.route("/calendario/eliminar/<int:evento_id>", methods=["POST"])
def eliminar_evento_calendario(evento_id):
    """
    Elimina un evento de agenda_eventos.
    Parámetros de ruta:
        evento_id (int): ID del evento a eliminar.
    """
    if "user" not in session:
        return redirect(url_for("login"))

    admin_service.eliminar_evento_calendario(evento_id)
    flash("Actividad eliminada del calendario.", "danger")
    return redirect(url_for("calendario"))

@app.route("/logout")
def logout():
    """Cierra la sesión del usuario limpiando session y redirige al login."""
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
