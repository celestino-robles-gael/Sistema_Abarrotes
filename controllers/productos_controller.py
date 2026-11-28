from models import productos_model
from tkinter import messagebox
from decimal import Decimal, InvalidOperation


class ProductosController:
    def __init__(self, view):
        self.view = view

    def validar_campos(self):
        if self.view.empleado[3] != "admin":
            messagebox.showerror("Error", "No tienes permisos")
            return False

        if self.view._codigo.get().strip() == "" or self.view._nombre.get().strip() == "" or self.view._categoria.get().strip() == "":
            messagebox.showwarning("Advertencia", "Completa los campos obligatorios")
            return False

        try:
            precio = Decimal(self.view._precio.get())
            stock = int(self.view._stock.get())

            if not precio.is_finite():
                messagebox.showwarning("Advertencia", "Ingresa un precio valido")
                return False

            if precio < 0 or stock < 0:
                messagebox.showwarning("Advertencia", "El precio y el stock no pueden ser negativos")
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

    def consultar_controller(self):
        for row in self.view.tree.get_children():
            self.view.tree.delete(row)

        productos = productos_model.ProductosModel.consultar()

        if productos is None:
            messagebox.showerror("Error", "No fue posible consultar los productos")
            return

        for row in productos:
            self.view.tree.insert("", "end", values=row)

    def eliminar_controller(self):
        if self.view.empleado[3] != "admin":
            return

        id = self.view.id.get()

        if id != self.view.id_encontrado or not id.isdigit():
            messagebox.showwarning("Advertencia", "Busca primero un producto")
            return

        resp = self.view.confirmar_eliminacion()

        if resp:
            respuesta = productos_model.ProductosModel.eliminar(id)
            self.view.respuesta_sql(respuesta)

    def modificar_controller(self):
        if not self.validar_campos():
            return

        id = self.view.id.get()

        if id != self.view.id_encontrado or not id.isdigit():
            messagebox.showwarning("Advertencia", "Busca primero un producto")
            return

        producto = productos_model.ProductosModel(self.view._codigo.get().strip(), self.view._nombre.get().strip(), self.view._categoria.get().strip(), Decimal(self.view._precio.get()), int(self.view._stock.get()))

        respuesta = producto.actualizar(id)
        self.view.respuesta_sql(respuesta)
        del producto

    def buscar_controller(self):
        if self.view.empleado[3] != "admin":
            return

        self.view.cambiar_id()

        id = self.view.id.get()

        if not id.isdigit():
            messagebox.showwarning("Advertencia", "Ingresa un ID valido")
            return

        producto = productos_model.ProductosModel.buscar(id)

        if producto:
            self.view.encontrado(producto)
        else:
            messagebox.showwarning("Advertencia", "Producto no encontrado")
