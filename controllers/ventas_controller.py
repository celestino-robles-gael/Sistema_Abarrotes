
from models import ventas_model
from tkinter import messagebox


class VentasController:

    def __init__(self, view):
        self.view = view

    def cargar_productos(self):
        productos = ventas_model.VentasModel.consultar_productos()

        if productos is None:
            messagebox.showerror("Error", "No fue posible consultar los productos")
            return

        self.view.productos_disponibles = productos

        opciones = []

        for producto in productos:
            opciones.append(f"{producto[0]} - {producto[1]} - ${producto[2]}")

        self.view._producto["values"] = opciones

    def agregar_producto_controller(self):
        posicion = self.view._producto.current()

        if posicion == -1:
            messagebox.showwarning("Advertencia", "Selecciona un producto")
            return

        try:
            cantidad = int(self.view._cantidad.get())

            if cantidad <= 0:
                messagebox.showwarning("Advertencia", "Ingresa una cantidad mayor a cero")
                return

        except ValueError:
            messagebox.showwarning("Advertencia", "Ingresa una cantidad valida")
            return

        producto = self.view.productos_disponibles[posicion]

        self.view.agregar_producto(producto, cantidad)

    def insertar_controller(self):
        if not self.view.productos:
            messagebox.showwarning("Advertencia", "Agrega productos a la venta")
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

        for row in self.view.tree.get_children():
            self.view.tree.delete(row)

        for row in ventas:
            self.view.tree.insert("", "end", values=row)

    def buscar_controller(self):
        if self.view.empleado[3] != "admin":
            return

        self.view.cambiar_id()

        id = self.view.id.get()

        if not id.isdigit():
            messagebox.showwarning("Advertencia", "Ingresa un ID valido")
            return

        venta = ventas_model.VentasModel.buscar(id)

        if not venta:
            messagebox.showwarning("Advertencia", "Venta no encontrada")
            return

        if venta[4] == "cancelada":
            messagebox.showwarning("Advertencia", "La venta esta cancelada")
            return

        detalle = ventas_model.VentasModel.consultar_detalle(id)

        if detalle is None:
            messagebox.showerror("Error", "No fue posible consultar la venta")
            return

        self.view.encontrado(venta, detalle)

    def eliminar_controller(self):
        if self.view.empleado[3] != "admin":
            return

        id = self.view.id.get()

        if id != self.view.id_encontrado:
            messagebox.showwarning("Advertencia", "Busca primero una venta")
            return

        respuesta = messagebox.askyesno("Cancelar venta", "¿Estas seguro de cancelar esta venta?")

        if respuesta:
            resultado = ventas_model.VentasModel.eliminar(id)
            self.view.respuesta_sql(resultado)

    def modificar_controller(self):
        if self.view.empleado[3] != "admin":
            return

        id = self.view.id.get()

        if id != self.view.id_encontrado:
            messagebox.showwarning("Advertencia", "Busca primero una venta")
            return

        if not self.view.productos:
            messagebox.showwarning("Advertencia", "Agrega productos a la venta")
            return

        venta = ventas_model.VentasModel(self.view.empleado[0], self.view.productos)

        respuesta = venta.actualizar(id)
        self.view.respuesta_sql(respuesta)

        del venta

    def detalle_controller(self):
        seleccionado = self.view.tree.selection()

        if not seleccionado:
            messagebox.showwarning("Advertencia", "Selecciona una venta")
            return

        datos = self.view.tree.item(seleccionado[0], "values")

        detalle = ventas_model.VentasModel.consultar_detalle(datos[0])

        if detalle is not None:
            self.view.detalle_view(detalle)
        else:
            messagebox.showerror("Error", "No fue posible consultar el detalle")
