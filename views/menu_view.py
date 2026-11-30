
from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk


class MenuView:

    def __init__(self, ventana, empleado):
        self.ventana = ventana
        self.empleado = empleado
        self.ventana.title("EL BARATERO - Sistema de abarrotes")
        self.ventana.geometry("1280x720")
        self.ventana.resizable(0, 0)
        self.ventana.config(bg="white")

        self.borrarPantalla()
        self.cargar_iconos()
        self.barraMenu()
        self.inicio_view()

    def borrarPantalla(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

    def cargar_iconos(self):
        self.icono_inicio = ImageTk.PhotoImage(Image.open("assets/inicio.png").resize((28, 28), Image.Resampling.LANCZOS))
        self.icono_ventas = ImageTk.PhotoImage(Image.open("assets/ventas.png").resize((28, 28), Image.Resampling.LANCZOS))
        self.icono_inventario = ImageTk.PhotoImage(Image.open("assets/inventario.png").resize((28, 28), Image.Resampling.LANCZOS))
        self.icono_empleados = ImageTk.PhotoImage(Image.open("assets/empleados.png").resize((28, 28), Image.Resampling.LANCZOS))
        self.icono_reportes = ImageTk.PhotoImage(Image.open("assets/reportes.png").resize((28, 28), Image.Resampling.LANCZOS))
        self.icono_usuario = ImageTk.PhotoImage(Image.open("assets/usuario.png").resize((42, 42), Image.Resampling.LANCZOS))
        self.icono_tienda = ImageTk.PhotoImage(Image.open("assets/tienda.png").resize((100, 100), Image.Resampling.LANCZOS))

    def barraMenu(self):
        self.ventana.config(menu="")

        # Encabezado
        self.encabezado = Frame(self.ventana, bg="#414184", height=85)
        self.encabezado.pack(fill=X)
        self.encabezado.pack_propagate(False)

        self.logo = Frame(self.encabezado, bg="#414184")
        self.logo.pack(side=LEFT, padx=25)

        Label(self.logo, text="EL BARATERO", font=("Arial", 22, "bold"), bg="#414184", fg="white").pack(anchor=W, pady=(12, 0))
        Label(self.logo, text="── M I N I S Ú P E R ──", font=("Arial", 9), bg="#414184", fg="white").pack(anchor=W)

        # Usuario
        self.btn_usuario = Menubutton(self.encabezado, image=self.icono_usuario, bg="#414184", activebackground="#414184", relief=FLAT, cursor="hand2")
        self.btn_usuario.pack(side=RIGHT, padx=25)

        self.menu_usuario = Menu(self.btn_usuario, tearoff=0, font=("Arial", 11))
        self.btn_usuario.config(menu=self.menu_usuario)

        self.menu_usuario.add_command(label=f"{self.empleado[1]} {self.empleado[2]}", state=DISABLED)
        self.menu_usuario.add_command(label=f"Rol: {self.empleado[3]}", state=DISABLED)
        self.menu_usuario.add_separator()
        self.menu_usuario.add_command(label="Cerrar sesión", command=self.cerrar_sesion)

        # Menu lateral
        self.lateral = Frame(self.ventana, bg="#414184", width=260)
        self.lateral.pack(side=LEFT, fill=Y)
        self.lateral.pack_propagate(False)

        Label(self.lateral, text="MENÚ PRINCIPAL", font=("Arial", 11), bg="#414184", fg="#BDBDD8").pack(anchor=W, padx=25, pady=(25, 20))

        # Inicio
        self.btn_inicio = Button(self.lateral, text="  Inicio", image=self.icono_inicio, compound=LEFT, font=("Arial", 13, "bold"), bg="#414184", fg="white", activebackground="#56569B", activeforeground="white", relief=FLAT, anchor=W, cursor="hand2", command=self.inicio_view)
        self.btn_inicio.pack(fill=X, ipady=12, padx=20, pady=3)

        # Ventas
        self.btn_ventas = Button(self.lateral, text="  Ventas", image=self.icono_ventas, compound=LEFT, font=("Arial", 13, "bold"), bg="#414184", fg="white", activebackground="#56569B", activeforeground="white", relief=FLAT, anchor=W, cursor="hand2", command=self.ventas_view)
        self.btn_ventas.pack(fill=X, ipady=12, padx=20, pady=3)

        # Inventario
        self.btn_productos = Button(self.lateral, text="  Inventario", image=self.icono_inventario, compound=LEFT, font=("Arial", 13, "bold"), bg="#414184", fg="white", activebackground="#56569B", activeforeground="white", relief=FLAT, anchor=W, cursor="hand2", command=self.productos_view)
        self.btn_productos.pack(fill=X, ipady=12, padx=20, pady=3)

        # Empleados
        if self.empleado[3] == "admin":
            self.btn_empleados = Button(self.lateral, text="  Empleados", image=self.icono_empleados, compound=LEFT, font=("Arial", 13, "bold"), bg="#414184", fg="white", activebackground="#56569B", activeforeground="white", relief=FLAT, anchor=W, cursor="hand2", command=self.empleados_view)
            self.btn_empleados.pack(fill=X, ipady=12, padx=20, pady=3)

            # Reportes
            self.btn_reportes = Button(self.lateral, text="  Reportes", image=self.icono_reportes, compound=LEFT, font=("Arial", 13, "bold"), bg="#414184", fg="white", activebackground="#56569B", activeforeground="white", relief=FLAT, anchor=W, cursor="hand2", command=self.reportes_view)
            self.btn_reportes.pack(fill=X, ipady=12, padx=20, pady=3)

        # Area de contenido
        self.contenido = Frame(self.ventana, bg="white")
        self.contenido.pack(side=LEFT, fill=BOTH, expand=True)

    def borrarContenido(self):
        for widget in self.contenido.winfo_children():
            widget.destroy()

    def inicio_view(self):
        self.borrarContenido()

        self.bienvenida = Frame(self.contenido, bg="white")
        self.bienvenida.place(relx=0.5, rely=0.5, anchor=CENTER)

        Label(self.bienvenida, image=self.icono_tienda, bg="white").pack(pady=15)

        Label(self.bienvenida, text="BIENVENIDO", font=("Arial", 28, "bold"), bg="white", fg="#161616").pack(pady=10)

        Label(self.bienvenida, text="Sistema de gestión de ventas diseñado para tu negocio.", font=("Arial", 12), bg="white", fg="#161616").pack()

        Label(self.bienvenida, text="Selecciona una opción del menú para comenzar.", font=("Arial", 12), bg="white", fg="#161616").pack()

    def empleados_view(self):
        if self.empleado[3] == "admin":
            self.borrarContenido()

            from views.empleados_view import EmpleadosView

            self.vista_empleados = EmpleadosView(self.contenido, self.empleado)
            self.vista_empleados.consultar_view()

    def productos_view(self):
        self.borrarContenido()

        from views.productos_view import ProductosView

        self.vista_productos = ProductosView(self.contenido, self.empleado)
        self.vista_productos.consultar_view()

    def ventas_view(self):
        self.borrarContenido()

        from views.ventas_view import VentasView

        self.vista_ventas = VentasView(self.contenido, self.empleado)
        self.vista_ventas.consultar_view()

    def reportes_view(self):
        if self.empleado[3] == "admin":
            self.borrarContenido()

            from views.reportes_view import ReportesView

            ReportesView(self.contenido, self.empleado)

    def cerrar_sesion(self):
        respuesta = messagebox.askyesno("Cerrar sesión", "¿Deseas cerrar sesión?")

        if respuesta:
            self.borrarPantalla()

            from views.login_view import LoginView

            LoginView(self.ventana)
