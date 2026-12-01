from flask import Flask, render_template, request, redirect, url_for, session, flash
from database import DatabaseManager
from services.auth_service import AuthService
from services.prospectos_service import ProspectosService
from services.usuarios_service import UsuariosService
from services.dashboard_service import DashboardService

app = Flask(__name__)
# Clave secreta necesaria en Flask para proteger la sesión del usuario y poder mostrar mensajes flash
app.secret_key = "clave_secreta_crm"

# Inicializamos la conexión a MySQL y los servicios donde tenemos todas las consultas SQL
db = DatabaseManager()
auth_service = AuthService(db)
prospectos_service = ProspectosService(db)
usuarios_service = UsuariosService(db)
dashboard_service = DashboardService(db)


# ==================== LOGIN Y SESIÓN ====================
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    # Si el usuario ya había iniciado sesión, lo mandamos directo al panel para que no vuelva a loguearse
    if "user" in session:
        return redirect(url_for("panel"))

    # Cuando el usuario presiona "Ingresar" en el formulario (método POST)
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        # Validamos en la BD si el correo y la contraseña coinciden
        if auth_service.login(email, password):
            # Guardamos los datos del usuario (id, nombre, email, perfil) en la sesión del navegador
            session["user"] = auth_service.get_current_user()
            return redirect(url_for("panel"))
        else:
            flash("Correo o contraseña incorrectos")

    return render_template("login.html")


@app.route("/panel")
def panel():
    # Candado de seguridad: si alguien intenta entrar a /panel sin iniciar sesión, lo regresamos al login
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("panel.html", user=session["user"])


# ==================== SECCIÓN DE DASHBOARD (VISTA DE ADMINISTRADOR) ====================
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    # Por ahora estamos armando la vista de control del Administrador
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
    # 1. Verificamos que haya una sesión activa
    if "user" not in session:
        return redirect(url_for("login"))

    # 2. Candado de rol: solo el administrador tiene permiso de ver la papelera.
    # Si un asesor o directivo intenta entrar escribiendo /papelera en la URL, lo regresamos al panel.
    if session["user"]["perfil"] != "administrador":
        return redirect(url_for("panel"))

    # 3. Traemos de la base de datos:
    # - Los prospectos que están en estado 'Papelera' junto con las métricas (total y fecha del último enviado)
    # - La lista de todos los vendedores/asesores para poder reasignar el prospecto al restaurarlo
    datos_papelera = prospectos_service.obtener_datos_papelera()
    vendedores = usuarios_service.obtener_vendedores()

    # 4. Mandamos toda la información a la plantilla papelera.html
    return render_template(
        "papelera.html",
        user=session["user"],
        datos=datos_papelera,
        vendedores=vendedores
    )


@app.route("/papelera/restaurar/<int:prospecto_id>", methods=["POST"])
def restaurar_prospecto(prospecto_id):
    # Validamos de nuevo que solo el administrador pueda ejecutar esta acción
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    # Recibimos del formulario desplegable a qué asesor se le va a asignar (o reasignar) este prospecto
    nuevo_vendedor_id = request.form.get("vendedor_id")

    # Restauramos al prospecto a su estado anterior, limpiamos sus datos de papelera y le asignamos el asesor elegido
    estado_restaurado = prospectos_service.restaurar_de_papelera(prospecto_id, nuevo_vendedor_id)

    flash(f"Prospecto restaurado al CRM (Estado: '{estado_restaurado}') y asignado correctamente.", "success")
    return redirect(url_for("papelera"))


@app.route("/papelera/eliminar/<int:prospecto_id>", methods=["POST"])
def eliminar_definitivo_prospecto(prospecto_id):
    # Validamos que solo el administrador pueda borrar registros permanentemente de la BD
    if "user" not in session or session["user"]["perfil"] != "administrador":
        return redirect(url_for("login"))

    # Borramos definitivamente al prospecto de MySQL (desvinculándolo antes si estaba ligado a algún cliente)
    prospectos_service.eliminar_definitivamente(prospecto_id)

    flash("El prospecto fue eliminado permanentemente de la base de datos.", "danger")
    return redirect(url_for("papelera"))


@app.route("/logout")
def logout():
    # Limpiamos toda la sesión y regresamos a la pantalla de login
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
