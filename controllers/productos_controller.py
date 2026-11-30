from models import productos_model
from tkinter import messagebox
from decimal import Decimal, InvalidOperation

class ProductosController:
    def __init__(self, view):
        self.view = view

    def consultar_controller(self):
        productos = productos_model.ProductosModel.consultar()

        if productos is None:
            messagebox.showerror("Error", "No fue posible consultar los productos")
            return

        self.view.mostrar_productos(productos)

    def validar_campos(self):
        if self.view.empleado[3] != "admin":
            return False

        if self.view._codigo.get().strip() == "" or self.view._nombre.get().strip() == "" or self.view._categoria.get().strip() == "":
            messagebox.showwarning("Advertencia", "Completa todos los campos")
            return False

        try:
            precio = Decimal(self.view._precio.get())
            stock = int(self.view._stock.get())

            if not precio.is_finite() or precio < 0 or stock < 0:
                messagebox.showwarning("Advertencia", "Ingresa un precio y stock validos")
                return False

        except (ValueError, InvalidOperation):
            messagebox.showwarning("Advertencia", "Ingresa un precio y stock validos")
            return False

        return True

    def insertar_controller(self):
        if not self.validar_campos():
            return

        producto = productos_model.ProductosModel(self.view._codigo.get().strip(), self.view._nombre.get().strip(), self.view._categoria.get().strip(), Decimal(self.view._precio.get()), int(self.view._stock.get()))

        respuesta = producto.insertar()
        self.view.respuesta_sql(respuesta)
        del producto

    def modificar_controller(self):
        if not self.validar_campos():
            return

        producto = productos_model.ProductosModel(self.view._codigo.get().strip(), self.view._nombre.get().strip(), self.view._categoria.get().strip(), Decimal(self.view._precio.get()), int(self.view._stock.get()))

        respuesta = producto.actualizar(self.view.id_producto)
        self.view.respuesta_sql(respuesta)
        del producto

    def buscar_controller(self, id):
        if self.view.empleado[3] != "admin":
            return

        producto = productos_model.ProductosModel.buscar(id)

        if producto:
            self.view.modificar_view(producto)
        else:
            messagebox.showwarning("Advertencia", "Producto no encontrado")

    def eliminar_controller(self, id):
        if self.view.empleado[3] != "admin":
            return

        producto = productos_model.ProductosModel.buscar(id)

        if not producto:
            messagebox.showwarning("Advertencia", "Producto no encontrado")
            return

        respuesta = messagebox.askyesno("Eliminar producto", f"¿Deseas eliminar {producto[2]}?")

        if respuesta:
            resultado = productos_model.ProductosModel.eliminar(id)

            if resultado:
                messagebox.showinfo("Informacion", "Producto eliminado correctamente")
                self.consultar_controller()
            else:
                messagebox.showerror("Error", "No fue posible eliminar el producto")
