from conexionBD import conexion, cursor
import mysql.connector


class LoginModel:

    def __init__(self, usuario, contrasena):
        self._usuario = usuario
        self._contrasena = contrasena

    @property
    def usuario(self):
        return self._usuario

    @usuario.setter
    def usuario(self, usuario):
        self._usuario = usuario

    @property
    def contrasena(self):
        return self._contrasena

    @contrasena.setter
    def contrasena(self, contrasena):
        self._contrasena = contrasena

    def iniciar_sesion(self):
        try:
            sql = "SELECT id_empleado, nombre, apellido, rol FROM empleados WHERE usuario = %s AND contrasena = SHA2(%s, 256) AND activo = 1"
            valores = (self._usuario, self._contrasena)
            cursor.execute(sql, valores)
            return cursor.fetchone()

        except mysql.connector.Error:
            return False
