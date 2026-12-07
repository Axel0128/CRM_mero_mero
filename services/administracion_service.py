"""
Servicio administrativo integral:
1. Calificación comercial de clientes (Scoring de recompra y fidelización).
2. Generación de Constancias oficiales en PDF con QR y envío directo por correo.
3. Control, carga de CFDI (PDF/XML) y envío de Facturas.
4. Calendario y agenda operativa (tareas, reuniones, citas y seguimientos).
"""
import os
import smtplib
from datetime import datetime
from email.message import EmailMessage

import qrcode
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


# Criterios ponderados (criterio, puntos) para evaluar la probabilidad de recompra de un cliente
OPCIONES_SCORING_CLIENTES = [
    ("Ya completó 1 o más cursos con éxito en CCIE", 25),            # Historial satisfactorio previo
    ("Mostró interés en certificación CONOCER o diplomado", 30),     # Interés en programas de mayor valor
    ("Es Afiliado o Asociado activo de sección AMPI", 20),           # Membresía gremial con tarifa preferencial
    ("Pertenece a inmobiliaria / compra capacitación para equipo", 25),  # Potencial de venta grupal/corporativa
    ("Responde rápido y mantiene contacto frecuente", 15),           # Alta receptividad comercial
    ("Ha referido colegas o alumnos anteriormente", 20),             # Promotor activo de la marca
]


class AdministracionService:
    """Centraliza scoring de clientes, emisión/envío de constancias, facturación CFDI y agenda operativa."""

    def __init__(self, db_manager, base_static_dir="static"):
        # Administrador de base de datos
        self.db = db_manager
        # Directorio donde se almacenan los PDF de constancias generadas
        self.dir_constancias = os.path.join(base_static_dir, "uploads", "constancias")
        # Directorio donde se almacenan los archivos PDF/XML de facturas CFDI
        self.dir_facturas = os.path.join(base_static_dir, "uploads", "facturas")
        os.makedirs(self.dir_constancias, exist_ok=True)
        os.makedirs(self.dir_facturas, exist_ok=True)


    # =========================================================================
    # 1. CALIFICACIÓN COMERCIAL DE CLIENTES (SCORING DE RECOMPRA)
    # =========================================================================
    def obtener_ranking_clientes(self, vendedor_id=None):
        """
        Obtiene el ranking de clientes ordenado por puntaje de recompra e inversión acumulada.

        Parámetros:
        - vendedor_id (int | None): Si se indica, filtra únicamente clientes asignados a ese asesor.

        Columnas SQL consultadas (`clientes` + `usuarios` + `ventas`):
        - c.id, c.numero_alumno, c.nombre, c.telefono, c.correo, c.tipo_cliente,
          c.numero_seccion, c.nombre_seccion, c.puntuacion_recompra, c.notas_comerciales.
        - u.nombre (alias `vendedor`): Nombre del asesor responsable.
        - COUNT(v.id) (`total_cursos`): Total de compras registradas.
        - SUM(v.monto) (`total_invertido`): Monto total invertido por el cliente.
        - MAX(v.fecha_venta) (`ultima_compra`): Fecha de la compra más reciente en `dd/mm/YYYY`.

        Claves calculadas agregadas a cada diccionario:
        - nivel_recompra (str): Clasificación ('VIP · Alta Recompra', 'Potencial · Recurrente' o 'Base · En seguimiento').
        - badge_clase (str): Clase visual CSS ('vip' >= 70 pts, 'potencial' >= 35 pts, 'base' < 35 pts).
        - probabilidad_recompra (str): Porcentaje estimado ('85 %', '55 %' o '25 %').
        - total_invertido (float): Importe total convertido a float.
        """
        filtro = "WHERE c.vendedor_id = ?" if vendedor_id is not None else ""
        params = (vendedor_id,) if vendedor_id is not None else ()

        clientes = self.db.fetch_all_dict(f"""
            SELECT c.id, c.numero_alumno, c.nombre, c.telefono, c.correo,
                   c.tipo_cliente, c.numero_seccion, c.nombre_seccion,
                   COALESCE(c.puntuacion_recompra, 0) as puntuacion_recompra,
                   c.notas_comerciales,
                   u.nombre as vendedor,
                   COUNT(v.id) as total_cursos,
                   COALESCE(SUM(v.monto), 0) as total_invertido,
                   DATE_FORMAT(MAX(v.fecha_venta), '%d/%m/%Y') as ultima_compra
            FROM clientes c
            LEFT JOIN usuarios u ON c.vendedor_id = u.id
            LEFT JOIN ventas v ON c.id = v.cliente_id
            {filtro}
            GROUP BY c.id
            ORDER BY puntuacion_recompra DESC, total_invertido DESC
        """, params)

        for c in clientes:
            score = int(c.get("puntuacion_recompra") or 0)
            if score >= 70:
                c["nivel_recompra"] = "VIP · Alta Recompra"
                c["badge_clase"] = "vip"
                c["probabilidad_recompra"] = "85 %"
            elif score >= 35:
                c["nivel_recompra"] = "Potencial · Recurrente"
                c["badge_clase"] = "potencial"
                c["probabilidad_recompra"] = "55 %"
            else:
                c["nivel_recompra"] = "Base · En seguimiento"
                c["badge_clase"] = "base"
                c["probabilidad_recompra"] = "25 %"
            c["total_invertido"] = float(c.get("total_invertido") or 0.0)

        return clientes

    def guardar_scoring_cliente(self, cliente_id, puntuacion, notas=""):
        """
        Guarda la puntuación de recompra y las notas comerciales de un cliente.

        Parámetros:
        - cliente_id (int): ID del cliente (`clientes.id`).
        - puntuacion (int | str): Puntaje acumulado del scoring de fidelización.
        - notas (str): Observaciones comerciales (se almacena NULL si está vacío).

        Columnas SQL actualizadas (`clientes`):
        - `puntuacion_recompra`, `notas_comerciales`.
        """
        self.db.execute_query(
            "UPDATE clientes SET puntuacion_recompra = ?, notas_comerciales = ? WHERE id = ?",
            (int(puntuacion), (notas or "").strip() or None, int(cliente_id))
        )

    # =========================================================================
    # 2. CONSTANCIAS PDF (GENERACIÓN + QR + ENVÍO DIRECTO POR CORREO)
    # =========================================================================
    def obtener_constancias(self):
        """
        Lista todas las constancias emitidas ordenadas de la más reciente a la más antigua.

        Columnas SQL consultadas (`constancias` + `clientes` + `cursos`):
        - `con.*`: id, folio, cliente_id, curso_id, venta_id, horas_acreditadas, archivo_pdf,
          fecha_emision, enviado_correo, fecha_envio.
        - `c.numero_alumno`, `c.nombre` (`cliente_nombre`), `c.correo` (`cliente_correo`), `c.telefono` (`cliente_telefono`).
        - `cur.nombre` (`curso_nombre`).
        - `fecha_emision_fmt`, `fecha_envio_fmt`: Fechas formateadas en `dd/mm/YYYY HH:MM`.
        """
        return self.db.fetch_all_dict("""
            SELECT con.*, c.numero_alumno, c.nombre as cliente_nombre, c.correo as cliente_correo,
                   c.telefono as cliente_telefono, cur.nombre as curso_nombre,
                   DATE_FORMAT(con.fecha_emision, '%d/%m/%Y %H:%i') as fecha_emision_fmt,
                   DATE_FORMAT(con.fecha_envio, '%d/%m/%Y %H:%i') as fecha_envio_fmt
            FROM constancias con
            JOIN clientes c ON con.cliente_id = c.id
            JOIN cursos cur ON con.curso_id = cur.id
            ORDER BY con.id DESC
        """)

    def obtener_ventas_sin_constancia(self):
        """
        Obtiene las ventas que aún no tienen una constancia generada (`constancias.id IS NULL`).

        Columnas SQL consultadas (`ventas` + `clientes` + `cursos`):
        - `v.id` (`venta_id`), `v.cliente_id`, `v.curso_id`, `c.numero_alumno`,
          `c.nombre` (`cliente_nombre`), `c.correo`, `cur.nombre` (`curso_nombre`),
          `cur.duracion`, `fecha_venta_fmt` (`dd/mm/YYYY`).
        """
        return self.db.fetch_all_dict("""
            SELECT v.id as venta_id, v.cliente_id, v.curso_id,
                   c.numero_alumno, c.nombre as cliente_nombre, c.correo,
                   cur.nombre as curso_nombre, cur.duracion,
                   DATE_FORMAT(v.fecha_venta, '%d/%m/%Y') as fecha_venta_fmt
            FROM ventas v
            JOIN clientes c ON v.cliente_id = c.id
            JOIN cursos cur ON v.curso_id = cur.id
            LEFT JOIN constancias con ON con.venta_id = v.id
            WHERE con.id IS NULL
            ORDER BY v.fecha_venta DESC
        """)

    def _generar_folio_constancia(self):
        """Genera el folio institucional consecutivo anual con formato `CCIE-YYYY-NNNN`."""
        anio = datetime.now().year
        row = self.db.fetch_one("SELECT COUNT(*) FROM constancias")
        consecutivo = (row[0] if row and row[0] else 0) + 1
        return f"CCIE-{anio}-{consecutivo:04d}"

    def generar_constancia_pdf(self, cliente_id, curso_id, venta_id=None, horas_custom=None, url_base="https://ccievirtual.org"):
        """
        Genera el archivo PDF horizontal tamaño carta de una constancia oficial con código QR de validación
        y registra la emisión en la tabla `constancias`.

        Parámetros:
        - cliente_id (int): ID del alumno/cliente (`clientes.id`).
        - curso_id (int): ID del curso acreditado (`cursos.id`).
        - venta_id (int | None): ID de la venta asociada (`ventas.id`), opcional.
        - horas_custom (str | None): Duración personalizada; si es vacía usa `cursos.duracion` o '20 horas'.
        - url_base (str): URL base para construir el enlace de verificación en el código QR.

        Columnas SQL insertadas (`constancias`):
        - `folio`, `cliente_id`, `curso_id`, `venta_id`, `horas_acreditadas`, `archivo_pdf`.

        Diccionario retornado:
        - folio (str): Folio único generado (ej. 'CCIE-2026-0001').
        - archivo_pdf (str): Nombre del archivo PDF guardado en `self.dir_constancias`.
        - ruta (str): Ruta absoluta/relativa completa del PDF en el servidor.
        """
        cliente = self.db.fetch_one_dict("SELECT * FROM clientes WHERE id = ?", (cliente_id,))
        curso = self.db.fetch_one_dict("SELECT * FROM cursos WHERE id = ?", (curso_id,))
        if not cliente or not curso:
            raise ValueError("Cliente o curso no encontrado para emitir la constancia.")

        folio = self._generar_folio_constancia()
        horas = (horas_custom or curso.get("duracion") or "20 horas").strip()
        nombre_archivo = f"{folio}_{cliente['numero_alumno']}.pdf"
        ruta_completa = os.path.join(self.dir_constancias, nombre_archivo)

        # Generar QR en memoria con URL de validación
        qr_img = qrcode.make(f"{url_base}/verificar-constancia/{folio}")
        qr_reader = ImageReader(qr_img.get_image())

        # Crear PDF horizontal tamaño carta con ReportLab
        c = canvas.Canvas(ruta_completa, pagesize=landscape(letter))
        ancho, alto = landscape(letter)

        # Marco institucional verde oscuro CCIE
        c.setStrokeColor(colors.HexColor("#103B32"))
        c.setLineWidth(4)
        c.rect(28, 28, ancho - 56, alto - 56)

        c.setStrokeColor(colors.HexColor("#649474"))
        c.setLineWidth(1.2)
        c.rect(36, 36, ancho - 72, alto - 72)

        # Encabezado
        c.setFillColor(colors.HexColor("#103B32"))
        c.setFont("Helvetica-Bold", 15)
        c.drawCentredString(ancho / 2, alto - 85, "CENTRO DE CAPACITACIÓN, INVESTIGACIÓN Y ESTADÍSTICA (CCIE)")

        c.setFillColor(colors.HexColor("#649474"))
        c.setFont("Helvetica-Bold", 11)
        c.drawCentredString(ancho / 2, alto - 105, "ASOCIACIÓN MEXICANA DE PROFESIONALES INMOBILIARIOS")

        c.setFillColor(colors.HexColor("#086B0C"))
        c.setFont("Helvetica-Bold", 26)
        c.drawCentredString(ancho / 2, alto - 155, "OTORGA LA PRESENTE CONSTANCIA A:")

        # Nombre del alumno
        c.setFillColor(colors.HexColor("#11151C"))
        c.setFont("Helvetica-Bold", 24)
        c.drawCentredString(ancho / 2, alto - 210, cliente["nombre"].upper())

        c.setStrokeColor(colors.HexColor("#DFE3E8"))
        c.line(150, alto - 222, ancho - 150, alto - 222)

        # Cuerpo y curso acreditado
        c.setFillColor(colors.HexColor("#4B5563"))
        c.setFont("Helvetica", 13)
        c.drawCentredString(ancho / 2, alto - 255, "Por haber concluido y acreditado satisfactoriamente el programa:")

        c.setFillColor(colors.HexColor("#103B32"))
        c.setFont("Helvetica-Bold", 18)
        c.drawCentredString(ancho / 2, alto - 290, curso["nombre"])

        c.setFillColor(colors.HexColor("#4B5563"))
        c.setFont("Helvetica", 12)
        fecha_texto = datetime.now().strftime("%d de %B de %Y")
        c.drawCentredString(
            ancho / 2,
            alto - 325,
            f"Con una duración curricular de {horas} · Matrícula: {cliente['numero_alumno']}"
        )
        c.drawCentredString(ancho / 2, alto - 345, f"Ciudad de México, a {fecha_texto}")

        # Firmas
        c.setStrokeColor(colors.HexColor("#103B32"))
        c.line(140, 120, 340, 120)
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(colors.HexColor("#11151C"))
        c.drawCentredString(240, 105, "Dirección Académica CCIE")

        c.line(ancho - 340, 120, ancho - 140, 120)
        c.drawCentredString(ancho - 240, 105, "Coordinación de Certificación")

        # Código QR y Folio en esquina inferior izquierda
        c.drawImage(qr_reader, 55, 52, width=72, height=72)
        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(colors.HexColor("#103B32"))
        c.drawString(135, 78, f"Folio de verificación: {folio}")
        c.setFont("Helvetica", 8)
        c.setFillColor(colors.HexColor("#62676D"))
        c.drawString(135, 65, "Valida la autenticidad de este documento escaneando el código QR.")

        c.showPage()
        c.save()

        self.db.execute_query("""
            INSERT INTO constancias (folio, cliente_id, curso_id, venta_id, horas_acreditadas, archivo_pdf)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (folio, cliente_id, curso_id, venta_id, horas, nombre_archivo))

        return {"folio": folio, "archivo_pdf": nombre_archivo, "ruta": ruta_completa}

    def enviar_constancia_por_correo(self, constancia_id, smtp_config):
        """
        Envía por correo SMTP la constancia PDF adjunta al alumno y marca `enviado_correo = 1`.

        Parámetros:
        - constancia_id (int): ID de la constancia (`constancias.id`).
        - smtp_config (dict): Configuración del servidor de correo:
            - host (str): Servidor SMTP.
            - port (int | str, default 587): Puerto STARTTLS.
            - user (str): Usuario/remitente de autenticación SMTP.
            - password (str): Contraseña o clave de aplicación SMTP.
            - from_name (str, opcional, default 'CCIE'): Nombre visible del remitente.

        Columnas SQL actualizadas (`constancias`):
        - `enviado_correo = 1`, `fecha_envio = NOW()`.

        Retorna:
        - str: Correo electrónico del cliente destinatario.
        """
        reg = self.db.fetch_one_dict("""
            SELECT con.*, c.nombre as cliente_nombre, c.correo as cliente_correo, cur.nombre as curso_nombre
            FROM constancias con
            JOIN clientes c ON con.cliente_id = c.id
            JOIN cursos cur ON con.curso_id = cur.id
            WHERE con.id = ?
        """, (constancia_id,))

        if not reg:
            raise ValueError("Constancia no encontrada.")
        if not reg.get("cliente_correo"):
            raise ValueError("El cliente no tiene un correo electrónico registrado en su expediente.")

        ruta_pdf = os.path.join(self.dir_constancias, reg["archivo_pdf"])
        if not os.path.exists(ruta_pdf):
            raise ValueError("El archivo PDF de la constancia no se encuentra en el servidor.")

        msg = EmailMessage()
        msg["Subject"] = f"Constancia Oficial CCIE - {reg['curso_nombre']} ({reg['folio']})"
        msg["From"] = f"{smtp_config.get('from_name', 'CCIE')} <{smtp_config['user']}>"
        msg["To"] = reg["cliente_correo"]
        msg.set_content(
            f"Estimado(a) {reg['cliente_nombre']},\n\n"
            f"Felicidades por concluir exitosamente el programa \"{reg['curso_nombre']}\".\n"
            f"Adjunto a este correo encontrarás tu Constancia Oficial con folio {reg['folio']}.\n\n"
            f"Atentamente,\n"
            f"Centro de Capacitación, Investigación y Estadística (CCIE)"
        )

        with open(ruta_pdf, "rb") as f:
            msg.add_attachment(
                f.read(),
                maintype="application",
                subtype="pdf",
                filename=reg["archivo_pdf"]
            )

        with smtplib.SMTP(smtp_config["host"], int(smtp_config.get("port", 587))) as server:
            server.starttls()
            server.login(smtp_config["user"], smtp_config["password"])
            server.send_message(msg)

        self.db.execute_query(
            "UPDATE constancias SET enviado_correo = 1, fecha_envio = NOW() WHERE id = ?",
            (constancia_id,)
        )
        return reg["cliente_correo"]

    # =========================================================================
    # 3. FACTURACIÓN (CONTROL DE SOLICITUDES + CARGA Y ENVÍO DE PDF/XML)
    # =========================================================================
    def obtener_facturas(self):
        """
        Obtiene todas las solicitudes y facturas CFDI ordenadas por estatus ('Solicitada', 'Timbrada', 'Cancelada').

        Columnas SQL consultadas (`facturas` + `clientes` + `ventas` + `cursos`):
        - `f.*`: id, venta_id, cliente_id, rfc, razon_social, regimen_fiscal, codigo_postal,
          uso_cfdi, forma_pago, estatus, folio_fiscal_uuid, archivo_pdf, archivo_xml,
          fecha_solicitud, fecha_timbrado, enviada_cliente.
        - `c.numero_alumno`, `c.nombre` (`cliente_nombre`), `c.correo` (`cliente_correo`).
        - `cur.nombre` (`curso_nombre`), `v.monto`.
        - `fecha_solicitud_fmt`, `fecha_timbrado_fmt`: Fechas en formato `dd/mm/YYYY HH:MM`.
        """
        return self.db.fetch_all_dict("""
            SELECT f.*, c.numero_alumno, c.nombre as cliente_nombre, c.correo as cliente_correo,
                   cur.nombre as curso_nombre, v.monto,
                   DATE_FORMAT(f.fecha_solicitud, '%d/%m/%Y %H:%i') as fecha_solicitud_fmt,
                   DATE_FORMAT(f.fecha_timbrado, '%d/%m/%Y %H:%i') as fecha_timbrado_fmt
            FROM facturas f
            JOIN clientes c ON f.cliente_id = c.id
            JOIN ventas v ON f.venta_id = v.id
            JOIN cursos cur ON v.curso_id = cur.id
            ORDER BY FIELD(f.estatus, 'Solicitada', 'Timbrada', 'Cancelada'), f.id DESC
        """)

    def obtener_ventas_facturables(self):
        """
        Lista las ventas que aún no tienen solicitud de factura registrada (`facturas.id IS NULL`),
        incluyendo los datos fiscales preexistentes en el expediente del cliente.

        Columnas SQL consultadas (`ventas` + `clientes` + `cursos`):
        - `v.id` (`venta_id`), `v.cliente_id`, `v.monto`, `c.numero_alumno`, `c.nombre` (`cliente_nombre`),
          `c.rfc`, `c.razon_social`, `c.regimen_fiscal`, `c.codigo_postal`, `c.uso_cfdi`,
          `cur.nombre` (`curso_nombre`), `fecha_fmt` (`dd/mm/YYYY`).
        """
        return self.db.fetch_all_dict("""
            SELECT v.id as venta_id, v.cliente_id, v.monto,
                   c.numero_alumno, c.nombre as cliente_nombre, c.rfc, c.razon_social,
                   c.regimen_fiscal, c.codigo_postal, c.uso_cfdi,
                   cur.nombre as curso_nombre,
                   DATE_FORMAT(v.fecha_venta, '%d/%m/%Y') as fecha_fmt
            FROM ventas v
            JOIN clientes c ON v.cliente_id = c.id
            JOIN cursos cur ON v.curso_id = cur.id
            LEFT JOIN facturas f ON f.venta_id = v.id
            WHERE f.id IS NULL
            ORDER BY v.fecha_venta DESC
        """)

    def solicitar_factura(self, data):
        """
        Registra una nueva solicitud de factura CFDI y actualiza los datos fiscales del cliente.

        Campos esperados en `data`:
        - venta_id (int | str, obligatorio): ID de la venta a facturar (`ventas.id`).
        - rfc (str, obligatorio): RFC del receptor (se normaliza en mayúsculas).
        - razon_social (str, obligatorio): Nombre o razón social fiscal del cliente.
        - regimen_fiscal (str, opcional): Clave/descripción del régimen fiscal SAT.
        - codigo_postal (str, obligatorio): Código postal del domicilio fiscal.
        - uso_cfdi (str, opcional, default 'G03 - Gastos en general'): Clave de uso de CFDI.
        - forma_pago (str, opcional, default '03 - Transferencia electrónica'): Clave de forma de pago SAT.

        Columnas SQL actualizadas/insertadas:
        - `clientes`: actualiza `rfc`, `razon_social`, `regimen_fiscal`, `codigo_postal`, `uso_cfdi`.
        - `facturas`: inserta `venta_id`, `cliente_id`, `rfc`, `razon_social`, `regimen_fiscal`,
          `codigo_postal`, `uso_cfdi`, `forma_pago`.
        """
        venta_id = int(data["venta_id"])
        venta = self.db.fetch_one_dict("SELECT cliente_id FROM ventas WHERE id = ?", (venta_id,))
        if not venta:
            raise ValueError("Venta no encontrada.")

        rfc = (data.get("rfc") or "").strip().upper()
        razon = (data.get("razon_social") or "").strip()
        regimen = (data.get("regimen_fiscal") or "").strip()
        cp = (data.get("codigo_postal") or "").strip()
        uso = (data.get("uso_cfdi") or "G03 - Gastos en general").strip()
        forma = (data.get("forma_pago") or "03 - Transferencia electrónica").strip()

        if not rfc or not razon or not cp:
            raise ValueError("RFC, Razón Social y Código Postal son obligatorios para solicitar factura.")

        # Actualizamos también los datos fiscales en el expediente del cliente para futuras compras
        self.db.execute_query("""
            UPDATE clientes SET rfc = ?, razon_social = ?, regimen_fiscal = ?, codigo_postal = ?, uso_cfdi = ?
            WHERE id = ?
        """, (rfc, razon, regimen, cp, uso, venta["cliente_id"]))

        self.db.execute_query("""
            INSERT INTO facturas (venta_id, cliente_id, rfc, razon_social, regimen_fiscal, codigo_postal, uso_cfdi, forma_pago)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (venta_id, venta["cliente_id"], rfc, razon, regimen, cp, uso, forma))

    def timbrar_y_subir_factura(self, factura_id, uuid_sat, archivo_pdf_nombre, archivo_xml_nombre):
        """
        Marca una factura como 'Timbrada' y asocia su UUID fiscal junto con los archivos PDF y XML.

        Parámetros:
        - factura_id (int): ID del registro en `facturas`.
        - uuid_sat (str): Folio fiscal UUID emitido por el SAT (se guarda en mayúsculas).
        - archivo_pdf_nombre (str | None): Nombre del archivo PDF cargado (si es None conserva el actual).
        - archivo_xml_nombre (str | None): Nombre del archivo XML cargado (si es None conserva el actual).

        Columnas SQL actualizadas (`facturas`):
        - `estatus`, `folio_fiscal_uuid`, `archivo_pdf`, `archivo_xml`, `fecha_timbrado`.
        """
        self.db.execute_query("""
            UPDATE facturas
            SET estatus = 'Timbrada',
                folio_fiscal_uuid = ?,
                archivo_pdf = COALESCE(?, archivo_pdf),
                archivo_xml = COALESCE(?, archivo_xml),
                fecha_timbrado = NOW()
            WHERE id = ?
        """, (uuid_sat.strip().upper(), archivo_pdf_nombre, archivo_xml_nombre, int(factura_id)))

    def enviar_factura_por_correo(self, factura_id, smtp_config):
        """
        Envía al cliente por correo electrónico los archivos PDF y XML de su factura CFDI
        y marca `facturas.enviada_cliente = 1`.

        Parámetros:
        - factura_id (int): ID de la factura (`facturas.id`).
        - smtp_config (dict): Configuración SMTP (`host`, `port`, `user`, `password`, `from_name`).

        Reglas de negocio:
        - Requiere que el cliente tenga correo registrado y que exista al menos el archivo PDF cargado.
        - Si existe `archivo_xml` en disco, también lo adjunta en el mismo correo.

        Retorna:
        - str: Correo electrónico del cliente destinatario.
        """
        fac = self.db.fetch_one_dict("""
            SELECT f.*, c.nombre as cliente_nombre, c.correo as cliente_correo, cur.nombre as curso_nombre
            FROM facturas f
            JOIN clientes c ON f.cliente_id = c.id
            JOIN ventas v ON f.venta_id = v.id
            JOIN cursos cur ON v.curso_id = cur.id
            WHERE f.id = ?
        """, (factura_id,))

        if not fac:
            raise ValueError("Factura no encontrada.")
        if not fac.get("cliente_correo"):
            raise ValueError("El cliente no tiene correo electrónico registrado.")
        if not fac.get("archivo_pdf"):
            raise ValueError("Sube primero el archivo PDF (y XML) de la factura antes de enviarla.")

        msg = EmailMessage()
        msg["Subject"] = f"Factura CFDI CCIE - {fac['curso_nombre']} ({fac['rfc']})"
        msg["From"] = f"{smtp_config.get('from_name', 'CCIE Facturación')} <{smtp_config['user']}>"
        msg["To"] = fac["cliente_correo"]
        msg.set_content(
            f"Estimado(a) {fac['razon_social']},\n\n"
            f"Adjuntamos su Comprobante Fiscal Digital (PDF y XML) correspondiente al curso \"{fac['curso_nombre']}\".\n"
            f"Folio Fiscal (UUID): {fac.get('folio_fiscal_uuid') or 'Adjunto en XML'}\n\n"
            f"Atentamente,\n"
            f"Administración y Facturación CCIE"
        )

        ruta_pdf = os.path.join(self.dir_facturas, fac["archivo_pdf"])
        if os.path.exists(ruta_pdf):
            with open(ruta_pdf, "rb") as f:
                msg.add_attachment(f.read(), maintype="application", subtype="pdf", filename=fac["archivo_pdf"])

        if fac.get("archivo_xml"):
            ruta_xml = os.path.join(self.dir_facturas, fac["archivo_xml"])
            if os.path.exists(ruta_xml):
                with open(ruta_xml, "rb") as f:
                    msg.add_attachment(f.read(), maintype="application", subtype="xml", filename=fac["archivo_xml"])

        with smtplib.SMTP(smtp_config["host"], int(smtp_config.get("port", 587))) as server:
            server.starttls()
            server.login(smtp_config["user"], smtp_config["password"])
            server.send_message(msg)

        self.db.execute_query("UPDATE facturas SET enviada_cliente = 1 WHERE id = ?", (factura_id,))
        return fac["cliente_correo"]

        # =========================================================================
    # 4. CALENDARIO Y AGENDA OPERATIVA (TAREAS, REUNIONES, CITAS DE VENTAS)
    # =========================================================================
    def obtener_eventos_calendario(self, usuario_id, perfil):
        """
        Consolida eventos manuales (`agenda_eventos`) y seguimientos de prospectos (`prospectos`)
        en formato compatible con FullCalendar.

        Parámetros:
        - usuario_id (int): ID del usuario autenticado (`usuarios.id`).
        - perfil (str): Rol del usuario; si es 'asesor', solo ve eventos propios/de 'Equipo'
          y seguimientos de sus prospectos.

        Claves de cada diccionario devuelto (evento):
        - id (str): Identificador único de frontend ('ev_<id>' para manual, 'seg_<id>' para prospecto).
        - db_id (int): ID numérico original en la tabla origen (`agenda_eventos.id` o `prospectos.id`).
        - title (str): Título prefijado con categoría o '[Seguimiento]'.
        - titulo_limpio (str): Título sin etiqueta de categoría para mostrar en listas/modales.
        - start (str): Fecha/hora de inicio en formato ISO (`YYYY-MM-DDTHH:MM:SS`).
        - end (str): Fecha/hora de fin en formato ISO (por defecto +1h en eventos o +30m en seguimientos).
        - color (str): Color hexadecimal según categoría, estado completado (#9CA3AF) o seguimiento (#15803D).
        - categoria (str): Tipo de actividad ('Cita de ventas', 'Reunión de equipo', 'Tarea', etc.).
        - descripcion (str): Detalle o notas de la actividad.
        - responsable (str): Nombre del usuario responsable.
        - visibilidad (str): Alcance ('Personal', 'Equipo' o 'CRM').
        - completado (bool): Indica si la tarea/evento fue marcado como concluido.
        - fecha_fmt (str): Fecha y hora legible en formato `dd/mm/YYYY HH:MM`.
        - origen (str): Fuente del evento ('manual' o 'prospecto').
        """
        es_asesor = perfil == "asesor"
        filtro_ev = "WHERE (e.usuario_id = ? OR e.visibilidad = 'Equipo')" if es_asesor else ""
        params_ev = (usuario_id,) if es_asesor else ()

        eventos_manuales = self.db.fetch_all_dict(f"""
            SELECT e.id, e.titulo, e.categoria, e.descripcion,
                   DATE_FORMAT(e.fecha_inicio, '%Y-%m-%dT%H:%i:%s') as start,
                   DATE_FORMAT(COALESCE(e.fecha_fin, DATE_ADD(e.fecha_inicio, INTERVAL 1 HOUR)), '%Y-%m-%dT%H:%i:%s') as end,
                   DATE_FORMAT(e.fecha_inicio, '%d/%m/%Y %H:%i') as fecha_fmt,
                   e.visibilidad, e.completado,
                   u.nombre as responsable,
                   'manual' as origen
            FROM agenda_eventos e
            JOIN usuarios u ON e.usuario_id = u.id
            {filtro_ev}
            ORDER BY e.fecha_inicio ASC
        """, params_ev)

        colores_cat = {
            "Cita de ventas": "#086B0C",
            "Reunión de equipo": "#103B32",
            "Tarea": "#649474",
            "Acción general": "#20574B",
            "Capacitación / Evento": "#B45309",
        }

        resultado = []
        for ev in eventos_manuales:
            color = "#9CA3AF" if ev["completado"] else colores_cat.get(ev["categoria"], "#086B0C")
            resultado.append({
                "id": f"ev_{ev['id']}",                          # ID único para calendario JS
                "db_id": ev["id"],                               # ID en tabla agenda_eventos
                "title": f"[{ev['categoria']}] {ev['titulo']}",  # Título con etiqueta de categoría
                "titulo_limpio": ev["titulo"],                   # Título sin corchetes
                "start": ev["start"],                            # Inicio ISO-8601
                "end": ev["end"],                                # Fin ISO-8601
                "color": color,                                  # Color del bloque en el calendario
                "categoria": ev["categoria"],                    # Categoría de la actividad
                "descripcion": ev["descripcion"] or "",          # Descripción detallada
                "responsable": ev["responsable"],                # Usuario creador/responsable
                "visibilidad": ev["visibilidad"],                # 'Personal' o 'Equipo'
                "completado": bool(ev["completado"]),            # Bandera de cumplimiento
                "fecha_fmt": ev["fecha_fmt"],                    # Fecha formateada dd/mm/YYYY HH:MM
                "origen": "manual"                               # Origen tabla agenda_eventos
            })

        # Sincronizar automáticamente las próximas acciones programadas en Prospectos
        filtro_pr = "AND p.vendedor_id = ?" if es_asesor else ""
        params_pr = (usuario_id,) if es_asesor else ()
        seguimientos = self.db.fetch_all_dict(f"""
            SELECT p.id, p.nombre, p.apellido_paterno, p.proxima_accion,
                   DATE_FORMAT(p.fecha_proxima_accion, '%Y-%m-%dT%H:%i:%s') as start,
                   DATE_FORMAT(DATE_ADD(p.fecha_proxima_accion, INTERVAL 30 MINUTE), '%Y-%m-%dT%H:%i:%s') as end,
                   DATE_FORMAT(p.fecha_proxima_accion, '%d/%m/%Y %H:%i') as fecha_fmt,
                   u.nombre as responsable
            FROM prospectos p
            LEFT JOIN usuarios u ON p.vendedor_id = u.id
            WHERE p.fecha_proxima_accion IS NOT NULL
              AND p.estado NOT IN ('Cerrado', 'Papelera')
              {filtro_pr}
        """, params_pr)

        for seg in seguimientos:
            nombre_p = f"{seg['nombre']} {seg.get('apellido_paterno') or ''}".strip()
            resultado.append({
                "id": f"seg_{seg['id']}",                                                  # ID único de seguimiento
                "db_id": seg["id"],                                                        # ID en tabla prospectos
                "title": f"[Seguimiento] {seg['proxima_accion']}: {nombre_p}",             # Título visible en calendario
                "titulo_limpio": f"{seg['proxima_accion']} - {nombre_p}",                  # Título compacto
                "start": seg["start"],                                                     # Inicio ISO-8601
                "end": seg["end"],                                                         # Fin ISO-8601 (+30 min)
                "color": "#15803D",                                                        # Verde institucional de seguimiento
                "categoria": "Seguimiento Prospecto",                                      # Categoría fija de CRM
                "descripcion": f"Acción comercial programada en ficha de prospecto ({nombre_p}).",
                "responsable": seg.get("responsable") or "Sin asignar",                    # Asesor asignado al prospecto
                "visibilidad": "CRM",                                                      # Origen interno CRM
                "completado": False,                                                       # Pendiente mientras siga en agenda
                "fecha_fmt": seg["fecha_fmt"],                                             # Fecha legible dd/mm/YYYY HH:MM
                "origen": "prospecto"                                                      # Origen tabla prospectos
            })

        return resultado

    def crear_evento_calendario(self, data, usuario_id):
        """
        Crea una actividad manual en la tabla `agenda_eventos`.

        Parámetros:
        - data (dict): Datos del formulario del calendario:
            - titulo (str, obligatorio): Nombre corto de la actividad o cita.
            - fecha (str, obligatorio): Fecha en formato `YYYY-MM-DD`.
            - hora_inicio (str, opcional, default '09:00'): Hora inicial (`HH:MM`).
            - hora_fin (str, opcional): Hora de término (`HH:MM`); si se omite se guarda NULL.
            - categoria (str, opcional, default 'Tarea'): Tipo de evento.
            - descripcion (str, opcional): Notas adicionales.
            - visibilidad (str, opcional, default 'Personal'): 'Personal' o 'Equipo'.
        - usuario_id (int): ID del usuario creador (`agenda_eventos.usuario_id`).

        Columnas SQL insertadas (`agenda_eventos`):
        - `titulo`, `categoria`, `descripcion`, `fecha_inicio`, `fecha_fin`, `usuario_id`, `visibilidad`.
        """
        titulo = (data.get("titulo") or "").strip()
        if not titulo:
            raise ValueError("El título de la actividad es obligatorio.")

        fecha = (data.get("fecha") or "").strip()
        hora_ini = (data.get("hora_inicio") or "09:00").strip()
        hora_fin = (data.get("hora_fin") or "").strip()
        if not fecha:
            raise ValueError("Debes seleccionar una fecha para el evento.")

        inicio_dt = f"{fecha} {hora_ini}:00"
        fin_dt = f"{fecha} {hora_fin}:00" if hora_fin else None

        self.db.execute_query("""
            INSERT INTO agenda_eventos (titulo, categoria, descripcion, fecha_inicio, fecha_fin, usuario_id, visibilidad)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            titulo,
            data.get("categoria") or "Tarea",
            (data.get("descripcion") or "").strip() or None,
            inicio_dt,
            fin_dt,
            int(usuario_id),
            data.get("visibilidad") or "Personal"
        ))

    def alternar_completado_evento(self, evento_id):
        """Invierte el estado booleano `agenda_eventos.completado` (0 <-> 1) para el `evento_id` indicado."""
        self.db.execute_query(
            "UPDATE agenda_eventos SET completado = NOT completado WHERE id = ?",
            (int(evento_id),)
        )

    def eliminar_evento_calendario(self, evento_id):
        """Elimina definitivamente un evento manual de `agenda_eventos` por su `id`."""
        self.db.execute_query("DELETE FROM agenda_eventos WHERE id = ?", (int(evento_id),))