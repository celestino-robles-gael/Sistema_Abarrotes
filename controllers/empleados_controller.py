from models import empleados_model
from tkinter import messagebox

class EmpleadosController:
    def __init__(self, view):
        self.view = view

    def validar_campos(self, insertar):
        if self.view.empleado[3] != "admin":
            messagebox.showerror("Error", "No tienes permisos")
            return False

        if self.view._nombre.get().strip() == "" or self.view._apellido.get().strip() == "" or self.view._usuario.get().strip() == "":
            messagebox.showwarning("Advertencia", "Completa los campos obligatorios")
            return False

        if insertar and self.view._contrasena.get() == "":
            messagebox.showwarning("Advertencia", "Ingresa una contraseña")
            return False

        if self.view._rol.get() not in ("admin", "usuario"):
            messagebox.showwarning("Advertencia", "Selecciona un rol")
            return False
        return True

    def insertar_controller(self):
        if not self.validar_campos(True):
            return
        empleado = empleados_model.EmpleadosModel(self.view._nombre.get().strip(), self.view._apellido.get().strip(), self.view._telefono.get(), self.view._usuario.get().strip(), self.view._contrasena.get(), self.view._rol.get())

        respuesta = empleado.insertar()
        self.view.respuesta_sql(respuesta)
        del empleado

    def consultar_controller(self):
        if self.view.empleado[3] != "admin":
            return

        for row in self.view.tree.get_children():
            self.view.tree.delete(row)
        empleados = empleados_model.EmpleadosModel.consultar()

        if empleados is None:
            messagebox.showerror("Error", "No fue posible consultar los empleados")
            return

        for row in empleados:
            self.view.tree.insert("", "end", values=row)

    def eliminar_controller(self):
        if self.view.empleado[3] != "admin":
            return

        id = self.view.id.get()

        if not id.isdigit():
            messagebox.showwarning("Advertencia", "Selecciona un empleado")
            return

        if int(id) == self.view.empleado[0]:
            messagebox.showwarning("Advertencia", "No puedes eliminar tu propia cuenta")
            return

        resp = self.view.confirmar_eliminacion()

        if resp:
            respuesta = empleados_model.EmpleadosModel.eliminar(id)
            self.view.respuesta_sql(respuesta)

    def modificar_controller(self):
        if not self.validar_campos(False):
            return

        id = self.view.id.get()

        if not id.isdigit():
            messagebox.showwarning("Advertencia", "Selecciona un empleado")
            return

        if int(id) == self.view.empleado[0] and self.view._rol.get() != "admin":
            messagebox.showwarning("Advertencia", "No puedes cambiar tu propio rol")
            return

        empleado = empleados_model.EmpleadosModel(self.view._nombre.get().strip(), self.view._apellido.get().strip(), self.view._telefono.get(), self.view._usuario.get().strip(), self.view._contrasena.get(), self.view._rol.get())

        respuesta = empleado.actualizar(id)
        self.view.respuesta_sql(respuesta)
        del empleado

    def buscar_controller(self):
        if self.view.empleado[3] != "admin":
            return

        id = self.view.id.get()
        if not id.isdigit():
            messagebox.showwarning("Advertencia", "Ingresa un ID valido")
            return

        empleado = empleados_model.EmpleadosModel.buscar(id)
        if empleado:
            self.view.encontrado(empleado)
        else:
            messagebox.showwarning("Advertencia", "Empleado no encontrado")
