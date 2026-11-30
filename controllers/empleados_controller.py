from models import empleados_model
from tkinter import messagebox
import re


class EmpleadosController:
    def __init__(self, view):
        self.view = view

    def validar_campos(self, insertar):
        if self.view.empleado[3] != "admin":
            messagebox.showerror("Error", "No tienes permisos")
            return False

        nombre = self.view._nombre.get().strip()
        apellido = self.view._apellido.get().strip()
        telefono = self.view._telefono.get().strip()
        usuario = self.view._usuario.get().strip()
        contrasena = self.view._contrasena.get()
        rol = self.view._rol.get()

        if not nombre or not apellido or not telefono or not usuario:
            messagebox.showwarning("Advertencia", "Completa todos los campos obligatorios", parent=self.view.formulario)
            return False

        if not re.fullmatch(r"[A-Za-zÁÉÍÓÚáéíóúÑñÜü ]{1,40}", nombre):
            messagebox.showwarning("Advertencia", "El nombre solo debe contener letras y máximo 40 caracteres", parent=self.view.formulario)
            self.view._nombre.focus_set()
            return False

        if not re.fullmatch(r"[A-Za-zÁÉÍÓÚáéíóúÑñÜü ]{1,40}", apellido):
            messagebox.showwarning("Advertencia", "El apellido solo debe contener letras y máximo 40 caracteres", parent=self.view.formulario)
            self.view._apellido.focus_set()
            return False

        if not re.fullmatch(r"[0-9]{10}", telefono):
            messagebox.showwarning("Advertencia", "El teléfono debe contener exactamente 10 números", parent=self.view.formulario)
            self.view._telefono.focus_set()
            return False

        if not re.fullmatch(r"[A-Za-z0-9_]{1,25}", usuario):
            messagebox.showwarning("Advertencia", "El usuario solo puede contener letras, números y guion bajo. Máximo 25 caracteres", parent=self.view.formulario)
            self.view._usuario.focus_set()
            return False

        if insertar and not contrasena.strip():
            messagebox.showwarning("Advertencia", "Ingresa una contraseña", parent=self.view.formulario)
            self.view._contrasena.focus_set()
            return False

        if contrasena and not contrasena.strip():
            messagebox.showwarning("Advertencia", "La contraseña no puede contener únicamente espacios", parent=self.view.formulario)
            self.view._contrasena.focus_set()
            return False

        if rol not in ("admin", "usuario"):
            messagebox.showwarning("Advertencia", "Selecciona un rol válido", parent=self.view.formulario)
            return False

        return True

    def insertar_controller(self):
        if not self.validar_campos(True):
            return

        empleado = empleados_model.EmpleadosModel(
            self.view._nombre.get().strip(),
            self.view._apellido.get().strip(),
            self.view._telefono.get().strip(),
            self.view._usuario.get().strip(),
            self.view._contrasena.get(),
            self.view._rol.get()
        )

        respuesta = empleado.insertar()
        self.view.respuesta_sql(respuesta)
        del empleado

    def consultar_controller(self):
        if self.view.empleado[3] != "admin":
            return

        empleados = empleados_model.EmpleadosModel.consultar()

        if empleados is None:
            messagebox.showerror("Error", "No fue posible consultar los empleados")
            return

        self.view.mostrar_empleados(empleados)

    def eliminar_controller(self, id):
        if self.view.empleado[3] != "admin":
            return

        if int(id) == int(self.view.empleado[0]):
            messagebox.showwarning("Advertencia", "No puedes eliminar tu propia cuenta")
            return

        empleado = empleados_model.EmpleadosModel.buscar(id)

        if not empleado:
            messagebox.showwarning("Advertencia", "Empleado no encontrado")
            return

        respuesta = messagebox.askyesno("Eliminar empleado", f"¿Deseas eliminar a {empleado[1]} {empleado[2]}?")

        if respuesta:
            resultado = empleados_model.EmpleadosModel.eliminar(id)
            self.view.respuesta_sql(resultado)

    def modificar_controller(self):
        if not self.validar_campos(False):
            return

        id = self.view.id_empleado

        if id is None:
            messagebox.showwarning("Advertencia", "Selecciona un empleado")
            return

        if int(id) == int(self.view.empleado[0]) and self.view._rol.get() != "admin":
            messagebox.showwarning("Advertencia", "No puedes cambiar tu propio rol", parent=self.view.formulario)
            return

        empleado = empleados_model.EmpleadosModel(
            self.view._nombre.get().strip(),
            self.view._apellido.get().strip(),
            self.view._telefono.get().strip(),
            self.view._usuario.get().strip(),
            self.view._contrasena.get(),
            self.view._rol.get()
        )

        respuesta = empleado.actualizar(id)
        self.view.respuesta_sql(respuesta)
        del empleado

    def buscar_controller(self, id):
        if self.view.empleado[3] != "admin":
            return

        empleado = empleados_model.EmpleadosModel.buscar(id)

        if empleado:
            self.view.modificar_view(empleado)
        else:
            messagebox.showwarning("Advertencia", "Empleado no encontrado")