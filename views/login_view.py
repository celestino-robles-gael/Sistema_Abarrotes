from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk
from controllers.login_controller import LoginController


class LoginView:

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("EL BARATERO - Inicio de sesion")
        self.ventana.geometry("1280x720")
        self.ventana.resizable(0, 0)
        self.ventana.config(bg="#EEEEEE")

        self.controlador = LoginController(self)
        self.empleado = None

        self.iniciar_sesion_view()

    def borrarPantalla(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

    def rounded_rect(self, canvas, x1, y1, x2, y2, r, color):
        puntos = [
            x1+r, y1, x2-r, y1,
            x2, y1, x2, y1+r,
            x2, y2-r, x2, y2,
            x2-r, y2, x1+r, y2,
            x1, y2, x1, y2-r,
            x1, y1+r, x1, y1
        ]

        return canvas.create_polygon(puntos, smooth=True, fill=color, outline="")

    def iniciar_sesion_view(self):
        self.borrarPantalla()

        # Canvas centrado
        self.canvas_principal = Canvas(self.ventana, width=360, height=520, bg="#EEEEEE", highlightthickness=0)
        self.canvas_principal.place(relx=0.5, rely=0.5, anchor=CENTER)

        # Contenedor blanco
        self.rounded_rect(self.canvas_principal, 0, 0, 360, 520, 30, "white")

        # Logotipo
        imagen = Image.open("assets/LOGO_BARATERO.png")
        imagen.thumbnail((250, 160), Image.Resampling.LANCZOS)
        self.logo = ImageTk.PhotoImage(imagen)
        self.canvas_principal.create_image(180, 105, image=self.logo)

        # Titulo
        self.canvas_principal.create_text(180, 220, text="INICIO DE SESIÓN", font=("Arial", 18, "bold"), fill="#161616")

        # Usuario
        self.canvas_principal.create_text(95, 285, text="USUARIO:", font=("Arial", 10), fill="#161616", anchor=W)
        self.rounded_rect(self.canvas_principal, 90, 300, 270, 340, 18, "#EDEDED")

        self._usuario = Entry(self.canvas_principal, font=("Arial", 11), bd=0, bg="#EDEDED", fg="#161616", relief=FLAT)
        self.canvas_principal.create_window(180, 320, window=self._usuario, width=150, height=24)

        # Contraseña
        self.canvas_principal.create_text(95, 370, text="CONTRASEÑA:", font=("Arial", 10), fill="#161616", anchor=W)
        self.rounded_rect(self.canvas_principal, 90, 385, 270, 425, 18, "#EDEDED")

        self._contrasena = Entry(self.canvas_principal, font=("Arial", 11), bd=0, bg="#EDEDED", fg="#161616", relief=FLAT, show="*")
        self.canvas_principal.create_window(180, 405, window=self._contrasena, width=150, height=24)

        # Boton de inicio de sesion
        boton = self.rounded_rect(self.canvas_principal, 90, 455, 270, 495, 18, "#414184")
        texto = self.canvas_principal.create_text(180, 475, text="INICIAR SESIÓN", font=("Arial", 11, "bold"), fill="white")

        self.canvas_principal.tag_bind(boton, "<Button-1>", lambda e: self.controlador.iniciar_sesion_controller())
        self.canvas_principal.tag_bind(texto, "<Button-1>", lambda e: self.controlador.iniciar_sesion_controller())

        self._usuario.focus()

    def campos_vacios(self):
        messagebox.showwarning("Advertencia", "Todos los campos son obligatorios")

    def respuesta_sql(self, respuesta):
        if respuesta:
            self.empleado = respuesta

            from views.menu_view import MenuView
            MenuView(self.ventana, self.empleado)

        elif respuesta is False:
            messagebox.showerror("Error", "No fue posible consultar la base de datos")

        else:
            self.empleado = None
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")
            self._contrasena.delete(0, END)
            self._contrasena.focus()
            