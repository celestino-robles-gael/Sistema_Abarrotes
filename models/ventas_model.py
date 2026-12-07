from conexionBD import conexion, cursor
from decimal import Decimal
import mysql.connector


class VentasModel:
    def __init__(self, id_empleado, productos):
        self._id_empleado = id_empleado
        self._productos = productos

    @property
    def id_empleado(self):
        return self._id_empleado

    @id_empleado.setter
    def id_empleado(self, id_empleado):
        self._id_empleado = id_empleado

    @property
    def productos(self):
        return self._productos

    @productos.setter
    def productos(self, productos):
        self._productos = productos

    @staticmethod
    def consultar_productos():
        try:
            cursor.execute(
                "SELECT id_producto, nombre, precio, stock FROM productos WHERE activo=1 AND stock>0"
            )

            return cursor.fetchall()

        except mysql.connector.Error:
            return None

    def guardar_productos(self, id_venta):
        total = Decimal("0.00")

        if not self._productos:
            raise ValueError("La venta no tiene productos")

        productos_registrados = set()

        for producto in self._productos:
            id_producto = producto[0]
            cantidad = producto[1]

            if type(cantidad) is not int or cantidad <= 0 or cantidad > 65535:
                raise ValueError("Cantidad incorrecta")

            if id_producto in productos_registrados:
                raise ValueError("Producto duplicado")

            productos_registrados.add(id_producto)

            cursor.execute(
                "SELECT precio, stock FROM productos WHERE id_producto=%s AND activo=1 FOR UPDATE",
                (id_producto,)
            )

            datos = cursor.fetchone()

            if not datos or datos[1] < cantidad:
                raise ValueError("Producto no disponible o stock insuficiente")

            precio = Decimal(str(datos[0]))

            if not precio.is_finite() or precio <= 0 or precio > Decimal("999.99"):
                raise ValueError("Precio incorrecto")

            if precio != precio.quantize(Decimal("0.01")):
                raise ValueError("Precio con demasiados decimales")

            subtotal = precio * cantidad

            if subtotal > Decimal("99999.99"):
                raise ValueError("Subtotal fuera del límite permitido")

            total += subtotal

            if total > Decimal("99999.99"):
                raise ValueError("Total fuera del límite permitido")

            cursor.execute(
                "INSERT INTO detalle_ventas (id_venta, id_producto, cantidad, precio_unitario, subtotal) VALUES (%s, %s, %s, %s, %s)",
                (id_venta, id_producto, cantidad, precio, subtotal)
            )

            cursor.execute(
                "UPDATE productos SET stock=stock-%s WHERE id_producto=%s AND stock>=%s",
                (cantidad, id_producto, cantidad)
            )

            if cursor.rowcount != 1:
                raise ValueError("Existencias insuficientes")

        if total <= 0:
            raise ValueError("Total incorrecto")

        cursor.execute(
            "UPDATE ventas SET total=%s WHERE id_venta=%s",
            (total, id_venta)
        )

    def insertar(self):
        try:
            cursor.execute(
                "SELECT id_empleado FROM empleados WHERE id_empleado=%s AND activo=1 FOR UPDATE",
                (self._id_empleado,)
            )

            if not cursor.fetchone():
                raise ValueError("Empleado no disponible")

            cursor.execute(
                "INSERT INTO ventas (id_empleado, total) VALUES (%s, %s)",
                (self._id_empleado, 0)
            )

            id_venta = cursor.lastrowid

            self.guardar_productos(id_venta)

            conexion.commit()
            return True

        except (mysql.connector.Error, ValueError):
            conexion.rollback()
            return False

    @staticmethod
    def consultar():
        try:
            cursor.execute(
                "SELECT v.id_venta, CONCAT(e.nombre, ' ', e.apellido), v.fecha, v.total, v.estado FROM ventas v INNER JOIN empleados e ON v.id_empleado=e.id_empleado ORDER BY v.id_venta DESC"
            )

            return cursor.fetchall()

        except mysql.connector.Error:
            return None

    @staticmethod
    def buscar(id):
        try:
            cursor.execute(
                "SELECT v.id_venta, CONCAT(e.nombre, ' ', e.apellido), v.fecha, v.total, v.estado FROM ventas v INNER JOIN empleados e ON v.id_empleado=e.id_empleado WHERE v.id_venta=%s",
                (id,)
            )

            return cursor.fetchone()

        except mysql.connector.Error:
            return None

    @staticmethod
    def consultar_detalle(id):
        try:
            cursor.execute(
                "SELECT d.id_producto, p.nombre, d.precio_unitario, d.cantidad, d.subtotal FROM detalle_ventas d INNER JOIN productos p ON d.id_producto=p.id_producto WHERE d.id_venta=%s",
                (id,)
            )

            return cursor.fetchall()

        except mysql.connector.Error:
            return None

    @staticmethod
    def recuperar_stock(id):
        cursor.execute(
            "SELECT id_producto, cantidad FROM detalle_ventas WHERE id_venta=%s",
            (id,)
        )

        productos = cursor.fetchall()

        for producto in productos:
            id_producto = producto[0]
            cantidad = producto[1]

            cursor.execute(
                "SELECT stock FROM productos WHERE id_producto=%s FOR UPDATE",
                (id_producto,)
            )

            datos = cursor.fetchone()

            if not datos:
                raise ValueError("Producto no encontrado")

            if cantidad <= 0 or datos[0] + cantidad > 65535:
                raise ValueError("Se supera el límite de existencias")

            cursor.execute(
                "UPDATE productos SET stock=stock+%s WHERE id_producto=%s",
                (cantidad, id_producto)
            )

    @staticmethod
    def eliminar(id):
        try:
            cursor.execute(
                "SELECT estado FROM ventas WHERE id_venta=%s FOR UPDATE",
                (id,)
            )

            venta = cursor.fetchone()

            if not venta or venta[0] != "activa":
                conexion.rollback()
                return False

            VentasModel.recuperar_stock(id)

            cursor.execute(
                "UPDATE ventas SET estado='cancelada' WHERE id_venta=%s",
                (id,)
            )

            conexion.commit()
            return True

        except (mysql.connector.Error, ValueError):
            conexion.rollback()
            return False

    def actualizar(self, id):
        try:
            cursor.execute(
                "SELECT estado FROM ventas WHERE id_venta=%s FOR UPDATE",
                (id,)
            )

            venta = cursor.fetchone()

            if not venta or venta[0] != "activa":
                conexion.rollback()
                return False

            VentasModel.recuperar_stock(id)

            cursor.execute(
                "DELETE FROM detalle_ventas WHERE id_venta=%s",
                (id,)
            )

            self.guardar_productos(id)

            conexion.commit()
            return True

        except (mysql.connector.Error, ValueError):
            conexion.rollback()
            return False