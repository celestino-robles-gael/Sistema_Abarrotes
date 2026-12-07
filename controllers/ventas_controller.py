from models import ventas_model
from tkinter import messagebox
from decimal import Decimal
import re


class VentasController:

    def __init__(self, view):
        self.view = view

    def cargar_productos(self):
        productos = ventas_model.VentasModel.consultar_productos()

        if productos is None:
            messagebox.showerror("Error", "No fue posible consultar los productos", parent=self.view.formulario)
            return False

        self.view.productos_disponibles = productos
        return True

    def agregar_producto_controller(self):
        producto = self.view.producto_seleccionado

        if producto is None:
            messagebox.showwarning("Advertencia", "Selecciona un producto", parent=self.view.formulario)
            return

        cantidad_texto = self.view._cantidad.get().strip()

        if not re.fullmatch(r"[0-9]{1,5}", cantidad_texto):
            messagebox.showwarning("Advertencia", "Ingresa una cantidad entera válida", parent=self.view.formulario)
            self.view._cantidad.focus_set()
            return

        cantidad = int(cantidad_texto)

        if cantidad <= 0 or cantidad > 65535:
            messagebox.showwarning("Advertencia", "La cantidad debe estar entre 1 y 65535", parent=self.view.formulario)
            self.view._cantidad.focus_set()
            return

        self.view.agregar_producto(producto, cantidad)

    def validar_venta(self):
        if not self.view.productos:
            messagebox.showwarning("Advertencia", "Agrega productos a la venta", parent=self.view.formulario)
            return False

        total = Decimal("0.00")

        for fila in self.view.tree_productos.get_children():
            datos = self.view.tree_productos.item(fila, "values")
            cantidad = int(datos[3])
            subtotal = Decimal(datos[4])

            if cantidad <= 0 or cantidad > 65535:
                messagebox.showwarning("Advertencia", "Existe una cantidad incorrecta", parent=self.view.formulario)
                return False

            if not subtotal.is_finite() or subtotal <= 0 or subtotal > Decimal("99999.99"):
                messagebox.showwarning("Advertencia", "Existe un subtotal incorrecto", parent=self.view.formulario)
                return False

            total += subtotal

        if total <= 0 or total > Decimal("99999.99"):
            messagebox.showwarning("Advertencia", "El total debe estar entre $0.01 y $99,999.99", parent=self.view.formulario)
            return False

        return True

    def insertar_controller(self):
        if not self.validar_venta():
            return

        venta = ventas_model.VentasModel(
            self.view.empleado[0],
            self.view.productos
        )

        respuesta = venta.insertar()
        self.view.respuesta_sql(respuesta)

        del venta

    def consultar_controller(self):
        ventas = ventas_model.VentasModel.consultar()

        if ventas is None:
            messagebox.showerror("Error", "No fue posible consultar las ventas")
            return

        self.view.mostrar_ventas(ventas)

    def buscar_controller(self, id):
        if self.view.empleado[3] != "admin":
            return

        venta = ventas_model.VentasModel.buscar(id)

        if not venta:
            messagebox.showwarning("Advertencia", "Venta no encontrada")
            return

        if venta[4] != "activa":
            messagebox.showwarning("Advertencia", "La venta está cancelada")
            return

        detalle = ventas_model.VentasModel.consultar_detalle(id)

        if detalle is None:
            messagebox.showerror("Error", "No fue posible consultar la venta")
            return

        self.view.modificar_view(venta, detalle)

    def eliminar_controller(self, id):
        if self.view.empleado[3] != "admin":
            return

        venta = ventas_model.VentasModel.buscar(id)

        if not venta:
            messagebox.showwarning("Advertencia", "Venta no encontrada")
            return

        if venta[4] != "activa":
            messagebox.showwarning("Advertencia", "La venta ya está cancelada")
            return

        respuesta = messagebox.askyesno(
            "Cancelar venta",
            f"¿Deseas cancelar la venta #{id}?\nLos productos regresarán al inventario."
        )

        if respuesta:
            resultado = ventas_model.VentasModel.eliminar(id)
            self.view.respuesta_sql(resultado)

    def modificar_controller(self):
        if self.view.empleado[3] != "admin":
            return

        id = self.view.id_venta

        if id is None:
            messagebox.showwarning("Advertencia", "Selecciona una venta")
            return

        if not self.validar_venta():
            return

        venta = ventas_model.VentasModel(
            self.view.empleado[0],
            self.view.productos
        )

        respuesta = venta.actualizar(id)
        self.view.respuesta_sql(respuesta)

        del venta

    def detalle_controller(self, id):
        venta = ventas_model.VentasModel.buscar(id)

        if not venta:
            messagebox.showwarning("Advertencia", "Venta no encontrada")
            return

        detalle = ventas_model.VentasModel.consultar_detalle(id)

        if detalle is not None:
            self.view.detalle_view(venta, detalle)
        else:
            messagebox.showerror("Error", "No fue posible consultar el detalle")