from conexionBD import conexion, cursor
import mysql.connector


class ReportesModel:
    def __init__(self, mes, anio):
        self._mes = mes
        self._anio = anio

    @property
    def mes(self):
        return self._mes

    @mes.setter
    def mes(self, mes):
        self._mes = mes

    @property
    def anio(self):
        return self._anio

    @anio.setter
    def anio(self, anio):
        self._anio = anio

    def consultar(self):
        try:
            cursor.execute("SELECT v.id_venta, CONCAT(e.nombre, ' ', e.apellido), v.fecha, v.total FROM ventas v INNER JOIN empleados e ON v.id_empleado=e.id_empleado WHERE MONTH(v.fecha)=%s AND YEAR(v.fecha)=%s AND v.estado='activa' ORDER BY v.fecha", (self._mes, self._anio))
            return cursor.fetchall()

        except mysql.connector.Error:
            return None
        