from tkinter import *
from tkinter import messagebox, ttk
from controllers.empleados_controller import EmpleadosController

class EmpleadosView:

    def __init__(self, ventana, empleado):
        self.ventana = ventana
        self.empleado = empleado
        self.controlador = EmpleadosController(self)

    def borrarPantalla(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

    def formulario(self):
        Label(self.frame1, text="Nombre").grid(row=1, column=0, padx=5, pady=5)
        self._nombre = Entry(self.frame1)
        self._nombre.grid(row=1, column=1)

        Label(self.frame1, text="Apellido").grid(row=2, column=0, padx=5, pady=5)
        self._apellido = Entry(self.frame1)
        self._apellido.grid(row=2, column=1)

        Label(self.frame1, text="Telefono").grid(row=3, column=0, padx=5, pady=5)
        self._telefono = Entry(self.frame1)
        self._telefono.grid(row=3, column=1)

        Label(self.frame1, text="Usuario").grid(row=4, column=0, padx=5, pady=5)
        self._usuario = Entry(self.frame1)
        self._usuario.grid(row=4, column=1)

        Label(self.frame1, text="Contraseña").grid(row=5, column=0, padx=5, pady=5)
        self._contrasena = Entry(self.frame1, show="*")
        self._contrasena.grid(row=5, column=1)

        Label(self.frame1, text="Rol").grid(row=6, column=0, padx=5, pady=5)
        self._rol = ttk.Combobox(self.frame1, values=["admin", "usuario"], state="readonly", width=17)
        self._rol.grid(row=6, column=1)
        self._rol.set("usuario")

    def insertar_view(self):
        self.borrarPantalla()
        self.accion = "insertar"

        Label(self.ventana, text="...::: AGREGAR EMPLEADO :::...").pack(pady=20)

        self.frame1 = Frame(self.ventana)
        self.frame1.pack()

        self.formulario()

        Button(self.ventana, text="Guardar", width=15, command=self.controlador.insertar_controller).pack(pady=20)

    def eliminar_view(self):
        self.borrarPantalla()
        self.accion = "eliminar"

        Label(self.ventana, text="...::: ELIMINAR EMPLEADO :::...").pack(pady=20)

        self.frame1 = Frame(self.ventana)
        self.frame1.pack()

        Label(self.frame1, text="ID del empleado").grid(row=0, column=0, padx=5, pady=5)
        self.id = Entry(self.frame1)
        self.id.grid(row=0, column=1)

        Button(self.frame1, text="Buscar", command=self.controlador.buscar_controller).grid(row=0, column=2, padx=5)

        self.resultado = Label(self.ventana, text="")
        self.resultado.pack(pady=15)

        self.btn_eliminar = Button(self.ventana, text="Eliminar", width=15, state=DISABLED, command=self.controlador.eliminar_controller)
        self.btn_eliminar.pack(pady=20)

        self.id.bind("<KeyRelease>", self.cambiar_id)

    def modificar_view(self):
        self.borrarPantalla()
        self.accion = "modificar"

        Label(self.ventana, text="...::: MODIFICAR EMPLEADO :::...").pack(pady=20)

        self.frame1 = Frame(self.ventana)
        self.frame1.pack()

        Label(self.frame1, text="ID del empleado").grid(row=0, column=0, padx=5, pady=5)
        self.id = Entry(self.frame1)
        self.id.grid(row=0, column=1)

        Button(self.frame1, text="Buscar", command=self.controlador.buscar_controller).grid(row=0, column=2, padx=5)

        self.formulario()

        self.btn_modificar = Button(self.ventana, text="Modificar", width=15, state=DISABLED, command=self.controlador.modificar_controller)
        self.btn_modificar.pack(pady=20)

        self.id.bind("<KeyRelease>", self.cambiar_id)

    def consultar_view(self):
        self.borrarPantalla()
        self.accion = "consultar"

        Label(self.ventana, text="...::: CONSULTAR EMPLEADOS :::...").pack(pady=20)

        self.frame1 = Frame(self.ventana)
        self.frame1.pack(padx=20, pady=10, fill=BOTH, expand=True)

        self.tree = ttk.Treeview(self.frame1, columns=("id", "nombre", "apellido", "telefono", "usuario", "rol"), show="headings")

        self.tree.heading("id", text="ID")
        self.tree.heading("nombre", text="Nombre")
        self.tree.heading("apellido", text="Apellido")
        self.tree.heading("telefono", text="Telefono")
        self.tree.heading("usuario", text="Usuario")
        self.tree.heading("rol", text="Rol")

        self.tree.column("id", width=50, anchor=CENTER)
        self.tree.column("nombre", width=130)
        self.tree.column("apellido", width=130)
        self.tree.column("telefono", width=110)
        self.tree.column("usuario", width=120)
        self.tree.column("rol", width=80)

        self.scroll = ttk.Scrollbar(self.frame1, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.scroll.set)

        self.scroll.pack(side=RIGHT, fill=Y)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)

        self.controlador.consultar_controller()

    def cambiar_id(self, event):
        if self.accion == "eliminar":
            self.btn_eliminar.config(state=DISABLED)
            self.resultado.config(text="")

        elif self.accion == "modificar":
            self.btn_modificar.config(state=DISABLED)
            self.limpiar_campos()

    def encontrado(self, empleado):
        if self.accion == "eliminar":
            self.resultado.config(text=f"Empleado: {empleado[1]} {empleado[2]}\nUsuario: {empleado[4]}\nRol: {empleado[5]}")
            self.btn_eliminar.config(state=NORMAL)

        elif self.accion == "modificar":
            self.limpiar_campos()

            self._nombre.insert(0, empleado[1])
            self._apellido.insert(0, empleado[2])
            self._telefono.insert(0, empleado[3] or "")
            self._usuario.insert(0, empleado[4])
            self._rol.set(empleado[5])

            self.btn_modificar.config(state=NORMAL)

    def limpiar_campos(self):
        self._nombre.delete(0, END)
        self._apellido.delete(0, END)
        self._telefono.delete(0, END)
        self._usuario.delete(0, END)
        self._contrasena.delete(0, END)
        self._rol.set("usuario")

    def confirmar_eliminacion(self):
        return messagebox.askyesno("Eliminar", "¿Estas seguro de eliminar este empleado?")

    def respuesta_sql(self, respuesta):
        if respuesta:
            messagebox.showinfo("Informacion", "Operacion realizada correctamente")

            if self.accion == "insertar":
                self.insertar_view()

            elif self.accion == "eliminar":
                self.eliminar_view()

            elif self.accion == "modificar":
                self.modificar_view()

        else:
            messagebox.showerror("Error", "No se pudo realizar la operacion. Verifica los datos")
