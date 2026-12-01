"""
Servicio de lógica de negocio para Clientes:
Búsqueda, listado general y por asesor, edición, baja, historial de cursos y resolución de tipo/sección (0% Tkinter).
"""


class ClientesService:
    def __init__(self, db_manager):
        self.db = db_manager

    def obtener_clientes(self):
        return self.db.fetch_all_dict("""
            SELECT c.id, c.numero_alumno, c.nombre, c.telefono, c.correo, c.edad, c.grado_estudios,
                   GROUP_CONCAT(CONCAT(cur.nombre, ' [', DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i'), ']') SEPARATOR '  |  ') as cursos
            FROM clientes c
            LEFT JOIN ventas v ON c.id = v.cliente_id
            LEFT JOIN cursos cur ON v.curso_id = cur.id
            GROUP BY c.id
            ORDER BY c.numero_alumno
        """)

    def buscar_clientes(self, term):
        term_clean = (term or '').strip()
        if not term_clean:
            return self.obtener_clientes()

        like_val = f"%{term_clean}%"
        return self.db.fetch_all_dict("""
            SELECT c.id, c.numero_alumno, c.nombre, c.telefono, c.correo, c.edad, c.grado_estudios,
                   GROUP_CONCAT(CONCAT(cur.nombre, ' [', DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i'), ']') SEPARATOR '  |  ') as cursos
            FROM clientes c
            LEFT JOIN ventas v ON c.id = v.cliente_id
            LEFT JOIN cursos cur ON v.curso_id = cur.id
            WHERE c.nombre LIKE ? OR c.correo LIKE ? OR c.numero_alumno LIKE ?
            GROUP BY c.id
            ORDER BY c.numero_alumno
        """, (like_val, like_val, like_val))

    def obtener_clientes_asesor(self, vendedor_id):
        try:
            clientes = self.db.fetch_all_dict("""
                SELECT c.id, c.numero_alumno, c.nombre, c.telefono, c.correo,
                       GROUP_CONCAT(CONCAT(cur.nombre, ' [', DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i'), ']') SEPARATOR '  |  ') as cursos
                FROM clientes c
                LEFT JOIN ventas v ON c.id = v.cliente_id
                LEFT JOIN cursos cur ON v.curso_id = cur.id
                WHERE c.vendedor_id = ?
                GROUP BY c.id
                ORDER BY c.numero_alumno
            """, (vendedor_id,))
        except Exception:
            clientes = self.db.fetch_all_dict("""
                SELECT c.id, c.numero_alumno, c.nombre, c.telefono, c.correo,
                       GROUP_CONCAT(CONCAT(cur.nombre, ' [', DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i'), ']') SEPARATOR '  |  ') as cursos
                FROM clientes c
                LEFT JOIN ventas v ON c.id = v.cliente_id
                LEFT JOIN cursos cur ON v.curso_id = cur.id
                WHERE v.vendedor_id = ?
                GROUP BY c.id
                ORDER BY c.numero_alumno
            """, (vendedor_id,))

        for cliente in clientes:
            cursos_completos = str(cliente.get('cursos') or '').strip()
            if cursos_completos:
                lista_cursos = cursos_completos.split('  |  ')
                total_cursos = len(lista_cursos)
                if total_cursos > 1:
                    cliente['cursos_mostrar'] = f"({total_cursos} cursos) Último: {lista_cursos[-1]}"
                else:
                    cliente['cursos_mostrar'] = lista_cursos[0]
            else:
                cliente['cursos_mostrar'] = "Sin cursos"

        return clientes

    def obtener_todos_clientes_basico(self):
        return self.db.fetch_all_dict(
            "SELECT id, numero_alumno, nombre, tipo_cliente, prospecto_id FROM clientes"
        )

    def obtener_cliente_por_numero(self, numero_alumno):
        return self.db.fetch_one_dict(
            "SELECT * FROM clientes WHERE numero_alumno = ?",
            (numero_alumno,)
        )

    def actualizar_cliente(self, numero_alumno, data):
        if not data.get('nombre') or not str(data['nombre']).strip():
            raise ValueError("El nombre es obligatorio")

        self.db.execute_query("""
            UPDATE clientes SET
                nombre=?, telefono=?, correo=?, direccion=?,
                fecha_nacimiento=?, edad=?, grado_estudios=?, rfc=?
            WHERE numero_alumno=?
        """, (
            str(data['nombre']).strip(),
            data.get('telefono') or '',
            data.get('correo') or '',
            data.get('direccion') or '',
            data.get('fecha_nacimiento') or None,
            data.get('edad') or None,
            data.get('grado_estudios') or '',
            data.get('rfc') or '',
            numero_alumno
        ))

    def eliminar_cliente(self, numero_alumno):
        cliente = self.obtener_cliente_por_numero(numero_alumno)
        if not cliente:
            raise ValueError("Cliente no encontrado")

        cliente_id = cliente['id']
        self.db.execute_query("DELETE FROM cursos_tomados WHERE cliente_id = ?", (cliente_id,))
        self.db.execute_query("DELETE FROM ventas WHERE cliente_id = ?", (cliente_id,))
        self.db.execute_query("DELETE FROM clientes WHERE id = ?", (cliente_id,))

    def obtener_historial_cursos(self, numero_alumno):
        cliente = self.db.fetch_one_dict(
            "SELECT id, nombre FROM clientes WHERE numero_alumno = ?",
            (numero_alumno,)
        )
        if not cliente:
            return None

        cursos = self.db.fetch_all_dict("""
            SELECT cur.nombre, DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i') as fecha, v.monto
            FROM ventas v
            JOIN cursos cur ON v.curso_id = cur.id
            WHERE v.cliente_id = ?
            ORDER BY v.fecha_venta DESC
        """, (cliente['id'],))

        return {
            'cliente': cliente,
            'cursos': cursos
        }

    def obtener_tipo_real_cliente(self, cliente_id):
        """Devuelve (tipo_base_para_precio, texto_para_mostrar_en_pantalla)."""
        cli = self.db.fetch_one_dict(
            "SELECT nombre, tipo_cliente, prospecto_id, numero_seccion, nombre_seccion FROM clientes WHERE id = ?",
            (cliente_id,)
        )
        if not cli:
            return 'No Asociado', 'No Asociado'

        tipo = (cli.get('tipo_cliente') or '').strip()
        num_sec = (cli.get('numero_seccion') or '').strip()
        nom_sec = (cli.get('nombre_seccion') or '').strip()

        # Si falta el tipo o los datos de sección en Afiliado/Asociado, los rescatamos de prospectos
        if not tipo or tipo == 'No Asociado' or (tipo in ('Afiliado', 'Asociado') and not num_sec):
            p = None
            if cli.get('prospecto_id'):
                p = self.db.fetch_one_dict(
                    "SELECT tipo_prospecto, numero_seccion, nombre_seccion FROM prospectos WHERE id = ?",
                    (cli['prospecto_id'],)
                )
            if not p:
                p = self.db.fetch_one_dict(
                    "SELECT tipo_prospecto, numero_seccion, nombre_seccion FROM prospectos WHERE ? LIKE CONCAT(nombre, '%') ORDER BY id DESC LIMIT 1",
                    (cli['nombre'],)
                )
            if p:
                if not tipo or tipo == 'No Asociado':
                    tipo = (p.get('tipo_prospecto') or 'No Asociado').strip()
                if not num_sec:
                    num_sec = (p.get('numero_seccion') or '').strip()
                if not nom_sec:
                    nom_sec = (p.get('nombre_seccion') or '').strip()

        tipo_base = tipo if tipo in ['Afiliado', 'Asociado', 'No Asociado', 'CCIE'] else 'No Asociado'

        if tipo_base in ('Afiliado', 'Asociado') and (num_sec or nom_sec):
            region_limpia = num_sec.split(' - ', 1)[-1] if ' - ' in num_sec else num_sec
            partes = [dato for dato in (region_limpia, nom_sec) if dato]
            texto_mostrar = f"{tipo_base} ({', '.join(partes)})"
        else:
            texto_mostrar = tipo_base

        return tipo_base, texto_mostrar

