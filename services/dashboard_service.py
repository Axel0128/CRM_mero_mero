"""
Servicio de lógica de negocio para el Dashboard:
Consultas de métricas generales, métricas por asesor, ranking de ventas, gráficas y embudo comercial (0% Tkinter).
"""
from datetime import datetime


MESES_ES = [
    'Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun',
    'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'
]


class DashboardService:
    def __init__(self, db_manager):
        self.db = db_manager

    def obtener_datos_dashboard_general(self):
        activos_row = self.db.fetch_one("SELECT COUNT(*) FROM prospectos WHERE estado NOT IN ('Cerrado', 'Papelera')")
        historicos_row = self.db.fetch_one("SELECT COUNT(*) FROM prospectos WHERE estado != 'Papelera'")
        clientes_row = self.db.fetch_one("SELECT COUNT(*) FROM clientes")
        ventas_row = self.db.fetch_one("SELECT COUNT(*) FROM ventas")
        ingresos_row = self.db.fetch_one("SELECT SUM(monto) FROM ventas")

        activos = activos_row[0] if activos_row and activos_row[0] else 0
        historicos = historicos_row[0] if historicos_row and historicos_row[0] else 0
        clientes = clientes_row[0] if clientes_row and clientes_row[0] else 0
        ventas = ventas_row[0] if ventas_row and ventas_row[0] else 0
        ingresos = float(ingresos_row[0]) if ingresos_row and ingresos_row[0] else 0.0

        ventas_vendedores = self.db.fetch_all_dict("""
            SELECT u.id, u.nombre as vendedor, u.perfil, u.meta_ventas,
                   COUNT(v.id) as num_ventas, SUM(v.monto) as total
            FROM usuarios u
            LEFT JOIN ventas v ON u.id = v.vendedor_id
            WHERE u.perfil IN ('asesor', 'directivo', 'administrador')
            GROUP BY u.id
            ORDER BY total DESC
        """)

        for v in ventas_vendedores:
            total = float(v['total']) if v['total'] else 0.0
            meta = float(v['meta_ventas']) if v['meta_ventas'] else 0.0
            if meta > 0:
                pct = round((total / meta) * 100, 1)
                progreso = f"{pct:.1f}%"
            elif total > 0 and meta == 0:
                pct = 100.0
                progreso = "Sin meta"
            else:
                pct = 0.0
                progreso = "0.0%"
            v['total_num'] = total
            v['meta_num'] = meta
            v['progreso_pct'] = min(pct, 100.0)
            v['progreso_real'] = pct
            v['progreso_str'] = progreso

        ultimos_prospectos = self.db.fetch_all_dict("""
            SELECT p.id, p.nombre, p.apellido_paterno, p.estado, p.tipo_prospecto,
                   u.nombre as vendedor,
                   DATE_FORMAT(p.fecha_registro, '%d/%m/%Y') as fecha_fmt,
                   p.fecha_registro
            FROM prospectos p
            LEFT JOIN usuarios u ON p.vendedor_id = u.id
            WHERE p.estado NOT IN ('Cerrado', 'Papelera')
            ORDER BY p.id DESC
            LIMIT 8
        """)

        return {
            'metricas': {
                'activos': activos,
                'historicos': historicos,
                'clientes': clientes,
                'ventas': ventas,
                'ingresos': ingresos
            },
            'ventas_vendedores': ventas_vendedores,
            'ultimos_prospectos': ultimos_prospectos
        }

    def _ultimos_6_meses(self):
        """Genera las llaves YYYY-MM y etiquetas cortas en español de los últimos 6 meses."""
        ahora = datetime.now()
        anio = ahora.year
        mes = ahora.month
        meses = []
        for _ in range(6):
            meses.append((f"{anio:04d}-{mes:02d}", f"{MESES_ES[mes - 1]}"))
            mes -= 1
            if mes == 0:
                mes = 12
                anio -= 1
        meses.reverse()
        return meses

    def obtener_datos_dashboard_admin_web(self):
        """Devuelve todas las métricas, gráficas, embudo comercial y tablas para el Dashboard Web del Administrador."""
        base = self.obtener_datos_dashboard_general()
        metricas = base['metricas']
        ventas_vendedores = base['ventas_vendedores']

        # 1. Métricas operativas adicionales para el control del administrador
        papelera_row = self.db.fetch_one("SELECT COUNT(*) FROM prospectos WHERE estado = 'Papelera'")
        cursos_row = self.db.fetch_one("SELECT COUNT(*) FROM cursos")
        urgentes_row = self.db.fetch_one("""
            SELECT COUNT(*) FROM prospectos
            WHERE estado NOT IN ('Cerrado', 'Papelera')
              AND proxima_accion IS NOT NULL
              AND fecha_proxima_accion IS NOT NULL
              AND DATE(fecha_proxima_accion) <= CURDATE()
        """)
        prospectos_mes_row = self.db.fetch_one("""
            SELECT COUNT(*) FROM prospectos
            WHERE estado != 'Papelera'
              AND YEAR(fecha_registro) = YEAR(CURDATE())
              AND MONTH(fecha_registro) = MONTH(CURDATE())
        """)
        ventas_mes_row = self.db.fetch_one("""
            SELECT COUNT(*), COALESCE(SUM(monto), 0) FROM ventas
            WHERE YEAR(fecha_venta) = YEAR(CURDATE())
              AND MONTH(fecha_venta) = MONTH(CURDATE())
        """)

        metricas['en_papelera'] = papelera_row[0] if papelera_row and papelera_row[0] else 0
        metricas['total_cursos'] = cursos_row[0] if cursos_row and cursos_row[0] else 0
        metricas['seguimientos_urgentes'] = urgentes_row[0] if urgentes_row and urgentes_row[0] else 0
        metricas['prospectos_mes'] = prospectos_mes_row[0] if prospectos_mes_row and prospectos_mes_row[0] else 0
        metricas['ventas_mes'] = ventas_mes_row[0] if ventas_mes_row and ventas_mes_row[0] else 0
        metricas['ingresos_mes'] = float(ventas_mes_row[1]) if ventas_mes_row and ventas_mes_row[1] else 0.0

        # Cálculo de Meta Global del Equipo (suma de metas asignadas a los vendedores)
        meta_global = sum(v['meta_num'] for v in ventas_vendedores)
        if meta_global > 0:
            pct_meta_global = round((metricas['ingresos'] / meta_global) * 100, 1)
        else:
            pct_meta_global = 0.0

        metricas['meta_global'] = meta_global
        metricas['pct_meta_global'] = pct_meta_global
        metricas['pct_meta_barra'] = min(pct_meta_global, 100.0)

        # 2. Gráficas de barras: Últimos 6 meses de Prospectos y Ventas/Ingresos
        meses_ref = self._ultimos_6_meses()
        etiquetas_meses = [etiqueta for _, etiqueta in meses_ref]

        prosp_por_mes_rows = self.db.fetch_all_dict("""
            SELECT DATE_FORMAT(fecha_registro, '%Y-%m') as mes_key, COUNT(*) as total
            FROM prospectos
            WHERE estado != 'Papelera' AND fecha_registro IS NOT NULL
            GROUP BY mes_key
        """)
        mapa_prosp = {r['mes_key']: int(r['total']) for r in prosp_por_mes_rows}
        prospectos_mensuales = [mapa_prosp.get(key, 0) for key, _ in meses_ref]

        ventas_por_mes_rows = self.db.fetch_all_dict("""
            SELECT DATE_FORMAT(fecha_venta, '%Y-%m') as mes_key,
                   COUNT(*) as num_ventas,
                   COALESCE(SUM(monto), 0) as ingresos
            FROM ventas
            WHERE fecha_venta IS NOT NULL
            GROUP BY mes_key
        """)
        mapa_ventas = {r['mes_key']: int(r['num_ventas']) for r in ventas_por_mes_rows}
        mapa_ingresos = {r['mes_key']: round(float(r['ingresos']), 2) for r in ventas_por_mes_rows}
        ventas_mensuales = [mapa_ventas.get(key, 0) for key, _ in meses_ref]
        ingresos_mensuales = [mapa_ingresos.get(key, 0.0) for key, _ in meses_ref]

        # 3. Gráfica de Dona: Distribución por Tipo de Prospecto (Afiliado, Asociado, No Asociado, CCIE)
        tipos_rows = self.db.fetch_all_dict("""
            SELECT COALESCE(NULLIF(TRIM(tipo_prospecto), ''), 'No Asociado') as tipo, COUNT(*) as total
            FROM prospectos
            WHERE estado != 'Papelera'
            GROUP BY tipo
            ORDER BY total DESC
        """)
        total_tipos = sum(int(r['total']) for r in tipos_rows)
        tipos_distribucion = []
        for r in tipos_rows:
            cant = int(r['total'])
            pct = round((cant / total_tipos) * 100) if total_tipos > 0 else 0
            tipos_distribucion.append({
                'tipo': r['tipo'],
                'total': cant,
                'porcentaje': pct
            })

        # 4. Embudo Comercial (Estados del pipeline)
        estados_rows = self.db.fetch_all_dict("""
            SELECT estado, COUNT(*) as total
            FROM prospectos
            WHERE estado != 'Papelera'
            GROUP BY estado
        """)
        mapa_estados = {r['estado']: int(r['total']) for r in estados_rows}

        embudo_nuevo = mapa_estados.get('Nuevo', 0)
        embudo_contactado = mapa_estados.get('Contactado', 0)
        embudo_seguimiento = mapa_estados.get('En seguimiento', 0)
        embudo_negociacion = mapa_estados.get('Negociación', 0)
        embudo_cerrado = mapa_estados.get('Cerrado', 0)

        tasa_conversion = round((embudo_cerrado / metricas['historicos']) * 100, 1) if metricas['historicos'] > 0 else 0.0

        embudo = {
            'etapas': [
                {'nombre': 'Nuevos', 'cantidad': embudo_nuevo, 'color': '#103B32'},
                {'nombre': 'Contactados', 'cantidad': embudo_contactado, 'color': '#20574B'},
                {'nombre': 'En Seguimiento', 'cantidad': embudo_seguimiento, 'color': '#649474'},
                {'nombre': 'Negociación', 'cantidad': embudo_negociacion, 'color': '#086B0C'},
                {'nombre': 'Cerrados (Clientes)', 'cantidad': embudo_cerrado, 'color': '#4CAF50'}
            ],
            'tasa_conversion': tasa_conversion,
            'total_historicos': metricas['historicos']
        }

        # 5. Top 5 Cursos más vendidos
        top_cursos = self.db.fetch_all_dict("""
            SELECT cur.nombre, COUNT(v.id) as num_ventas, COALESCE(SUM(v.monto), 0) as ingresos
            FROM ventas v
            JOIN cursos cur ON v.curso_id = cur.id
            GROUP BY cur.id, cur.nombre
            ORDER BY num_ventas DESC, ingresos DESC
            LIMIT 5
        """)
        for c in top_cursos:
            c['ingresos_num'] = float(c['ingresos'] or 0.0)

        return {
            'metricas': metricas,
            'ventas_vendedores': ventas_vendedores,
            'ultimos_prospectos': base['ultimos_prospectos'],
            'graficas': {
                'meses': etiquetas_meses,
                'prospectos_mensuales': prospectos_mensuales,
                'ventas_mensuales': ventas_mensuales,
                'ingresos_mensuales': ingresos_mensuales,
                'tipos': tipos_distribucion,
                'total_tipos': total_tipos
            },
            'embudo': embudo,
            'top_cursos': top_cursos
        }

    def obtener_datos_dashboard_web(self, user):
        """Devuelve datos de Dashboard adaptados al perfil: global para Directivo/Admin/Contador, propio para Asesor."""
        if user.get('perfil') != 'asesor':
            return self.obtener_datos_dashboard_admin_web()

        vid = user['id']
        base_asesor = self.obtener_datos_dashboard_asesor(vid)
        m_base = base_asesor['metricas']

        urgentes_row = self.db.fetch_one("""
            SELECT COUNT(*) FROM prospectos
            WHERE vendedor_id = ? AND estado NOT IN ('Cerrado', 'Papelera')
              AND proxima_accion IS NOT NULL AND fecha_proxima_accion IS NOT NULL
              AND DATE(fecha_proxima_accion) <= CURDATE()
        """, (vid,))
        prosp_mes_row = self.db.fetch_one("""
            SELECT COUNT(*) FROM prospectos
            WHERE vendedor_id = ? AND estado != 'Papelera'
              AND YEAR(fecha_registro) = YEAR(CURDATE()) AND MONTH(fecha_registro) = MONTH(CURDATE())
        """, (vid,))
        ventas_mes_row = self.db.fetch_one("""
            SELECT COUNT(*), COALESCE(SUM(monto), 0) FROM ventas
            WHERE vendedor_id = ? AND YEAR(fecha_venta) = YEAR(CURDATE()) AND MONTH(fecha_venta) = MONTH(CURDATE())
        """, (vid,))
        cursos_row = self.db.fetch_one("SELECT COUNT(*) FROM cursos")

        meta_ind = float(m_base.get('meta') or 0.0)
        ingresos_ind = float(m_base.get('ingresos') or 0.0)
        pct_meta = round((ingresos_ind / meta_ind) * 100, 1) if meta_ind > 0 else 0.0

        metricas = {
            'activos': m_base['activos'],
            'historicos': m_base['historicos'],
            'clientes': m_base['clientes'],
            'ventas': m_base['ventas'],
            'ingresos': ingresos_ind,
            'en_papelera': 0,
            'total_cursos': cursos_row[0] if cursos_row and cursos_row[0] else 0,
            'seguimientos_urgentes': urgentes_row[0] if urgentes_row and urgentes_row[0] else 0,
            'prospectos_mes': prosp_mes_row[0] if prosp_mes_row and prosp_mes_row[0] else 0,
            'ventas_mes': ventas_mes_row[0] if ventas_mes_row and ventas_mes_row[0] else 0,
            'ingresos_mes': float(ventas_mes_row[1]) if ventas_mes_row and ventas_mes_row[1] else 0.0,
            'meta_global': meta_ind,
            'pct_meta_global': pct_meta,
            'pct_meta_barra': min(pct_meta, 100.0)
        }

        meses_ref = self._ultimos_6_meses()
        etiquetas_meses = [et for _, et in meses_ref]

        prosp_mes_rows = self.db.fetch_all_dict("""
            SELECT DATE_FORMAT(fecha_registro, '%Y-%m') as mes_key, COUNT(*) as total
            FROM prospectos
            WHERE vendedor_id = ? AND estado != 'Papelera' AND fecha_registro IS NOT NULL
            GROUP BY mes_key
        """, (vid,))
        mapa_p = {r['mes_key']: int(r['total']) for r in prosp_mes_rows}
        prospectos_mensuales = [mapa_p.get(k, 0) for k, _ in meses_ref]

        ventas_mes_rows = self.db.fetch_all_dict("""
            SELECT DATE_FORMAT(fecha_venta, '%Y-%m') as mes_key, COUNT(*) as num_ventas, COALESCE(SUM(monto), 0) as ingresos
            FROM ventas
            WHERE vendedor_id = ? AND fecha_venta IS NOT NULL
            GROUP BY mes_key
        """, (vid,))
        mapa_v = {r['mes_key']: int(r['num_ventas']) for r in ventas_mes_rows}
        mapa_i = {r['mes_key']: round(float(r['ingresos']), 2) for r in ventas_mes_rows}
        ventas_mensuales = [mapa_v.get(k, 0) for k, _ in meses_ref]
        ingresos_mensuales = [mapa_i.get(k, 0.0) for k, _ in meses_ref]

        tipos_rows = self.db.fetch_all_dict("""
            SELECT COALESCE(NULLIF(TRIM(tipo_prospecto), ''), 'No Asociado') as tipo, COUNT(*) as total
            FROM prospectos
            WHERE vendedor_id = ? AND estado != 'Papelera'
            GROUP BY tipo
            ORDER BY total DESC
        """, (vid,))
        total_tipos = sum(int(r['total']) for r in tipos_rows)
        tipos_distribucion = [{
            'tipo': r['tipo'],
            'total': int(r['total']),
            'porcentaje': round((int(r['total']) / total_tipos) * 100) if total_tipos > 0 else 0
        } for r in tipos_rows]

        estados_rows = self.db.fetch_all_dict("""
            SELECT estado, COUNT(*) as total
            FROM prospectos
            WHERE vendedor_id = ? AND estado != 'Papelera'
            GROUP BY estado
        """, (vid,))
        mapa_est = {r['estado']: int(r['total']) for r in estados_rows}
        cerrados = mapa_est.get('Cerrado', 0)
        tasa_conv = round((cerrados / metricas['historicos']) * 100, 1) if metricas['historicos'] > 0 else 0.0

        embudo = {
            'etapas': [
                {'nombre': 'Nuevos', 'cantidad': mapa_est.get('Nuevo', 0), 'color': '#103B32'},
                {'nombre': 'Contactados', 'cantidad': mapa_est.get('Contactado', 0), 'color': '#20574B'},
                {'nombre': 'En Seguimiento', 'cantidad': mapa_est.get('En seguimiento', 0), 'color': '#649474'},
                {'nombre': 'Negociación', 'cantidad': mapa_est.get('Negociación', 0), 'color': '#086B0C'},
                {'nombre': 'Cerrados (Clientes)', 'cantidad': cerrados, 'color': '#4CAF50'}
            ],
            'tasa_conversion': tasa_conv,
            'total_historicos': metricas['historicos']
        }

        top_cursos = self.db.fetch_all_dict("""
            SELECT cur.nombre, COUNT(v.id) as num_ventas, COALESCE(SUM(v.monto), 0) as ingresos
            FROM ventas v
            JOIN cursos cur ON v.curso_id = cur.id
            WHERE v.vendedor_id = ?
            GROUP BY cur.id, cur.nombre
            ORDER BY num_ventas DESC, ingresos DESC
            LIMIT 5
        """, (vid,))
        for c in top_cursos:
            c['ingresos_num'] = float(c['ingresos'] or 0.0)

        ultimos = self.db.fetch_all_dict("""
            SELECT p.id, p.nombre, p.apellido_paterno, p.estado, p.tipo_prospecto,
                   u.nombre as vendedor, DATE_FORMAT(p.fecha_registro, '%d/%m/%Y') as fecha_fmt
            FROM prospectos p
            LEFT JOIN usuarios u ON p.vendedor_id = u.id
            WHERE p.vendedor_id = ? AND p.estado NOT IN ('Cerrado', 'Papelera')
            ORDER BY p.id DESC
            LIMIT 8
        """, (vid,))

        return {
            'metricas': metricas,
            'ventas_vendedores': [],
            'ultimos_prospectos': ultimos,
            'graficas': {
                'meses': etiquetas_meses,
                'prospectos_mensuales': prospectos_mensuales,
                'ventas_mensuales': ventas_mensuales,
                'ingresos_mensuales': ingresos_mensuales,
                'tipos': tipos_distribucion,
                'total_tipos': total_tipos
            },
            'embudo': embudo,
            'top_cursos': top_cursos
        }

    def obtener_datos_inicio_web(self, user):
        """Devuelve la información consolidada para la pantalla de Inicio (index) del usuario logueado."""
        es_asesor = user.get('perfil') == 'asesor'
        vendedor_id = user.get('id') if es_asesor else None

        # 1. Datos completos de credencial del usuario logueado
        u_db = self.db.fetch_one_dict("""
            SELECT id, nombre, email, perfil, meta_ventas,
                   COALESCE(puesto, '') as puesto,
                   COALESCE(telefono, '') as telefono,
                   COALESCE(telefono_empresa, '') as telefono_empresa,
                   COALESCE(foto_archivo, '') as foto_archivo
            FROM usuarios WHERE id = ?
        """, (user['id'],)) or user

        nombre_u = u_db.get('nombre') or user['nombre']
        partes_u = nombre_u.strip().split()
        iniciales_u = (partes_u[0][0] + partes_u[1][0]).upper() if len(partes_u) > 1 else nombre_u[:2].upper()
        perfil_u = (u_db.get('perfil') or user['perfil'] or 'asesor').lower()
        puestos_default = {
            'administrador': 'Administrador (Pruebas)',
            'directivo': 'Directivo CCIE',
            'asesor': 'Asesor Inmobiliario',
            'contador': 'Contador / Facturación',
            'cursos': 'Coordinación de Cursos'
        }
        puesto_u = (u_db.get('puesto') or '').strip() or puestos_default.get(perfil_u, 'Colaborador CCIE')

        # 2. Agenda de seguimientos programados (para roles comerciales: admin, directivo, asesor)
        seguimientos = []
        if perfil_u in ('administrador', 'directivo', 'asesor'):
            filtro_v = "AND p.vendedor_id = ?" if es_asesor else ""
            params_v = (vendedor_id,) if es_asesor else ()

            seguimientos = self.db.fetch_all_dict(f"""
                SELECT p.id, p.nombre, p.apellido_paterno, p.proxima_accion, p.estado,
                       COALESCE(u.nombre, 'Sin asignar') as asesor_nombre,
                       DATE_FORMAT(p.fecha_proxima_accion, '%d/%m/%Y %H:%i') as fecha_hora_fmt,
                       DATE_FORMAT(p.fecha_proxima_accion, '%H:%i hrs.') as hora_fmt,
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
                  {filtro_v}
                ORDER BY p.fecha_proxima_accion ASC
                LIMIT 5
            """, params_v)

            for s in seguimientos:
                s['prospecto_nombre'] = f"{s['nombre']} {s.get('apellido_paterno') or ''}".strip()

        # 3. Meta de ingresos vs Logrado vs Faltante
        if es_asesor:
            meta_total = float(u_db.get('meta_ventas') or 0.0)
            ing_row = self.db.fetch_one("SELECT COALESCE(SUM(monto), 0) FROM ventas WHERE vendedor_id = ?", (vendedor_id,))
            logrado = float(ing_row[0]) if ing_row and ing_row[0] else 0.0
            hoy_row = self.db.fetch_one(
                "SELECT COUNT(*), COALESCE(SUM(monto), 0) FROM ventas WHERE vendedor_id = ? AND DATE(fecha_venta) = CURDATE()",
                (vendedor_id,)
            )
            mes_row = self.db.fetch_one(
                "SELECT COUNT(*), COALESCE(SUM(monto), 0) FROM ventas WHERE vendedor_id = ? AND YEAR(fecha_venta)=YEAR(CURDATE()) AND MONTH(fecha_venta)=MONTH(CURDATE())",
                (vendedor_id,)
            )
            p_act_row = self.db.fetch_one(
                "SELECT COUNT(*) FROM prospectos WHERE vendedor_id = ? AND estado NOT IN ('Cerrado', 'Papelera')",
                (vendedor_id,)
            )
            c_act_row = self.db.fetch_one("SELECT COUNT(*) FROM clientes WHERE vendedor_id = ?", (vendedor_id,))
        else:
            meta_row = self.db.fetch_one("SELECT COALESCE(SUM(meta_ventas), 0) FROM usuarios WHERE perfil IN ('asesor', 'directivo', 'administrador')")
            meta_total = float(meta_row[0]) if meta_row and meta_row[0] else 0.0
            ing_row = self.db.fetch_one("SELECT COALESCE(SUM(monto), 0) FROM ventas")
            logrado = float(ing_row[0]) if ing_row and ing_row[0] else 0.0
            hoy_row = self.db.fetch_one("SELECT COUNT(*), COALESCE(SUM(monto), 0) FROM ventas WHERE DATE(fecha_venta) = CURDATE()")
            mes_row = self.db.fetch_one("SELECT COUNT(*), COALESCE(SUM(monto), 0) FROM ventas WHERE YEAR(fecha_venta)=YEAR(CURDATE()) AND MONTH(fecha_venta)=MONTH(CURDATE())")
            p_act_row = self.db.fetch_one("SELECT COUNT(*) FROM prospectos WHERE estado NOT IN ('Cerrado', 'Papelera')")
            c_act_row = self.db.fetch_one("SELECT COUNT(*) FROM clientes")

        cursos_row = self.db.fetch_one("SELECT COUNT(*) FROM cursos")
        cursos_venta_row = self.db.fetch_one("SELECT COUNT(*) FROM cursos WHERE COALESCE(estatus, 'En venta') = 'En venta'")
        papelera_row = self.db.fetch_one("SELECT COUNT(*) FROM prospectos WHERE estado = 'Papelera'")
        usuarios_tot_row = self.db.fetch_one("SELECT COUNT(*) FROM usuarios")
        ventas_tot_row = (
            self.db.fetch_one("SELECT COUNT(*) FROM ventas WHERE vendedor_id = ?", (vendedor_id,))
            if es_asesor else
            self.db.fetch_one("SELECT COUNT(*) FROM ventas")
        )

        # Métricas de Facturación (para Contador, Directivo, Admin y Asesor)
        if es_asesor:
            fac_pend_row = self.db.fetch_one(
                """SELECT COUNT(*) FROM facturas f
                   JOIN ventas v ON f.venta_id = v.id
                   JOIN clientes c ON f.cliente_id = c.id
                   WHERE f.estatus = 'Solicitada' AND (v.vendedor_id = ? OR c.vendedor_id = ?)""",
                (vendedor_id, vendedor_id)
            )
            fac_timb_row = self.db.fetch_one(
                """SELECT COUNT(*) FROM facturas f
                   JOIN ventas v ON f.venta_id = v.id
                   JOIN clientes c ON f.cliente_id = c.id
                   WHERE f.estatus = 'Timbrada' AND (v.vendedor_id = ? OR c.vendedor_id = ?)""",
                (vendedor_id, vendedor_id)
            )
            con_emit_row = self.db.fetch_one(
                """SELECT COUNT(*) FROM constancias con
                   JOIN clientes c ON con.cliente_id = c.id
                   LEFT JOIN ventas v ON con.venta_id = v.id
                   WHERE (c.vendedor_id = ? OR v.vendedor_id = ?)""",
                (vendedor_id, vendedor_id)
            )
            con_env_row = self.db.fetch_one(
                """SELECT COUNT(*) FROM constancias con
                   JOIN clientes c ON con.cliente_id = c.id
                   LEFT JOIN ventas v ON con.venta_id = v.id
                   WHERE con.enviado_correo = 1 AND (c.vendedor_id = ? OR v.vendedor_id = ?)""",
                (vendedor_id, vendedor_id)
            )
        else:
            fac_pend_row = self.db.fetch_one("SELECT COUNT(*) FROM facturas WHERE estatus = 'Solicitada'")
            fac_timb_row = self.db.fetch_one("SELECT COUNT(*) FROM facturas WHERE estatus = 'Timbrada'")
            con_emit_row = self.db.fetch_one("SELECT COUNT(*) FROM constancias")
            con_env_row = self.db.fetch_one("SELECT COUNT(*) FROM constancias WHERE enviado_correo = 1")

        inscripciones_row = self.db.fetch_one("SELECT COUNT(*) FROM ventas")
        ventas_sin_con_row = self.db.fetch_one("""
            SELECT COUNT(*) FROM ventas v
            LEFT JOIN constancias con ON con.venta_id = v.id
            WHERE con.id IS NULL
        """)

        # Listas rápidas específicas para Inicio de Contador y Cursos
        facturas_pendientes_lista = []
        if perfil_u == 'contador':
            facturas_pendientes_lista = self.db.fetch_all_dict("""
                SELECT f.id, f.razon_social, f.rfc, f.estatus, f.enviada_cliente,
                       cur.nombre as curso_nombre, v.monto,
                       DATE_FORMAT(f.fecha_solicitud, '%d/%m/%Y %H:%i') as fecha_fmt
                FROM facturas f
                JOIN ventas v ON f.venta_id = v.id
                JOIN cursos cur ON v.curso_id = cur.id
                ORDER BY FIELD(f.estatus, 'Solicitada', 'Timbrada', 'Cancelada'), f.id DESC
                LIMIT 5
            """)

        cursos_resumen_lista = []
        if perfil_u == 'cursos':
            cursos_resumen_lista = self.db.fetch_all_dict("""
                SELECT cur.id, cur.nombre, cur.tipo,
                       COALESCE(cur.modalidad, 'Virtual') as modalidad,
                       COALESCE(cur.estatus, 'En venta') as estatus,
                       COALESCE(cur.cupo_minimo, 15) as cupo_minimo,
                       COUNT(v.id) as inscritos
                FROM cursos cur
                LEFT JOIN ventas v ON cur.id = v.curso_id
                GROUP BY cur.id
                ORDER BY inscritos DESC, cur.id DESC
                LIMIT 5
            """)

        faltante = max(0.0, meta_total - logrado)
        pct_meta = round((logrado / meta_total) * 100) if meta_total > 0 else 0

        # 4. Gráfica de ingresos de los últimos 6 meses
        meses_ref = self._ultimos_6_meses()
        etiquetas_meses = [et for _, et in meses_ref]
        if es_asesor:
            ing_mes_rows = self.db.fetch_all_dict("""
                SELECT DATE_FORMAT(fecha_venta, '%Y-%m') as mes_key, COALESCE(SUM(monto), 0) as total
                FROM ventas
                WHERE vendedor_id = ? AND fecha_venta IS NOT NULL
                GROUP BY mes_key
            """, (vendedor_id,))
        else:
            ing_mes_rows = self.db.fetch_all_dict("""
                SELECT DATE_FORMAT(fecha_venta, '%Y-%m') as mes_key, COALESCE(SUM(monto), 0) as total
                FROM ventas
                WHERE fecha_venta IS NOT NULL
                GROUP BY mes_key
            """)

        mapa_ing = {r['mes_key']: round(float(r['total']), 2) for r in ing_mes_rows}
        ingresos_mensuales = [mapa_ing.get(k, 0.0) for k, _ in meses_ref]

        telefono_u = (u_db.get('telefono') or '').strip()
        tel_empresa_u = (u_db.get('telefono_empresa') or '').strip()
        foto_u = (u_db.get('foto_archivo') or '').strip()
        credencial_completa = bool(
            nombre_u and (u_db.get('email') or user['email'])
            and (u_db.get('puesto') or '').strip()
            and telefono_u and tel_empresa_u and foto_u
        )

        return {
            'usuario': {
                'id': u_db.get('id') or user['id'],
                'nombre': nombre_u,
                'iniciales': iniciales_u,
                'email': u_db.get('email') or user['email'],
                'perfil': perfil_u,
                'puesto': puesto_u,
                'puesto_raw': (u_db.get('puesto') or '').strip(),
                'telefono': telefono_u,
                'telefono_empresa': tel_empresa_u,
                'foto_archivo': foto_u,
                'empresa': 'CCIE',
                'codigo_credencial': f"CCIE-2026-{(u_db.get('id') or user['id']):03d}",
                'credencial_completa': credencial_completa
            },
            'seguimientos': seguimientos,
            'meta': {
                'objetivo': meta_total,
                'logrado': logrado,
                'faltante': faltante,
                'porcentaje': pct_meta,
                'barra_pct': min(pct_meta, 100)
            },
            'tratos_hoy': {
                'cantidad': int(hoy_row[0]) if hoy_row and hoy_row[0] else 0,
                'monto': float(hoy_row[1]) if hoy_row and hoy_row[1] else 0.0,
                'ventas_mes': int(mes_row[0]) if mes_row and mes_row[0] else 0,
                'ingresos_mes': float(mes_row[1]) if mes_row and mes_row[1] else 0.0
            },
            'grafica': {
                'meses': etiquetas_meses,
                'ingresos': ingresos_mensuales
            },
            'facturas_pendientes_lista': facturas_pendientes_lista,
            'cursos_resumen_lista': cursos_resumen_lista,
            'resumen': {
                'prospectos_activos': int(p_act_row[0]) if p_act_row and p_act_row[0] else 0,
                'clientes_activos': int(c_act_row[0]) if c_act_row and c_act_row[0] else 0,
                'cursos_catalogo': int(cursos_row[0]) if cursos_row and cursos_row[0] else 0,
                'cursos_en_venta': int(cursos_venta_row[0]) if cursos_venta_row and cursos_venta_row[0] else 0,
                'usuarios_totales': int(usuarios_tot_row[0]) if usuarios_tot_row and usuarios_tot_row[0] else 0,
                'ventas_totales': int(ventas_tot_row[0]) if ventas_tot_row and ventas_tot_row[0] else 0,
                'en_papelera': int(papelera_row[0]) if papelera_row and papelera_row[0] else 0,
                'facturas_pendientes': int(fac_pend_row[0]) if fac_pend_row and fac_pend_row[0] else 0,
                'facturas_timbradas': int(fac_timb_row[0]) if fac_timb_row and fac_timb_row[0] else 0,
                'constancias_emitidas': int(con_emit_row[0]) if con_emit_row and con_emit_row[0] else 0,
                'constancias_enviadas': int(con_env_row[0]) if con_env_row and con_env_row[0] else 0,
                'constancias_pendientes': int(ventas_sin_con_row[0]) if ventas_sin_con_row and ventas_sin_con_row[0] else 0,
                'total_inscripciones': int(inscripciones_row[0]) if inscripciones_row and inscripciones_row[0] else 0
            }
        }

    def obtener_datos_dashboard_asesor(self, vendedor_id):
        activos_row = self.db.fetch_one(
            "SELECT COUNT(*) FROM prospectos WHERE vendedor_id = ? AND estado NOT IN ('Cerrado', 'Papelera')",
            (vendedor_id,)
        )
        historicos_row = self.db.fetch_one(
            "SELECT COUNT(*) FROM prospectos WHERE vendedor_id = ? AND estado != 'Papelera'",
            (vendedor_id,)
        )
        clientes_row = self.db.fetch_one(
            "SELECT COUNT(*) FROM clientes WHERE vendedor_id = ?",
            (vendedor_id,)
        )
        ventas_row = self.db.fetch_one(
            "SELECT COUNT(*) FROM ventas WHERE vendedor_id = ?",
            (vendedor_id,)
        )
        ingresos_row = self.db.fetch_one(
            "SELECT SUM(monto) FROM ventas WHERE vendedor_id = ?",
            (vendedor_id,)
        )
        meta_row = self.db.fetch_one(
            "SELECT meta_ventas FROM usuarios WHERE id = ?",
            (vendedor_id,)
        )

        mis_activos = activos_row[0] if activos_row and activos_row[0] else 0
        mis_historicos = historicos_row[0] if historicos_row and historicos_row[0] else 0
        mis_clientes = clientes_row[0] if clientes_row and clientes_row[0] else 0
        mis_ventas = ventas_row[0] if ventas_row and ventas_row[0] else 0
        mis_ingresos = float(ingresos_row[0]) if ingresos_row and ingresos_row[0] else 0.0
        mi_meta = float(meta_row[0]) if meta_row and meta_row[0] else 0.0

        ultimos_prospectos = self.db.fetch_all_dict("""
            SELECT p.nombre, p.estado, p.fecha_registro
            FROM prospectos p
            WHERE p.vendedor_id = ? AND p.estado NOT IN ('Cerrado', 'Papelera')
            ORDER BY p.id DESC
            LIMIT 10
        """, (vendedor_id,))

        return {
            'metricas': {
                'activos': mis_activos,
                'historicos': mis_historicos,
                'clientes': mis_clientes,
                'ventas': mis_ventas,
                'ingresos': mis_ingresos,
                'meta': mi_meta
            },
            'ultimos_prospectos': ultimos_prospectos
        }
