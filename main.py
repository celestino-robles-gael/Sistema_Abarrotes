import tkinter as tk
from views import login_view

class App:
    def __init__(self, ventana):
        self.ventana = ventana
        vista = login_view.LoginView(self.ventana)


if __name__ == "__main__":

    ventana = tk.Tk()
    app = App(ventana)
    ventana.mainloop()
