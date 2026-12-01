"""
Servicio de lógica de negocio para Cursos:
CRUD y precios diferenciados (Afiliado, Asociado, No Asociado, CCIE) (0% Tkinter).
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

        self.db.execute_query("""
            INSERT INTO cursos
            (nombre, descripcion, tipo, costo_afiliado, costo_asociado, costo_no_asociado, costo_ccie, duracion, certificacion_conocer)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            str(data['nombre']).strip(),
            data.get('descripcion') or '',
            data.get('tipo') or 'Curso',
            costos['costo_afiliado'],
            costos['costo_asociado'],
            costos['costo_no_asociado'],
            costos['costo_ccie'],
            data.get('duracion') or '',
            certificacion
        ))

    def actualizar_curso(self, curso_id, data):
        if not data.get('nombre') or not str(data['nombre']).strip():
            raise ValueError("El nombre es obligatorio")

        costos = {
            c_key: self._limpiar_costo(data.get(c_key))
            for c_key in ('costo_afiliado', 'costo_asociado', 'costo_no_asociado', 'costo_ccie')
        }
        certificacion = 1 if data.get('certificacion_conocer') in ('Sí', True, 1, '1') else 0

        self.db.execute_query("""
            UPDATE cursos SET
                nombre=?, descripcion=?, tipo=?,
                costo_afiliado=?, costo_asociado=?, costo_no_asociado=?, costo_ccie=?,
                duracion=?, certificacion_conocer=?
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
            curso_id
        ))

    def eliminar_curso(self, curso_id):
        self.db.execute_query("DELETE FROM cursos WHERE id = ?", (curso_id,))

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

