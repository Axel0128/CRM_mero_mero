"""
Servicio de lógica de negocio para Prospectos:
CRUD, bitácora de seguimiento, agenda del día, conversión a cliente, scoring, clasificaciones y papelera (0% Tkinter).
"""
from datetime import datetime
from utils.helpers import formatear_tipo_seccion


class ProspectosService:
    def __init__(self, db_manager):
        self.db = db_manager

    # ==================== CONSULTAS Y CRUD DE PROSPECTOS ====================
    def obtener_prospectos_activos(self, vendedor_id=None):
        if vendedor_id is not None:
            prospectos = self.db.fetch_all_dict("""
                SELECT p.*, u.nombre as vendedor,
                       DATE_FORMAT(p.fecha_proxima_accion, '%d/%m/%Y - %H:%i h.') as prox_fecha_fmt
                FROM prospectos p
                LEFT JOIN usuarios u ON p.vendedor_id = u.id
                WHERE p.vendedor_id = ? AND p.estado NOT IN ('Cerrado', 'Papelera')
                ORDER BY p.id DESC
            """, (vendedor_id,))
        else:
            prospectos = self.db.fetch_all_dict("""
                SELECT p.*, u.nombre as vendedor,
                       DATE_FORMAT(p.fecha_proxima_accion, '%d/%m/%Y - %H:%i h.') as prox_fecha_fmt
                FROM prospectos p
                LEFT JOIN usuarios u ON p.vendedor_id = u.id
                WHERE p.estado NOT IN ('Cerrado', 'Papelera')
                ORDER BY p.id DESC
            """)

        for p in prospectos:
            p['tipo_mostrar'] = formatear_tipo_seccion(
                p.get('tipo_prospecto'),
                p.get('numero_seccion'),
                p.get('nombre_seccion')
            )

            estado_base = p.get('estado') or 'Nuevo'
            prox_acc = p.get('proxima_accion')
            prox_fec = p.get('prox_fecha_fmt')
            if prox_acc and prox_fec:
                p['estado_mostrar'] = f"{estado_base} → {prox_acc} ({prox_fec})"
            else:
                p['estado_mostrar'] = estado_base

            bitacora_completa = str(p.get('bitacora') or '').strip()
            if bitacora_completa:
                lineas = bitacora_completa.split('\n')
                p['seguimiento_mostrar'] = f"({len(lineas)} reg.) Último: {lineas[-1]}"
            else:
                p['seguimiento_mostrar'] = "Sin seguimientos registrados"

        return prospectos

    def obtener_prospectos_web(self, vendedor_id=None):
        """Devuelve los prospectos activos listos para renderizar y serializar a JSON en la vista web."""
        prospectos = self.obtener_prospectos_activos(vendedor_id)
        resultado = []

        for p in prospectos:
            nombre_completo = (
                f"{p['nombre']} {p.get('apellido_paterno') or ''} {p.get('apellido_materno') or ''}"
            ).strip()
            partes = nombre_completo.split()
            iniciales = (partes[0][0] + partes[1][0]).upper() if len(partes) > 1 else nombre_completo[:2].upper()

            score = int(p.get('puntuacion') or 0)
            if score >= 60:
                nivel_interes = 'Alto'
                termometro = 'Caliente'
                probabilidad = '80 %'
            elif score >= 30:
                nivel_interes = 'Medio'
                termometro = 'Tibio'
                probabilidad = '50 %'
            else:
                nivel_interes = 'Bajo'
                termometro = 'Frío'
                probabilidad = '25 %'

            # Parseamos la bitácora línea por línea para la línea de tiempo visual
            bitacora_raw = (p.get('bitacora') or '').strip()
            historial = []
            if bitacora_raw:
                for linea in reversed(bitacora_raw.split('\n')):
                    linea = linea.strip()
                    if not linea:
                        continue
                    fecha_ev = 'Registro'
                    detalle_ev = linea
                    if linea.startswith('[') and ']' in linea:
                        idx_cierre = linea.index(']')
                        fecha_ev = linea[1:idx_cierre].strip()
                        detalle_ev = linea[idx_cierre + 1:].strip()
                    low = detalle_ev.lower()
                    if 'whatsapp' in low:
                        tipo_ev = 'WhatsApp'
                    elif 'llam' in low:
                        tipo_ev = 'Llamada'
                    elif 'correo' in low or 'mail' in low:
                        tipo_ev = 'Correo'
                    elif 'reunión' in low or 'cita' in low:
                        tipo_ev = 'Cita'
                    else:
                        tipo_ev = 'Nota'
                    historial.append({
                        'fecha': fecha_ev,
                        'tipo': tipo_ev,
                        'titulo': f'Seguimiento ({tipo_ev})',
                        'detalle': detalle_ev
                    })

            fecha_reg_obj = p.get('fecha_registro')
            fecha_reg_fmt = fecha_reg_obj.strftime('%d/%m/%Y') if hasattr(fecha_reg_obj, 'strftime') else str(fecha_reg_obj or '')

            historial.append({
                'fecha': fecha_reg_fmt or 'Alta',
                'tipo': 'Registro',
                'titulo': 'Prospecto registrado en CRM',
                'detalle': f"Tipo: {p['tipo_mostrar']} · Vendedor: {p.get('vendedor') or 'Sin asignar'}"
            })

            f_prox = p.get('fecha_proxima_accion')
            prox_fecha_iso = f_prox.strftime('%Y-%m-%d') if hasattr(f_prox, 'strftime') else ''
            prox_hora_iso = f_prox.strftime('%H:%M') if hasattr(f_prox, 'strftime') else '11:00'
            prox_mostrar = (
                f"{p['proxima_accion']} · {p['prox_fecha_fmt']}"
                if p.get('proxima_accion') and p.get('prox_fecha_fmt')
                else 'Sin programar'
            )

            resultado.append({
                'id': p['id'],
                'nombre': p['nombre'],
                'apellido_paterno': p.get('apellido_paterno') or '',
                'apellido_materno': p.get('apellido_materno') or '',
                'nombre_completo': nombre_completo,
                'iniciales': iniciales,
                'telefono': p.get('telefono') or '',
                'correo': p.get('correo') or '',
                'direccion': p.get('direccion') or '',
                'fecha_nacimiento': str(p['fecha_nacimiento']) if p.get('fecha_nacimiento') else '',
                'edad': p.get('edad') if p.get('edad') is not None else '',
                'grado_estudios': p.get('grado_estudios') or 'Sin experiencia',
                'rfc': p.get('rfc') or '',
                'vendedor_id': p.get('vendedor_id') or '',
                'vendedor': p.get('vendedor') or 'Sin asignar',
                'tipo_prospecto': p.get('tipo_prospecto') or 'No Asociado',
                'numero_seccion': p.get('numero_seccion') or '',
                'nombre_seccion': p.get('nombre_seccion') or '',
                'tipo_mostrar': p['tipo_mostrar'],
                'estado': p.get('estado') or 'Nuevo',
                'estado_mostrar': p['estado_mostrar'],
                'puntuacion': score,
                'nivel_interes': nivel_interes,
                'termometro': termometro,
                'probabilidad': probabilidad,
                'proxima_accion': p.get('proxima_accion') or '',
                'prox_fecha_iso': prox_fecha_iso,
                'prox_hora_iso': prox_hora_iso,
                'proximo_seguimiento': prox_mostrar,
                'bitacora': bitacora_raw,
                'seguimiento_mostrar': p['seguimiento_mostrar'],
                'fecha_registro': fecha_reg_fmt,
                'historial': historial
            })

        return resultado

    def obtener_prospecto_por_id(self, prospecto_id):
        return self.db.fetch_one_dict("SELECT * FROM prospectos WHERE id = ?", (prospecto_id,))

    def crear_prospecto(self, data):
        if not data.get('nombre') or not data.get('apellido_paterno'):
            raise ValueError("El nombre y apellido paterno son obligatorios")

        if data.get('tipo_prospecto') in ('Afiliado', 'Asociado') and (
            not data.get('numero_seccion') or not data.get('nombre_seccion')
        ):
            raise ValueError(
                f"Si el prospecto es {data['tipo_prospecto']}, debe indicar la Región y la Entidad"
            )

        self.db.execute_query("""
            INSERT INTO prospectos
            (nombre, apellido_paterno, apellido_materno, telefono, correo, direccion, fecha_nacimiento, edad,
             grado_estudios, rfc, vendedor_id, tipo_prospecto, numero_seccion, nombre_seccion, estado)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data['nombre'],
            data['apellido_paterno'],
            data.get('apellido_materno') or '',
            data.get('telefono') or '',
            data.get('correo') or '',
            data.get('direccion') or '',
            data.get('fecha_nacimiento'),
            data.get('edad') or None,
            data.get('grado_estudios') or 'Sin experiencia',
            data.get('rfc') or '',
            data.get('vendedor_id'),
            data.get('tipo_prospecto') or 'No Asociado',
            data.get('numero_seccion') or '',
            data.get('nombre_seccion') or '',
            data.get('estado') or 'Nuevo'
        ))

    def actualizar_prospecto(self, prospecto_id, data):
        if not data.get('nombre') or not data.get('apellido_paterno'):
            raise ValueError("El nombre y apellido paterno son obligatorios")

        if data.get('tipo_prospecto') in ('Afiliado', 'Asociado') and (
            not data.get('numero_seccion') or not data.get('nombre_seccion')
        ):
            raise ValueError(
                f"Si el prospecto es {data['tipo_prospecto']}, debe indicar la Región y la Entidad"
            )

        self.db.execute_query("""
            UPDATE prospectos SET
                nombre=?, apellido_paterno=?, apellido_materno=?, telefono=?, correo=?, direccion=?,
                fecha_nacimiento=?, edad=?, grado_estudios=?, rfc=?, vendedor_id=?,
                tipo_prospecto=?, numero_seccion=?, nombre_seccion=?, estado=?
            WHERE id=?
        """, (
            data['nombre'],
            data['apellido_paterno'],
            data.get('apellido_materno') or '',
            data.get('telefono') or '',
            data.get('correo') or '',
            data.get('direccion') or '',
            data.get('fecha_nacimiento'),
            data.get('edad') or None,
            data.get('grado_estudios') or 'Sin experiencia',
            data.get('rfc') or '',
            data.get('vendedor_id'),
            data.get('tipo_prospecto') or 'No Asociado',
            data.get('numero_seccion') or '',
            data.get('nombre_seccion') or '',
            data.get('estado') or 'Nuevo',
            prospecto_id
        ))

    def actualizar_estado(self, prospecto_id, nuevo_estado):
        self.db.execute_query(
            "UPDATE prospectos SET estado = ? WHERE id = ?",
            (nuevo_estado, prospecto_id)
        )

    # ==================== BITÁCORA Y AGENDA DE SEGUIMIENTOS ====================
    def registrar_seguimiento(self, prospecto_id, nueva_nota, accion_elegida, fecha_dt=None):
        if not nueva_nota or not str(nueva_nota).strip():
            raise ValueError("Escribe un breve comentario del seguimiento o acuerdo con el prospecto.")

        prospecto = self.obtener_prospecto_por_id(prospecto_id)
        if not prospecto:
            raise ValueError("Prospecto no encontrado.")

        bitacora_actual = (prospecto.get('bitacora') or "").strip()
        fecha_registro_str = datetime.now().strftime('%d/%m/%Y %H:%M')

        if accion_elegida == 'Sin acción pendiente (Finalizado)':
            prox_accion_db = None
            prox_fecha_db = None
            nota_formateada = f"[{fecha_registro_str}] {nueva_nota.strip()} (Sin acción pendiente)"
            nuevo_estado = prospecto.get('estado') or 'En seguimiento'
        else:
            if not fecha_dt:
                raise ValueError("La fecha seleccionada no es válida.")
            prox_accion_db = accion_elegida
            prox_fecha_db = fecha_dt.strftime('%Y-%m-%d %H:%M:%S')
            fecha_legible = fecha_dt.strftime('%d/%m/%Y - %H:%M h.')
            nota_formateada = (
                f"[{fecha_registro_str}] {nueva_nota.strip()} | "
                f"➡️ Próxima acción: {accion_elegida} ({fecha_legible})"
            )
            estado_actual = prospecto.get('estado') or 'Nuevo'
            nuevo_estado = 'En seguimiento' if estado_actual in ('Nuevo', 'Contactado') else estado_actual

        nota_final = f"{bitacora_actual}\n{nota_formateada}" if bitacora_actual else nota_formateada

        self.db.execute_query("""
            UPDATE prospectos
            SET bitacora = ?, proxima_accion = ?, fecha_proxima_accion = ?, estado = ?
            WHERE id = ?
        """, (nota_final, prox_accion_db, prox_fecha_db, nuevo_estado, prospecto_id))

    def obtener_agenda_seguimientos(self, vendedor_id=None):
        filtro_vendedor = "AND p.vendedor_id = ?" if vendedor_id is not None else ""
        params = (vendedor_id,) if vendedor_id is not None else ()

        query = f"""
            SELECT p.id, p.nombre, p.apellido_paterno, p.apellido_materno, p.telefono,
                   p.estado, p.proxima_accion, p.fecha_proxima_accion, p.bitacora,
                   u.nombre as vendedor,
                   DATE_FORMAT(p.fecha_proxima_accion, '%d/%m/%Y - %H:%i h.') as fecha_fmt,
                   CASE
                       WHEN DATE(p.fecha_proxima_accion) < CURDATE() THEN 'ATRASADO'
                       WHEN DATE(p.fecha_proxima_accion) = CURDATE() THEN 'HOY'
                       ELSE 'PRÓXIMO'
                   END as urgencia
            FROM prospectos p
            LEFT JOIN usuarios u ON p.vendedor_id = u.id
            WHERE p.estado NOT IN ('Cerrado', 'Papelera')
              AND p.proxima_accion IS NOT NULL
              AND p.fecha_proxima_accion IS NOT NULL
              {filtro_vendedor}
            ORDER BY p.fecha_proxima_accion ASC
        """
        registros = self.db.fetch_all_dict(query, params)

        for r in registros:
            r['nombre_completo'] = (
                f"{r['nombre']} {r.get('apellido_paterno') or ''} {r.get('apellido_materno') or ''}"
            ).strip()
            r['ultima_nota'] = (
                (r.get('bitacora') or '').strip().split('\n')[-1]
                if r.get('bitacora') else 'Sin notas'
            )

        n_hoy = sum(1 for r in registros if r['urgencia'] == 'HOY')
        n_atrasados = sum(1 for r in registros if r['urgencia'] == 'ATRASADO')
        n_proximos = sum(1 for r in registros if r['urgencia'] == 'PRÓXIMO')

        return {
            'registros': registros,
            'resumen': {
                'hoy': n_hoy,
                'atrasados': n_atrasados,
                'proximos': n_proximos
            },
            'hay_urgentes': (n_hoy + n_atrasados) > 0
        }

    def completar_seguimiento(self, prospecto_id, accion_txt):
        p_actual = self.db.fetch_one_dict("SELECT bitacora FROM prospectos WHERE id = ?", (prospecto_id,))
        bit_ant = (p_actual.get('bitacora') or '').strip() if p_actual else ''
        f_hoy = datetime.now().strftime('%d/%m/%Y %H:%M')
        nueva_linea = f"[{f_hoy}] ✅ Acción completada: {accion_txt}"
        bit_final = f"{bit_ant}\n{nueva_linea}" if bit_ant else nueva_linea

        self.db.execute_query(
            "UPDATE prospectos SET proxima_accion = NULL, fecha_proxima_accion = NULL, bitacora = ? WHERE id = ?",
            (bit_final, prospecto_id)
        )

    # ==================== CONVERSIÓN A CLIENTE ====================
    def generar_numero_alumno(self):
        anio = datetime.now().year
        ultimo = self.db.fetch_one("SELECT numero_alumno FROM clientes ORDER BY id DESC LIMIT 1")
        if ultimo and ultimo[0]:
            partes = ultimo[0].split('-')
            if len(partes) == 3 and partes[0] == 'A' and partes[1] == str(anio):
                try:
                    num = int(partes[2]) + 1
                    return f"A-{anio}-{num:04d}"
                except ValueError:
                    pass
        return f"A-{anio}-0001"

    def convertir_a_cliente(self, prospecto_id):
        prospecto = self.obtener_prospecto_por_id(prospecto_id)
        if not prospecto:
            raise ValueError("Prospecto no encontrado")

        if prospecto.get('estado') == 'Cerrado':
            return {
                'exito': False,
                'ya_convertido': True,
                'mensaje': "Este prospecto ya fue convertido a cliente anteriormente."
            }

        num_alumno = self.generar_numero_alumno()
        nombre_completo = (
            f"{prospecto['nombre']} {prospecto.get('apellido_paterno') or ''} {prospecto.get('apellido_materno') or ''}"
        ).strip()
        tipo_para_cliente = (prospecto.get('tipo_prospecto') or 'No Asociado').strip()
        if not tipo_para_cliente:
            tipo_para_cliente = 'No Asociado'
        num_seccion = prospecto.get('numero_seccion') or ''
        nom_seccion = prospecto.get('nombre_seccion') or ''

        self.db.execute_query("""
            INSERT INTO clientes
            (numero_alumno, nombre, telefono, correo, direccion, fecha_nacimiento, edad,
             grado_estudios, rfc, vendedor_id, prospecto_id, tipo_cliente, numero_seccion, nombre_seccion)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            num_alumno,
            nombre_completo,
            prospecto.get('telefono'),
            prospecto.get('correo'),
            prospecto.get('direccion'),
            prospecto.get('fecha_nacimiento'),
            prospecto.get('edad'),
            prospecto.get('grado_estudios'),
            prospecto.get('rfc'),
            prospecto.get('vendedor_id'),
            prospecto_id,
            tipo_para_cliente,
            num_seccion,
            nom_seccion
        ))

        self.db.execute_query("UPDATE prospectos SET estado = 'Cerrado' WHERE id = ?", (prospecto_id,))

        return {
            'exito': True,
            'numero_alumno': num_alumno,
            'tipo_cliente': tipo_para_cliente,
            'nombre': nombre_completo
        }

    # ==================== LEAD SCORING Y CLASIFICACIONES ====================
    def guardar_scoring(self, prospecto_id, puntuacion):
        self.db.execute_query(
            "UPDATE prospectos SET puntuacion = ? WHERE id = ?",
            (int(puntuacion), prospecto_id)
        )

    def obtener_clasificaciones(self, vendedor_id=None):
        if vendedor_id is not None:
            prospectos = self.db.fetch_all_dict("""
                SELECT p.*, u.nombre as vendedor
                FROM prospectos p
                LEFT JOIN usuarios u ON p.vendedor_id = u.id
                WHERE p.estado NOT IN ('Cerrado', 'Papelera') AND p.vendedor_id = ?
                ORDER BY p.puntuacion DESC
            """, (vendedor_id,))
        else:
            prospectos = self.db.fetch_all_dict("""
                SELECT p.*, u.nombre as vendedor
                FROM prospectos p
                LEFT JOIN usuarios u ON p.vendedor_id = u.id
                WHERE p.estado NOT IN ('Cerrado', 'Papelera')
                ORDER BY p.puntuacion DESC
            """)

        for p in prospectos:
            score = p.get('puntuacion') or 0
            if score >= 60:
                nivel = "🔥 Caliente"
            elif score >= 30:
                nivel = "☀️ Tibio"
            else:
                nivel = "❄️ Frío"

            p['score'] = score
            p['nivel_termometro'] = nivel
            p['tipo_mostrar'] = formatear_tipo_seccion(
                p.get('tipo_prospecto'),
                p.get('numero_seccion'),
                p.get('nombre_seccion')
            )

        return prospectos

    # ==================== PAPELERA Y AUDITORÍA ====================
    def enviar_a_papelera(self, prospecto_id, motivo, usuario_actual):
        # El motivo es obligatorio para que el admin sepa por qué el asesor "eliminó" al prospecto
        if not motivo or not str(motivo).strip():
            raise ValueError("Por favor explica el motivo por el cual envías este prospecto a la papelera.")

        # Guardamos el nombre y perfil de quien lo mandó a papelera, ej: "Axel Rivera (asesor)"
        quien_envio = f"{usuario_actual['nombre']} ({usuario_actual['perfil']})"

        # Rescatamos el estado que tenía antes de irse a papelera por si luego el admin decide restaurarlo
        datos_actuales = self.db.fetch_one_dict("SELECT estado FROM prospectos WHERE id = ?", (prospecto_id,))
        estado_previo = (
            datos_actuales['estado']
            if datos_actuales and datos_actuales.get('estado') != 'Papelera'
            else 'Nuevo'
        )

        # En lugar de hacer DELETE, solo le cambiamos el estado a 'Papelera' y guardamos la auditoría
        self.db.execute_query("""
            UPDATE prospectos
            SET estado = 'Papelera',
                estado_anterior = ?,
                eliminado_por = ?,
                fecha_papelera = NOW(),
                motivo_papelera = ?
            WHERE id = ?
        """, (estado_previo, quien_envio, str(motivo).strip(), prospecto_id))

    def obtener_datos_papelera(self):
        # 1. Contamos cuántos prospectos hay actualmente en la papelera para las tarjetas de arriba
        total_row = self.db.fetch_one("SELECT COUNT(*) FROM prospectos WHERE estado = 'Papelera'")
        total_papelera = total_row[0] if total_row and total_row[0] else 0

        # 2. Obtenemos la fecha y hora del último prospecto que mandaron a la papelera
        ultimo_envio = self.db.fetch_one(
            "SELECT DATE_FORMAT(fecha_papelera, '%d/%m/%Y %H:%i') FROM prospectos WHERE estado = 'Papelera' ORDER BY fecha_papelera DESC LIMIT 1"
        )
        fecha_ultimo = ultimo_envio[0] if ultimo_envio and ultimo_envio[0] else "Sin registros"

        # 3. Traemos todos los prospectos en papelera haciendo LEFT JOIN con usuarios para saber qué vendedor lo tenía asignado
        eliminados = self.db.fetch_all_dict("""
            SELECT p.*, u.nombre as vendedor,
                   DATE_FORMAT(p.fecha_papelera, '%d/%m/%Y %H:%i') as fecha_fmt
            FROM prospectos p
            LEFT JOIN usuarios u ON p.vendedor_id = u.id
            WHERE p.estado = 'Papelera'
            ORDER BY p.fecha_papelera DESC
        """)

        # 4. Armamos el nombre completo y el formato del tipo/sección para mostrarlos directo en la tabla
        for p in eliminados:
            p['nombre_completo'] = (
                f"{p['nombre']} {p.get('apellido_paterno') or ''} {p.get('apellido_materno') or ''}"
            ).strip()
            p['tipo_mostrar'] = formatear_tipo_seccion(
                p.get('tipo_prospecto'),
                p.get('numero_seccion'),
                p.get('nombre_seccion')
            )

        return {
            'total_papelera': total_papelera,
            'fecha_ultimo': fecha_ultimo,
            'eliminados': eliminados
        }

    def restaurar_de_papelera(self, prospecto_id, nuevo_vendedor_id=None):
        # Buscamos qué estado y qué vendedor tenía el prospecto antes de caer en la papelera
        datos = self.db.fetch_one_dict("SELECT estado_anterior, vendedor_id FROM prospectos WHERE id = ?", (prospecto_id,))
        estado_restaurar = (
            datos.get('estado_anterior')
            if datos and datos.get('estado_anterior')
            else 'Nuevo'
        )
        # Si el admin eligió un nuevo asesor al restaurar, usamos ese ID; si no, le dejamos el que ya tenía
        vendedor_final = int(nuevo_vendedor_id) if nuevo_vendedor_id else (datos.get('vendedor_id') if datos else None)

        # Lo regresamos a estar activo en el CRM, le asignamos el asesor y limpiamos los campos de papelera
        self.db.execute_query("""
            UPDATE prospectos
            SET estado = ?, vendedor_id = ?, eliminado_por = NULL, fecha_papelera = NULL, motivo_papelera = NULL
            WHERE id = ?
        """, (estado_restaurar, vendedor_final, prospecto_id))

        return estado_restaurar

    def eliminar_definitivamente(self, prospecto_id):
        # Primero desvinculamos si algún cliente tenía guardado este prospecto_id para que MySQL no marque error de llave foránea
        self.db.execute_query("UPDATE clientes SET prospecto_id = NULL WHERE prospecto_id = ?", (prospecto_id,))
        # Ahora sí lo borramos para siempre de la tabla prospectos
        self.db.execute_query("DELETE FROM prospectos WHERE id = ?", (prospecto_id,))

