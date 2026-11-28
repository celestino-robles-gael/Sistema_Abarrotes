from tkinter import *
from tkinter import messagebox
from controllers.login_controller import LoginController
from views.menu_view import MenuView


class LoginView:

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Sistema de Abarrotes")
        self.ventana.geometry("400x300")
        self.ventana.resizable(0, 0)

        self.controlador = LoginController(self)
        self.empleado = None

        self.iniciar_sesion_view()

    def borrarPantalla(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

    def iniciar_sesion_view(self):
        self.borrarPantalla()

        Label(self.ventana, text="...::: INICIO DE SESION :::...").pack(pady=20)
        self.frame1 = Frame(self.ventana)
        self.frame1.pack(pady=10)

        Label(self.frame1, text="Usuario").grid(row=0, column=0, pady=5, padx=5)
        self._usuario = Entry(self.frame1)
        self._usuario.grid(row=0, column=1, pady=5, padx=5)
        self._usuario.focus()

        Label(self.frame1, text="Contraseña").grid(row=1, column=0, pady=5, padx=5)
        self._contrasena = Entry(self.frame1, show="*")
        self._contrasena.grid(row=1, column=1, pady=5, padx=5)

        Button(self.frame1, text="Ingresar", width=10, command=self.controlador.iniciar_sesion_controller).grid(row=2, column=0, pady=15, padx=5)
        Button(self.frame1,text="Salir",width=10,command=self.ventana.destroy).grid(row=2, column=1, pady=15, padx=5)

    def campos_vacios(self):
        messagebox.showwarning("Advertencia", "Todos los campos son obligatorios")


    def respuesta_sql(self, respuesta):
        if respuesta:
            self.empleado = respuesta
            messagebox.showinfo("Inicio de sesion", f"Bienvenido {respuesta[1]} {respuesta[2]}")
            MenuView(self.ventana, self.empleado)
        elif respuesta is False:
            messagebox.showerror("Error", "No fue posible consultar la base de datos")
        else:
            self.empleado = None
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")
            self._contrasena.delete(0, END)
            self._contrasena.focus()
