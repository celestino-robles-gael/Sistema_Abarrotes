
from models import ventas_model
from tkinter import messagebox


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

        try:
            cantidad = int(self.view._cantidad.get())

            if cantidad <= 0:
                messagebox.showwarning("Advertencia", "Ingresa una cantidad mayor a cero", parent=self.view.formulario)
                return

        except ValueError:
            messagebox.showwarning("Advertencia", "Ingresa una cantidad válida", parent=self.view.formulario)
            return

        self.view.agregar_producto(producto, cantidad)

    def insertar_controller(self):
        if not self.view.productos:
            messagebox.showwarning("Advertencia", "Agrega productos a la venta", parent=self.view.formulario)
            return

        venta = ventas_model.VentasModel(self.view.empleado[0], self.view.productos)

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

        respuesta = messagebox.askyesno("Cancelar venta", f"¿Deseas cancelar la venta #{id}?\nLos productos regresarán al inventario.")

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

        if not self.view.productos:
            messagebox.showwarning("Advertencia", "Agrega productos a la venta", parent=self.view.formulario)
            return

        venta = ventas_model.VentasModel(self.view.empleado[0], self.view.productos)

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
