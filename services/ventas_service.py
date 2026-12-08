"""
Servicio de lógica de negocio para Ventas:
Registro de ventas (individual o múltiple), cálculo de montos/descuentos y exportación CSV (0% Tkinter).
"""
import csv
import re


class VentasService:
    def __init__(self, db_manager):
        self.db = db_manager

    def obtener_ventas(self, vendedor_id=None):
        filtro = "WHERE v.vendedor_id = ?" if vendedor_id is not None else ""
        params = (vendedor_id,) if vendedor_id is not None else ()
        return self.db.fetch_all_dict(f"""
            SELECT v.id, c.numero_alumno, c.nombre as cliente, cur.nombre as curso, u.nombre as vendedor,
                   v.fecha_venta, v.descuento, v.monto, v.vendedor_id
            FROM ventas v
            JOIN clientes c ON v.cliente_id = c.id
            JOIN cursos cur ON v.curso_id = cur.id
            JOIN usuarios u ON v.vendedor_id = u.id
            {filtro}
            ORDER BY v.fecha_venta DESC
        """, params)

    @staticmethod
    def calcular_precio_final(precio_base, texto_descuento):
        """Calcula el precio final aplicando porcentaje (%) o descuento directo ($)."""
        precio_final = float(precio_base or 0.0)
        texto_desc = (texto_descuento or '').strip().lower()

        if texto_desc and texto_desc != 'sin descuento':
            try:
                num_str = re.sub(r'[^\d.]', '', texto_desc)
                if num_str:
                    valor = float(num_str)
                    if '%' in texto_desc:
                        porcentaje_restante = 100.0 - valor
                        precio_final = (precio_base * porcentaje_restante) / 100.0
                    else:
                        precio_final = precio_base - valor if precio_base >= valor else 0.0
            except ValueError:
                pass

        return max(0.0, precio_final)

    def registrar_ventas(self, cliente_ids, curso_id, vendedor_id, descuento_aplicado, clientes_service, cursos_service):
        if not cliente_ids:
            raise ValueError("Por favor selecciona al menos un cliente")
        if not curso_id or not vendedor_id:
            raise ValueError("Por favor selecciona cliente, curso y vendedor")

        descuento_str = (descuento_aplicado or '').strip() or "Sin descuento"
        total_cobrado = 0.0

        for c_id in cliente_ids:
            tipo_del_cliente, _ = clientes_service.obtener_tipo_real_cliente(c_id)
            precio_base = cursos_service.obtener_precio_curso_en_vivo(curso_id, tipo_del_cliente)
            precio_final = self.calcular_precio_final(precio_base, descuento_str)
            total_cobrado += precio_final

            self.db.execute_query("""
                INSERT INTO ventas (cliente_id, curso_id, vendedor_id, monto, descuento)
                VALUES (?, ?, ?, ?, ?)
            """, (c_id, curso_id, vendedor_id, precio_final, descuento_str))

            self.db.execute_query(
                "INSERT INTO cursos_tomados (cliente_id, curso_id) VALUES (?, ?)",
                (c_id, curso_id)
            )

        return total_cobrado

    def exportar_ventas_csv(self, ruta_archivo, es_asesor=False, vendedor_id=None):
        with open(ruta_archivo, mode='w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)

            if es_asesor and vendedor_id is not None:
                writer.writerow(['ID Venta', 'N° Alumno', 'Cliente', 'Curso', 'Fecha de Venta', 'Descuento', 'Monto Cobrado ($)'])
                ventas = self.db.fetch_all_dict("""
                    SELECT v.id, c.numero_alumno, c.nombre as cliente, cur.nombre as curso,
                           DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i') as fecha, v.descuento, v.monto
                    FROM ventas v
                    JOIN clientes c ON v.cliente_id = c.id
                    JOIN cursos cur ON v.curso_id = cur.id
                    WHERE v.vendedor_id = ?
                    ORDER BY v.fecha_venta DESC
                """, (vendedor_id,))

                for v in ventas:
                    writer.writerow([
                        v['id'],
                        v['numero_alumno'],
                        v['cliente'],
                        v['curso'],
                        v['fecha'],
                        v.get('descuento', 'Sin descuento'),
                        v.get('monto') or 0.0
                    ])
            else:
                writer.writerow(['ID Venta', 'N° Alumno', 'Cliente', 'Curso', 'Vendedor', 'Fecha de Venta', 'Descuento', 'Monto Cobrado ($)'])
                ventas = self.db.fetch_all_dict("""
                    SELECT v.id, c.numero_alumno, c.nombre as cliente, cur.nombre as curso,
                           u.nombre as vendedor, DATE_FORMAT(v.fecha_venta, '%d/%m/%Y %H:%i') as fecha, v.descuento, v.monto
                    FROM ventas v
                    JOIN clientes c ON v.cliente_id = c.id
                    JOIN cursos cur ON v.curso_id = cur.id
                    JOIN usuarios u ON v.vendedor_id = u.id
                    ORDER BY v.fecha_venta DESC
                """)

                for v in ventas:
                    writer.writerow([
                        v['id'],
                        v['numero_alumno'],
                        v['cliente'],
                        v['curso'],
                        v['vendedor'],
                        v['fecha'],
                        v.get('descuento', 'Sin descuento'),
                        v.get('monto') or 0.0
                    ])

