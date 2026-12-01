"""
Servicio de lógica de negocio para Cursos:
CRUD, precios diferenciados (Afiliado, Asociado, No Asociado, CCIE), cupos, temario y banners (0% Tkinter).
"""


class CursosService:
    def __init__(self, db_manager):
        self.db = db_manager

    def obtener_cursos(self):
        return self.db.fetch_all_dict("SELECT * FROM cursos ORDER BY nombre")

    def obtener_curso_por_id(self, curso_id):
        return self.db.fetch_one_dict("SELECT * FROM cursos WHERE id = ?", (curso_id,))

    @staticmethod
    def _limpiar_costo(valor):
        if valor is None or str(valor).strip() == '':
            return 0.0
        try:
            return float(str(valor).replace('$', '').replace(',', '').strip())
        except ValueError:
            return 0.0

    def crear_curso(self, data):
        if not data.get('nombre') or not str(data['nombre']).strip():
            raise ValueError("El nombre es obligatorio")

        costos = {
            c_key: self._limpiar_costo(data.get(c_key))
            for c_key in ('costo_afiliado', 'costo_asociado', 'costo_no_asociado', 'costo_ccie')
        }
        certificacion = 1 if data.get('certificacion_conocer') in ('Sí', True, 1, '1') else 0
        modalidad = (data.get('modalidad') or 'Virtual').strip()
        estatus = (data.get('estatus') or 'En venta').strip()
        try:
            cupo_minimo = max(1, int(data.get('cupo_minimo') or 15))
        except ValueError:
            cupo_minimo = 15
        temario = (data.get('temario') or '').strip()
        banner_archivo = data.get('banner_archivo') or None

        self.db.execute_query("""
            INSERT INTO cursos
            (nombre, descripcion, tipo, costo_afiliado, costo_asociado, costo_no_asociado, costo_ccie,
             duracion, certificacion_conocer, modalidad, estatus, cupo_minimo, temario, banner_archivo)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            str(data['nombre']).strip(),
            data.get('descripcion') or '',
            data.get('tipo') or 'Curso',
            costos['costo_afiliado'],
            costos['costo_asociado'],
            costos['costo_no_asociado'],
            costos['costo_ccie'],
            data.get('duracion') or '',
            certificacion,
            modalidad,
            estatus,
            cupo_minimo,
            temario,
            banner_archivo
        ))

    def actualizar_curso(self, curso_id, data):
        if not data.get('nombre') or not str(data['nombre']).strip():
            raise ValueError("El nombre es obligatorio")

        costos = {
            c_key: self._limpiar_costo(data.get(c_key))
            for c_key in ('costo_afiliado', 'costo_asociado', 'costo_no_asociado', 'costo_ccie')
        }
        certificacion = 1 if data.get('certificacion_conocer') in ('Sí', True, 1, '1') else 0
        modalidad = (data.get('modalidad') or 'Virtual').strip()
        estatus = (data.get('estatus') or 'En venta').strip()
        try:
            cupo_minimo = max(1, int(data.get('cupo_minimo') or 15))
        except ValueError:
            cupo_minimo = 15
        temario = (data.get('temario') or '').strip()

        if data.get('banner_archivo'):
            self.db.execute_query("""
                UPDATE cursos SET
                    nombre=?, descripcion=?, tipo=?,
                    costo_afiliado=?, costo_asociado=?, costo_no_asociado=?, costo_ccie=?,
                    duracion=?, certificacion_conocer=?, modalidad=?, estatus=?,
                    cupo_minimo=?, temario=?, banner_archivo=?
                WHERE id=?
            """, (
                str(data['nombre']).strip(),
                data.get('descripcion') or '',
                data.get('tipo') or 'Curso',
                costos['costo_afiliado'],
                costos['costo_asociado'],
                costos['costo_no_asociado'],
                costos['costo_ccie'],
                data.get('duracion') or '',
                certificacion,
                modalidad,
                estatus,
                cupo_minimo,
                temario,
                data['banner_archivo'],
                curso_id
            ))
        else:
            self.db.execute_query("""
                UPDATE cursos SET
                    nombre=?, descripcion=?, tipo=?,
                    costo_afiliado=?, costo_asociado=?, costo_no_asociado=?, costo_ccie=?,
                    duracion=?, certificacion_conocer=?, modalidad=?, estatus=?,
                    cupo_minimo=?, temario=?
                WHERE id=?
            """, (
                str(data['nombre']).strip(),
                data.get('descripcion') or '',
                data.get('tipo') or 'Curso',
                costos['costo_afiliado'],
                costos['costo_asociado'],
                costos['costo_no_asociado'],
                costos['costo_ccie'],
                data.get('duracion') or '',
                certificacion,
                modalidad,
                estatus,
                cupo_minimo,
                temario,
                curso_id
            ))

    def eliminar_curso(self, curso_id):
        # Verificamos si tiene ventas asociadas para evitar error crudo de llave foránea
        ventas_row = self.db.fetch_one("SELECT COUNT(*) FROM ventas WHERE curso_id = ?", (curso_id,))
        if ventas_row and ventas_row[0] > 0:
            raise ValueError("No se puede eliminar este curso porque ya tiene ventas registradas.")
        self.db.execute_query("DELETE FROM cursos_tomados WHERE curso_id = ?", (curso_id,))
        self.db.execute_query("DELETE FROM cursos WHERE id = ?", (curso_id,))

    def obtener_cursos_detalle_web(self):
        """Devuelve el catálogo completo de cursos con conteo real de inscritos y lista de alumnos para la vista web."""
        cursos = self.db.fetch_all_dict("SELECT * FROM cursos ORDER BY id DESC")

        inscritos_rows = self.db.fetch_all_dict("""
            SELECT v.curso_id, c.numero_alumno, c.nombre, c.correo,
                   v.monto, v.descuento,
                   DATE_FORMAT(v.fecha_venta, '%d/%m/%Y') as fecha_fmt
            FROM ventas v
            JOIN clientes c ON v.cliente_id = c.id
            ORDER BY v.fecha_venta DESC
        """)

        mapa_alumnos = {}
        for r in inscritos_rows:
            cid = r['curso_id']
            mapa_alumnos.setdefault(cid, []).append({
                'numero_alumno': r['numero_alumno'],
                'nombre': r['nombre'],
                'correo': r.get('correo') or 'Sin correo',
                'monto': float(r['monto'] or 0.0),
                'fecha': r['fecha_fmt'] or '',
                'estatusPago': 'Pagado'
            })

        resultado = []
        for cur in cursos:
            alumnos = mapa_alumnos.get(cur['id'], [])
            inscritos = len(alumnos)
            minimo = int(cur.get('cupo_minimo') or 15)
            temario_raw = (cur.get('temario') or '').strip()
            temario_lista = [m.strip() for m in temario_raw.split(',') if m.strip()] if temario_raw else []
            if not temario_lista and cur.get('descripcion'):
                temario_lista = [cur['descripcion']]

            resultado.append({
                'id': cur['id'],
                'nombre': cur['nombre'],
                'descripcion': cur.get('descripcion') or '',
                'tipo': cur.get('tipo') or 'Curso',
                'modalidad': cur.get('modalidad') or 'Virtual',
                'estatus': cur.get('estatus') or 'En venta',
                'duracion': cur.get('duracion') or 'Por definir',
                'certificacion_conocer': bool(cur.get('certificacion_conocer')),
                'costo_afiliado': float(cur.get('costo_afiliado') or 0.0),
                'costo_asociado': float(cur.get('costo_asociado') or 0.0),
                'costo_no_asociado': float(cur.get('costo_no_asociado') or 0.0),
                'costo_ccie': float(cur.get('costo_ccie') or 0.0),
                'inscritos': inscritos,
                'minimo': minimo,
                'faltan': max(0, minimo - inscritos),
                'temario_texto': temario_raw,
                'temario': temario_lista,
                'banner_archivo': cur.get('banner_archivo') or '',
                'alumnos': alumnos
            })

        return resultado

    def obtener_precio_curso_en_vivo(self, curso_id, tipo_cliente):
        """Lee los 4 precios del curso directo de MySQL y devuelve el monto según el tipo de cliente."""
        cur = self.db.fetch_one_dict(
            "SELECT costo_afiliado, costo_asociado, costo_no_asociado, costo_ccie FROM cursos WHERE id = ?",
            (curso_id,)
        )
        if not cur:
            return 0.0
        mapa = {
            'Afiliado': cur.get('costo_afiliado') or 0.0,
            'Asociado': cur.get('costo_asociado') or 0.0,
            'No Asociado': cur.get('costo_no_asociado') or 0.0,
            'CCIE': cur.get('costo_ccie') or 0.0
        }
        return float(mapa.get(tipo_cliente, 0.0))
