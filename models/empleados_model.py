from conexionBD import conexion, cursor
import mysql.connector


class EmpleadosModel:
    def __init__(self, nombre, apellido, telefono, usuario, contrasena, rol):
        self._nombre = nombre
        self._apellido = apellido
        self._telefono = telefono
        self._usuario = usuario
        self._contrasena = contrasena
        self._rol = rol

    @property
    def nombre(self):
        return self._nombre

    @property
    def apellido(self):
        return self._apellido

    @property
    def telefono(self):
        return self._telefono

    @property
    def usuario(self):
        return self._usuario

    @property
    def contrasena(self):
        return self._contrasena

    @property
    def rol(self):
        return self._rol

    @nombre.setter
    def nombre(self, nombre):
        self._nombre = nombre

    @apellido.setter
    def apellido(self, apellido):
        self._apellido = apellido

    @telefono.setter
    def telefono(self, telefono):
        self._telefono = telefono

    @usuario.setter
    def usuario(self, usuario):
        self._usuario = usuario

    @contrasena.setter
    def contrasena(self, contrasena):
        self._contrasena = contrasena

    @rol.setter
    def rol(self, rol):
        self._rol = rol

    def insertar(self):
        try:
            cursor.execute(
                "INSERT INTO empleados (nombre, apellido, telefono, usuario, contrasena, rol) VALUES (%s, %s, %s, %s, SHA2(%s, 256), %s)",
                (
                    self._nombre,
                    self._apellido,
                    self._telefono,
                    self._usuario,
                    self._contrasena,
                    self._rol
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
                "SELECT id_empleado, nombre, apellido, telefono, usuario, rol FROM empleados WHERE activo=1"
            )

            return cursor.fetchall()

        except mysql.connector.Error:
            return None

    @staticmethod
    def eliminar(id):
        try:
            cursor.execute(
                "UPDATE empleados SET activo=0 WHERE id_empleado=%s AND activo=1",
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
            if self._contrasena == "":
                cursor.execute(
                    "UPDATE empleados SET nombre=%s, apellido=%s, telefono=%s, usuario=%s, rol=%s WHERE id_empleado=%s AND activo=1",
                    (
                        self._nombre,
                        self._apellido,
                        self._telefono,
                        self._usuario,
                        self._rol,
                        id
                    )
                )

            else:
                cursor.execute(
                    "UPDATE empleados SET nombre=%s, apellido=%s, telefono=%s, usuario=%s, contrasena=SHA2(%s, 256), rol=%s WHERE id_empleado=%s AND activo=1",
                    (
                        self._nombre,
                        self._apellido,
                        self._telefono,
                        self._usuario,
                        self._contrasena,
                        self._rol,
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
                "SELECT id_empleado, nombre, apellido, telefono, usuario, rol FROM empleados WHERE id_empleado=%s AND activo=1",
                (id,)
            )

            return cursor.fetchone()

        except mysql.connector.Error:
            return None