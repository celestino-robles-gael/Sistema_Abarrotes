from tkinter import *
from tkinter import messagebox


class MenuView:
    def __init__(self, ventana, empleado):
        self.ventana = ventana
        self.empleado = empleado
        self.ventana.title("Sistema de Abarrotes")
        self.ventana.geometry("900x600")
        self.ventana.resizable(1, 1)

        self.borrarPantalla()
        self.barraMenu()
        self.inicio_view()

    def borrarPantalla(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

    def barraMenu(self):
        self.barra = Menu(self.ventana)
        self.ventana.config(menu=self.barra)

        # Menu de empleados
        if self.empleado[3] == "admin":
            self.menu_empleados = Menu(self.barra, tearoff=0)
            self.menu_empleados.add_command(label="Agregar empleado", command=lambda: self.empleados_view("insertar"))
            self.menu_empleados.add_command(label="Eliminar empleado", command=lambda: self.empleados_view("eliminar"))
            self.menu_empleados.add_command(label="Modificar empleado", command=lambda: self.empleados_view("modificar"))
            self.menu_empleados.add_command(label="Consultar empleados", command=lambda: self.empleados_view("consultar"))
            self.barra.add_cascade(label="Empleados", menu=self.menu_empleados)

        # Menu de productos
        self.menu_productos = Menu(self.barra, tearoff=0)

        if self.empleado[3] == "admin":
            self.menu_productos.add_command(label="Agregar producto", command=lambda: self.productos_view("insertar"))
            self.menu_productos.add_command(label="Eliminar producto", command=lambda: self.productos_view("eliminar"))
            self.menu_productos.add_command(label="Modificar producto", command=lambda: self.productos_view("modificar"))

        self.menu_productos.add_command(label="Consultar productos", command=lambda: self.productos_view("consultar"))
        self.barra.add_cascade(label="Productos", menu=self.menu_productos)

        # Menu de ventas
        self.menu_ventas = Menu(self.barra, tearoff=0)

        self.menu_ventas.add_command(label="Registrar venta", command=lambda: self.ventas_view("insertar"))

        if self.empleado[3] == "admin":
            self.menu_ventas.add_command(label="Cancelar venta", command=lambda: self.ventas_view("eliminar"))
            self.menu_ventas.add_command(label="Modificar venta", command=lambda: self.ventas_view("modificar"))

        self.menu_ventas.add_command(label="Consultar ventas", command=lambda: self.ventas_view("consultar"))
        self.barra.add_cascade(label="Ventas", menu=self.menu_ventas)

        # Menu de reportes
        if self.empleado[3] == "admin":
            self.menu_reportes = Menu(self.barra, tearoff=0)
            self.menu_reportes.add_command(label="Reporte mensual", command=self.reportes_view)
            self.barra.add_cascade(label="Reportes", menu=self.menu_reportes)

        # Menu de sesion
        self.menu_sesion = Menu(self.barra, tearoff=0)
        self.menu_sesion.add_command(label="Inicio", command=self.inicio_view)
        self.menu_sesion.add_command(label="Cerrar sesion", command=self.cerrar_sesion)
        self.menu_sesion.add_command(label="Salir", command=self.ventana.destroy)
        self.barra.add_cascade(label="Sesion", menu=self.menu_sesion)

        self.contenido = Frame(self.ventana)
        self.contenido.pack(fill=BOTH, expand=True)

    def borrarContenido(self):
        for widget in self.contenido.winfo_children():
            widget.destroy()

    def inicio_view(self):
        self.borrarContenido()

        Label(self.contenido, text="...::: SISTEMA DE ABARROTES :::...", font=("Arial", 20)).pack(pady=50)
        Label(self.contenido, text=f"Bienvenido {self.empleado[1]} {self.empleado[2]}", font=("Arial", 14)).pack(pady=10)
        Label(self.contenido, text=f"Rol: {self.empleado[3]}").pack(pady=10)

    def empleados_view(self, accion):
        if self.empleado[3] == "admin":
            self.borrarContenido()
            from views.empleados_view import EmpleadosView
            vista = EmpleadosView(self.contenido, self.empleado)

            if accion == "insertar":
                vista.insertar_view()
            elif accion == "eliminar":
                vista.eliminar_view()
            elif accion == "modificar":
                vista.modificar_view()
            elif accion == "consultar":
                vista.consultar_view()

    def productos_view(self, accion):
        if self.empleado[3] != "admin" and accion != "consultar":
            return

        self.borrarContenido()

        from views.productos_view import ProductosView
        vista = ProductosView(self.contenido, self.empleado)

        if accion == "insertar":
            vista.insertar_view()
        elif accion == "eliminar":
            vista.eliminar_view()
        elif accion == "modificar":
            vista.modificar_view()
        elif accion == "consultar":
            vista.consultar_view()

    def ventas_view(self, accion):
        if self.empleado[3] != "admin" and accion in ("eliminar", "modificar"):
            return

        self.borrarContenido()

        from views.ventas_view import VentasView
        vista = VentasView(self.contenido, self.empleado)

        if accion == "insertar":
            vista.insertar_view()
        elif accion == "eliminar":
            vista.eliminar_view()
        elif accion == "modificar":
            vista.modificar_view()
        elif accion == "consultar":
            vista.consultar_view()

    def reportes_view(self):
        if self.empleado[3] == "admin":
            self.borrarContenido()
            from views.reportes_view import ReportesView
            ReportesView(self.contenido, self.empleado)

    def cerrar_sesion(self):
        respuesta = messagebox.askyesno("Cerrar sesion", "¿Deseas cerrar sesion?")
        if respuesta:
            self.ventana.config(menu="")
            self.borrarPantalla()

            from views.login_view import LoginView
            LoginView(self.ventana)
