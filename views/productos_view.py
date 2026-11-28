from tkinter import *
from tkinter import messagebox, ttk
from controllers.productos_controller import ProductosController


class ProductosView:
    def __init__(self, ventana, empleado):
        self.ventana = ventana
        self.empleado = empleado
        self.controlador = ProductosController(self)
        self.id_encontrado = None

    def borrarPantalla(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

    def formulario(self):
        Label(self.frame1, text="Codigo").grid(row=1, column=0, padx=5, pady=5)
        self._codigo = Entry(self.frame1)
        self._codigo.grid(row=1, column=1)

        Label(self.frame1, text="Nombre").grid(row=2, column=0, padx=5, pady=5)
        self._nombre = Entry(self.frame1)
        self._nombre.grid(row=2, column=1)

        Label(self.frame1, text="Categoria").grid(row=3, column=0, padx=5, pady=5)
        self._categoria = Entry(self.frame1)
        self._categoria.grid(row=3, column=1)

        Label(self.frame1, text="Precio").grid(row=4, column=0, padx=5, pady=5)
        self._precio = Entry(self.frame1)
        self._precio.grid(row=4, column=1)

        Label(self.frame1, text="Stock").grid(row=5, column=0, padx=5, pady=5)
        self._stock = Entry(self.frame1)
        self._stock.grid(row=5, column=1)

    def insertar_view(self):
        if self.empleado[3] != "admin":
            return

        self.borrarPantalla()
        self.accion = "insertar"

        Label(self.ventana, text="...::: AGREGAR PRODUCTO :::...").pack(pady=20)

        self.frame1 = Frame(self.ventana)
        self.frame1.pack()

        self.formulario()

        Button(self.ventana, text="Guardar", width=15, command=self.controlador.insertar_controller).pack(pady=20)

    def eliminar_view(self):
        if self.empleado[3] != "admin":
            return

        self.borrarPantalla()
        self.accion = "eliminar"
        self.id_encontrado = None

        Label(self.ventana, text="...::: ELIMINAR PRODUCTO :::...").pack(pady=20)

        self.frame1 = Frame(self.ventana)
        self.frame1.pack()

        Label(self.frame1, text="ID del producto").grid(row=0, column=0, padx=5, pady=5)

        self.id = Entry(self.frame1)
        self.id.grid(row=0, column=1)

        Button(self.frame1, text="Buscar", command=self.controlador.buscar_controller).grid(row=0, column=2, padx=5)

        self.resultado = Label(self.ventana, text="")
        self.resultado.pack(pady=15)

        self.btn_eliminar = Button(self.ventana, text="Eliminar", width=15, state=DISABLED, command=self.controlador.eliminar_controller)
        self.btn_eliminar.pack(pady=20)

        self.id.bind("<KeyRelease>", self.cambiar_id)

    def modificar_view(self):
        if self.empleado[3] != "admin":
            return

        self.borrarPantalla()
        self.accion = "modificar"
        self.id_encontrado = None

        Label(self.ventana, text="...::: MODIFICAR PRODUCTO :::...").pack(pady=20)

        self.frame1 = Frame(self.ventana)
        self.frame1.pack()

        Label(self.frame1, text="ID del producto").grid(row=0, column=0, padx=5, pady=5)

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

        Label(self.ventana, text="...::: CONSULTAR PRODUCTOS :::...").pack(pady=20)

        self.frame1 = Frame(self.ventana)
        self.frame1.pack(padx=20, pady=10, fill=BOTH, expand=True)

        self.tree = ttk.Treeview(self.frame1, columns=("id", "codigo", "nombre", "categoria", "precio", "stock"), show="headings")

        self.tree.heading("id", text="ID")
        self.tree.heading("codigo", text="Codigo")
        self.tree.heading("nombre", text="Nombre")
        self.tree.heading("categoria", text="Categoria")
        self.tree.heading("precio", text="Precio")
        self.tree.heading("stock", text="Stock")

        self.tree.column("id", width=50, anchor=CENTER)
        self.tree.column("codigo", width=100)
        self.tree.column("nombre", width=170)
        self.tree.column("categoria", width=130)
        self.tree.column("precio", width=100, anchor=CENTER)
        self.tree.column("stock", width=80, anchor=CENTER)

        self.scroll = ttk.Scrollbar(self.frame1, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.scroll.set)

        self.scroll.pack(side=RIGHT, fill=Y)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)

        self.controlador.consultar_controller()

    def cambiar_id(self, event=None):
        self.id_encontrado = None

        if self.accion == "eliminar":
            self.btn_eliminar.config(state=DISABLED)
            self.resultado.config(text="")

        elif self.accion == "modificar":
            self.btn_modificar.config(state=DISABLED)
            self.limpiar_campos()

    def encontrado(self, producto):
        self.id_encontrado = self.id.get()

        if self.accion == "eliminar":
            self.resultado.config(text=f"Producto: {producto[2]}\nCodigo: {producto[1]}\nCategoria: {producto[3]}\nPrecio: ${producto[4]}\nStock: {producto[5]}")
            self.btn_eliminar.config(state=NORMAL)

        elif self.accion == "modificar":
            self.limpiar_campos()

            self._codigo.insert(0, producto[1])
            self._nombre.insert(0, producto[2])
            self._categoria.insert(0, producto[3] or "")
            self._precio.insert(0, producto[4])
            self._stock.insert(0, producto[5])

            self.btn_modificar.config(state=NORMAL)

    def limpiar_campos(self):
        self._codigo.delete(0, END)
        self._nombre.delete(0, END)
        self._categoria.delete(0, END)
        self._precio.delete(0, END)
        self._stock.delete(0, END)

    def confirmar_eliminacion(self):
        return messagebox.askyesno("Eliminar", "¿Estas seguro de eliminar este producto?")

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
