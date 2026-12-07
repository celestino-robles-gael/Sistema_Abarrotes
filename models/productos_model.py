from conexionBD import conexion, cursor
import mysql.connector


class ProductosModel:
    def __init__(self, codigo, nombre, categoria, precio, stock):
        self._codigo = codigo
        self._nombre = nombre
        self._categoria = categoria
        self._precio = precio
        self._stock = stock

    @property
    def codigo(self):
        return self._codigo

    @codigo.setter
    def codigo(self, codigo):
        self._codigo = codigo

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, nombre):
        self._nombre = nombre

    @property
    def categoria(self):
        return self._categoria

    @categoria.setter
    def categoria(self, categoria):
        self._categoria = categoria

    @property
    def precio(self):
        return self._precio

    @precio.setter
    def precio(self, precio):
        self._precio = precio

    @property
    def stock(self):
        return self._stock

    @stock.setter
    def stock(self, stock):
        self._stock = stock

    def insertar(self):
        try:
            cursor.execute(
                "INSERT INTO productos (codigo, nombre, categoria, precio, stock) VALUES (%s, %s, %s, %s, %s)",
                (
                    self._codigo,
                    self._nombre,
                    self._categoria,
                    self._precio,
                    self._stock
                )
            )

            conexion.commit()
            return True

        except mysql.connector.Error:
            conexion.rollback()
            return False

    @staticmethod
    def consultar():
        try:
            cursor.execute(
                "SELECT id_producto, codigo, nombre, categoria, precio, stock FROM productos WHERE activo=1"
            )

            return cursor.fetchall()

        except mysql.connector.Error:
            return None

    @staticmethod
    def eliminar(id):
        try:
            cursor.execute(
                "UPDATE productos SET activo=0 WHERE id_producto=%s AND activo=1",
                (id,)
            )

            respuesta = cursor.rowcount > 0
            conexion.commit()

            return respuesta

        except mysql.connector.Error:
            conexion.rollback()
            return False

    def actualizar(self, id):
        try:
            cursor.execute(
                "UPDATE productos SET codigo=%s, nombre=%s, categoria=%s, precio=%s, stock=%s WHERE id_producto=%s AND activo=1",
                (
                    self._codigo,
                    self._nombre,
                    self._categoria,
                    self._precio,
                    self._stock,
                    id
                )
            )

            conexion.commit()
            return True

        except mysql.connector.Error:
            conexion.rollback()
            return False

    @staticmethod
    def buscar(id):
        try:
            cursor.execute(
                "SELECT id_producto, codigo, nombre, categoria, precio, stock FROM productos WHERE id_producto=%s AND activo=1",
                (id,)
            )

            return cursor.fetchone()

        except mysql.connector.Error:
            return None