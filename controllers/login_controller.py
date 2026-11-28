from models import login_model

class LoginController:
    def __init__(self, view):
        self.view = view

    def iniciar_sesion_controller(self):
        usuario = self.view._usuario.get().strip()
        contrasena = self.view._contrasena.get()

        if usuario == "" or contrasena == "":
            self.view.campos_vacios()
            return

        login = login_model.LoginModel(usuario, contrasena)
        respuesta = login.iniciar_sesion()
        self.view.respuesta_sql(respuesta)
        del login
