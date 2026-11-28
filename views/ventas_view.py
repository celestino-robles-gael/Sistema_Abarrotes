from tkinter import *
from tkinter import ttk, messagebox
from decimal import Decimal
from controllers.ventas_controller import VentasController


class VentasView:
    def __init__(self, ventana, empleado):
        self.ventana = ventana
        self.empleado = empleado
        self.controlador = VentasController(self)
        self.productos = []
        self.productos_disponibles = []
        self.id_encontrado = None

    def borrarPantalla(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

    def formulario(self):
        self.productos = []

        self.frame2 = Frame(self.ventana)
        self.frame2.pack(pady=10)

        Label(self.frame2, text="Producto").grid(row=0, column=0, padx=5, pady=5)

        self._producto = ttk.Combobox(self.frame2, state="readonly", width=40)
        self._producto.grid(row=0, column=1, padx=5)

        Label(self.frame2, text="Cantidad").grid(row=1, column=0, padx=5, pady=5)

        self._cantidad = Entry(self.frame2)
        self._cantidad.grid(row=1, column=1)

        Button(self.frame2, text="Agregar producto", command=self.controlador.agregar_producto_controller).grid(row=2, column=0, columnspan=2, pady=10)

        self.tree_productos = ttk.Treeview(self.ventana, columns=("id", "producto", "precio", "cantidad", "subtotal"), show="headings", height=7)

        self.tree_productos.heading("id", text="ID")
        self.tree_productos.heading("producto", text="Producto")
        self.tree_productos.heading("precio", text="Precio")
        self.tree_productos.heading("cantidad", text="Cantidad")
        self.tree_productos.heading("subtotal", text="Subtotal")

        self.tree_productos.column("id", width=50, anchor=CENTER)
        self.tree_productos.column("producto", width=200)
        self.tree_productos.column("precio", width=100, anchor=CENTER)
        self.tree_productos.column("cantidad", width=100, anchor=CENTER)
        self.tree_productos.column("subtotal", width=100, anchor=CENTER)

        self.tree_productos.pack(pady=10)

        Button(self.ventana, text="Quitar producto", command=self.quitar_producto).pack(pady=5)

        self.total = Label(self.ventana, text="Total: $0.00", font=("Arial", 14))
        self.total.pack(pady=10)

        self.controlador.cargar_productos()

    def insertar_view(self):
        self.borrarPantalla()
        self.accion = "insertar"

        Label(self.ventana, text="...::: REGISTRAR VENTA :::...").pack(pady=15)
        Label(self.ventana, text=f"Empleado: {self.empleado[1]} {self.empleado[2]}").pack()

        self.formulario()

        Button(self.ventana, text="Registrar venta", width=20, command=self.controlador.insertar_controller).pack(pady=10)

    def eliminar_view(self):
        if self.empleado[3] != "admin":
            return

        self.borrarPantalla()
        self.accion = "eliminar"
        self.id_encontrado = None

        Label(self.ventana, text="...::: CANCELAR VENTA :::...").pack(pady=20)

        self.frame1 = Frame(self.ventana)
        self.frame1.pack()

        Label(self.frame1, text="ID de la venta").grid(row=0, column=0, padx=5, pady=5)

        self.id = Entry(self.frame1)
        self.id.grid(row=0, column=1)

        Button(self.frame1, text="Buscar", command=self.controlador.buscar_controller).grid(row=0, column=2, padx=5)

        self.resultado = Label(self.ventana, text="")
        self.resultado.pack(pady=20)

        self.btn_eliminar = Button(self.ventana, text="Cancelar venta", state=DISABLED, command=self.controlador.eliminar_controller)
        self.btn_eliminar.pack(pady=10)

        self.id.bind("<KeyRelease>", self.cambiar_id)

    def modificar_view(self):
        if self.empleado[3] != "admin":
            return

        self.borrarPantalla()
        self.accion = "modificar"
        self.id_encontrado = None

        Label(self.ventana, text="...::: MODIFICAR VENTA :::...").pack(pady=10)

        self.frame1 = Frame(self.ventana)
        self.frame1.pack()

        Label(self.frame1, text="ID de la venta").grid(row=0, column=0, padx=5, pady=5)

        self.id = Entry(self.frame1)
        self.id.grid(row=0, column=1)

        Button(self.frame1, text="Buscar", command=self.controlador.buscar_controller).grid(row=0, column=2, padx=5)

        self.formulario()

        self.btn_modificar = Button(self.ventana, text="Modificar venta", state=DISABLED, command=self.controlador.modificar_controller)
        self.btn_modificar.pack(pady=10)

        self.id.bind("<KeyRelease>", self.cambiar_id)

    def consultar_view(self):
        self.borrarPantalla()
        self.accion = "consultar"

        Label(self.ventana, text="...::: CONSULTAR VENTAS :::...").pack(pady=20)

        self.frame1 = Frame(self.ventana)
        self.frame1.pack(padx=20, pady=10, fill=BOTH, expand=True)

        self.tree = ttk.Treeview(self.frame1, columns=("id", "empleado", "fecha", "total", "estado"), show="headings")

        self.tree.heading("id", text="ID")
        self.tree.heading("empleado", text="Empleado")
        self.tree.heading("fecha", text="Fecha")
        self.tree.heading("total", text="Total")
        self.tree.heading("estado", text="Estado")

        self.tree.column("id", width=50, anchor=CENTER)
        self.tree.column("empleado", width=200)
        self.tree.column("fecha", width=170)
        self.tree.column("total", width=100, anchor=CENTER)
        self.tree.column("estado", width=100, anchor=CENTER)

        self.scroll = ttk.Scrollbar(self.frame1, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.scroll.set)

        self.scroll.pack(side=RIGHT, fill=Y)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)

        Button(self.ventana, text="Ver detalle", command=self.controlador.detalle_controller).pack(pady=15)

        self.controlador.consultar_controller()

    def agregar_producto(self, producto, cantidad):
        if self.accion == "modificar" and self.id_encontrado != self.id.get():
            messagebox.showwarning("Advertencia", "Busca primero una venta")
            return

        id_producto = producto[0]
        nombre = producto[1]
        precio = producto[2]
        stock = producto[3]

        if self.tree_productos.exists(str(id_producto)):
            datos = self.tree_productos.item(str(id_producto), "values")
            cantidad = cantidad + int(datos[3])

        if self.accion == "insertar" and cantidad > stock:
            messagebox.showwarning("Advertencia", "No hay suficientes existencias")
            return

        subtotal = precio * cantidad

        if self.tree_productos.exists(str(id_producto)):
            self.tree_productos.item(str(id_producto), values=(id_producto, nombre, precio, cantidad, subtotal))
        else:
            self.tree_productos.insert("", "end", iid=str(id_producto), values=(id_producto, nombre, precio, cantidad, subtotal))

        self._cantidad.delete(0, END)
        self.actualizar_total()

    def quitar_producto(self):
        seleccionado = self.tree_productos.selection()

        if seleccionado:
            self.tree_productos.delete(seleccionado[0])
            self.actualizar_total()
        else:
            messagebox.showwarning("Advertencia", "Selecciona un producto")

    def actualizar_total(self):
        total = Decimal("0.00")
        self.productos = []

        for row in self.tree_productos.get_children():
            datos = self.tree_productos.item(row, "values")

            id_producto = int(datos[0])
            cantidad = int(datos[3])
            subtotal = Decimal(datos[4])

            self.productos.append((id_producto, cantidad))

            total = total + subtotal

        self.total.config(text=f"Total: ${total:.2f}")

    def cambiar_id(self, event=None):
        self.id_encontrado = None

        if self.accion == "eliminar":
            self.btn_eliminar.config(state=DISABLED)
            self.resultado.config(text="")

        elif self.accion == "modificar":
            self.btn_modificar.config(state=DISABLED)

            for row in self.tree_productos.get_children():
                self.tree_productos.delete(row)

            self.actualizar_total()

    def encontrado(self, venta, detalle):
        self.id_encontrado = self.id.get()

        if self.accion == "eliminar":
            self.resultado.config(text=f"Empleado: {venta[1]}\nFecha: {venta[2]}\nTotal: ${venta[3]}\nEstado: {venta[4]}")
            self.btn_eliminar.config(state=NORMAL)

        elif self.accion == "modificar":
            for producto in detalle:
                precio = producto[2]

                for disponible in self.productos_disponibles:
                    if disponible[0] == producto[0]:
                        precio = disponible[2]
                        break

                subtotal = precio * producto[3]

                self.tree_productos.insert("", "end", iid=str(producto[0]), values=(producto[0], producto[1], precio, producto[3], subtotal))

            self.actualizar_total()
            self.btn_modificar.config(state=NORMAL)

    def detalle_view(self, detalle):
        ventana_detalle = Toplevel(self.ventana)
        ventana_detalle.title("Detalle de venta")
        ventana_detalle.geometry("650x350")

        Label(ventana_detalle, text="...::: DETALLE DE VENTA :::...").pack(pady=15)

        tabla = ttk.Treeview(ventana_detalle, columns=("id", "producto", "precio", "cantidad", "subtotal"), show="headings")

        tabla.heading("id", text="ID")
        tabla.heading("producto", text="Producto")
        tabla.heading("precio", text="Precio")
        tabla.heading("cantidad", text="Cantidad")
        tabla.heading("subtotal", text="Subtotal")

        tabla.column("id", width=50)
        tabla.column("producto", width=180)
        tabla.column("precio", width=100)
        tabla.column("cantidad", width=100)
        tabla.column("subtotal", width=100)

        tabla.pack(padx=10, pady=10, fill=BOTH, expand=True)

        for producto in detalle:
            tabla.insert("", "end", values=producto)

        Button(ventana_detalle, text="Cerrar", command=ventana_detalle.destroy).pack(pady=10)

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
            messagebox.showerror("Error", "No se pudo realizar la operacion. Verifica los productos y las existencias")
