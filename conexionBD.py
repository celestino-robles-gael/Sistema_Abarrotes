import mysql.connector
from tkinter import messagebox

try:
    conexion = mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="",
        database="minisuper"
    )

    cursor = conexion.cursor(buffered=True)

except mysql.connector.Error:
    messagebox.showerror(
        title="Error de conexión",
        message="Por el momento no es posible conectarse con la base de datos. Inténtelo más tarde."
    )