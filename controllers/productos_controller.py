from models import productos_model
from tkinter import messagebox
from decimal import Decimal, InvalidOperation
import re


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

        codigo = self.view._codigo.get().strip()
        nombre = self.view._nombre.get().strip()
        categoria = self.view._categoria.get().strip()
        precio_texto = self.view._precio.get().strip()
        stock_texto = self.view._stock.get().strip()

        if not codigo or not nombre or not categoria or not precio_texto or not stock_texto:
            messagebox.showwarning(
                "Advertencia",
                "Completa todos los campos",
                parent=self.view.formulario
            )
            return False

        if not re.fullmatch(r"[A-Za-z0-9]{1,50}", codigo):
            messagebox.showwarning(
                "Advertencia",
                "El código debe contener letras y números. Máximo 50 caracteres",
                parent=self.view.formulario
            )
            self.view._codigo.focus_set()
            return False

        if len(nombre) > 60 or not any(c.isalnum() for c in nombre):
            messagebox.showwarning(
                "Advertencia",
                "Ingresa un nombre válido de máximo 60 caracteres",
                parent=self.view.formulario
            )
            self.view._nombre.focus_set()
            return False

        if categoria not in self.view.categorias[1:] or len(categoria) > 30:
            messagebox.showwarning(
                "Advertencia",
                "Selecciona una categoría válida",
                parent=self.view.formulario
            )
            self.view._categoria.focus_set()
            return False

        if not re.fullmatch(r"[0-9]{1,3}(\.[0-9]{1,2})?", precio_texto):
            messagebox.showwarning(
                "Advertencia",
                "Ingresa un precio válido con máximo dos decimales",
                parent=self.view.formulario
            )
            self.view._precio.focus_set()
            return False

        try:
            precio = Decimal(precio_texto)

            if not precio.is_finite() or precio <= 0 or precio > Decimal("999.99"):
                messagebox.showwarning(
                    "Advertencia",
                    "El precio debe estar entre $0.01 y $999.99",
                    parent=self.view.formulario
                )
                self.view._precio.focus_set()
                return False

        except InvalidOperation:
            messagebox.showwarning(
                "Advertencia",
                "Ingresa un precio válido",
                parent=self.view.formulario
            )
            return False

        if not re.fullmatch(r"[0-9]{1,5}", stock_texto):
            messagebox.showwarning(
                "Advertencia",
                "Las existencias deben ser números enteros",
                parent=self.view.formulario
            )
            self.view._stock.focus_set()
            return False

        stock = int(stock_texto)

        if stock < 0 or stock > 65535:
            messagebox.showwarning(
                "Advertencia",
                "Las existencias deben estar entre 0 y 65535",
                parent=self.view.formulario
            )
            self.view._stock.focus_set()
            return False

        return True

    def insertar_controller(self):
        if not self.validar_campos():
            return

        producto = productos_model.ProductosModel(
            self.view._codigo.get().strip(),
            self.view._nombre.get().strip(),
            self.view._categoria.get().strip(),
            Decimal(self.view._precio.get().strip()),
            int(self.view._stock.get().strip())
        )

        respuesta = producto.insertar()
        self.view.respuesta_sql(respuesta)
        del producto

    def modificar_controller(self):
        if not self.validar_campos():
            return

        if self.view.id_producto is None:
            messagebox.showwarning(
                "Advertencia",
                "Selecciona un producto",
                parent=self.view.formulario
            )
            return

        producto = productos_model.ProductosModel(
            self.view._codigo.get().strip(),
            self.view._nombre.get().strip(),
            self.view._categoria.get().strip(),
            Decimal(self.view._precio.get().strip()),
            int(self.view._stock.get().strip())
        )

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

        respuesta = messagebox.askyesno(
            "Eliminar producto",
            f"¿Deseas eliminar {producto[2]}?"
        )

        if respuesta:
            resultado = productos_model.ProductosModel.eliminar(id)

            if resultado:
                messagebox.showinfo("Información", "Producto eliminado correctamente")
                self.consultar_controller()
            else:
                messagebox.showerror("Error", "No fue posible eliminar el producto")