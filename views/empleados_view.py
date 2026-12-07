from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from controllers.empleados_controller import EmpleadosController
import re


class EmpleadosView:
    def __init__(self, ventana, empleado):
        self.ventana = ventana
        self.empleado = empleado
        self.controlador = EmpleadosController(self)
        self.empleados = []
        self.roles = ["Todos", "Administrador", "Usuario"]
        self.id_empleado = None
        self.formulario = None
        self.lista_filtro = None
        self.color = "#414184"

        self.cargar_iconos()

    def cargar_iconos(self):
        self.icono_agregar = ImageTk.PhotoImage(Image.open("assets/agregar.png").resize((22, 22), Image.Resampling.LANCZOS))
        self.icono_buscar = ImageTk.PhotoImage(Image.open("assets/buscar.png").resize((22, 22), Image.Resampling.LANCZOS))
        self.icono_actualizar = ImageTk.PhotoImage(Image.open("assets/actualizar.png").resize((20, 20), Image.Resampling.LANCZOS))
        self.icono_eliminar = ImageTk.PhotoImage(Image.open("assets/eliminar.png").resize((20, 20), Image.Resampling.LANCZOS))
        self.icono_filtrar = ImageTk.PhotoImage(Image.open("assets/filtrar.png").resize((22, 22), Image.Resampling.LANCZOS))

    def borrarPantalla(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

    def rounded_rect(self, canvas, x1, y1, x2, y2, r, color, tag=""):
        puntos = [
            x1+r, y1, x2-r, y1,
            x2, y1, x2, y1+r,
            x2, y2-r, x2, y2,
            x2-r, y2, x1+r, y2,
            x1, y2, x1, y2-r,
            x1, y1+r, x1, y1
        ]

        return canvas.create_polygon(puntos, smooth=True, fill=color, outline="", tags=tag)

    def consultar_view(self):
        if self.empleado[3] != "admin":
            return

        self.borrarPantalla()

        self.contenedor = Frame(self.ventana, bg="white")
        self.contenedor.pack(fill=BOTH, expand=True, padx=30, pady=25)

        Label(self.contenedor, text="EMPLEADOS", font=("Arial", 28, "bold"), bg="white", fg="#161616").pack(anchor=W)

        # Barra de herramientas
        self.barra = Frame(self.contenedor, bg="white")
        self.barra.pack(fill=X, pady=22)
        self.barra.columnconfigure(0, weight=1)

        # Buscador
        self.canvas_buscador = Canvas(self.barra, width=100, height=48, bg="white", highlightthickness=0)
        self.canvas_buscador.grid(row=0, column=0, sticky="ew", padx=(0, 15))

        self._buscar = Entry(self.canvas_buscador, font=("Arial", 12), bg="#EEEEEE", relief=FLAT, bd=0)
        self._buscar.bind("<KeyRelease>", self.filtrar_empleados)

        self.entrada_buscar = self.canvas_buscador.create_window(50, 24, window=self._buscar, anchor=W, width=50, height=26)
        self.canvas_buscador.bind("<Configure>", self.ajustar_buscador)

        # Filtro personalizado
        self.rol_seleccionado = StringVar(value="Todos")

        self.canvas_filtro = Canvas(self.barra, width=200, height=48, bg="white", highlightthickness=0, cursor="hand2")
        self.canvas_filtro.grid(row=0, column=1, padx=(0, 15))

        self.rounded_rect(self.canvas_filtro, 2, 2, 198, 46, 20, "#EEEEEE")
        self.canvas_filtro.create_image(26, 24, image=self.icono_filtrar)

        self.texto_filtro = self.canvas_filtro.create_text(102, 24, text="Todos", font=("Arial", 11), fill="#161616", width=125)

        self.canvas_filtro.create_line(170, 21, 176, 27, 182, 21, fill=self.color, width=2)
        self.canvas_filtro.bind("<Button-1>", self.abrir_filtro)

        # Boton agregar
        self.canvas_agregar = Canvas(self.barra, width=155, height=48, bg="white", highlightthickness=0, cursor="hand2")
        self.canvas_agregar.grid(row=0, column=2)

        self.rounded_rect(self.canvas_agregar, 2, 2, 153, 46, 20, self.color)
        self.canvas_agregar.create_image(32, 24, image=self.icono_agregar)
        self.canvas_agregar.create_text(94, 24, text="Agregar", font=("Arial", 12, "bold"), fill="white")

        self.canvas_agregar.bind("<Button-1>", lambda e: self.insertar_view())

        # Contenedor redondeado de la tabla
        self.canvas_tabla_externa = Canvas(self.contenedor, bg="white", highlightthickness=0)
        self.canvas_tabla_externa.pack(fill=BOTH, expand=True)

        self.marco_tabla = Frame(self.canvas_tabla_externa, bg="#F7F7F7")
        self.ventana_marco = self.canvas_tabla_externa.create_window(12, 12, window=self.marco_tabla, anchor=NW)

        self.canvas_tabla_externa.bind("<Configure>", self.ajustar_marco_externo)

        # Columnas
        self.columnas = ["ID", "Nombre", "Apellido", "Teléfono", "Usuario", "Rol", "Acciones"]
        self.anchos = [5, 17, 17, 15, 14, 14, 12]

        # Encabezados
        self.encabezados = Frame(self.marco_tabla, bg=self.color)
        self.encabezados.pack(fill=X, padx=12, pady=(12, 0))

        for i in range(len(self.columnas)):
            self.encabezados.columnconfigure(i, weight=self.anchos[i], uniform="columnas")

            Label(
                self.encabezados,
                text=self.columnas[i],
                width=1,
                font=("Arial", 10, "bold"),
                bg=self.color,
                fg="white"
            ).grid(row=0, column=i, sticky="nsew", ipady=14)

        # Tabla de registros
        self.tabla = Frame(self.marco_tabla, bg="#F7F7F7")
        self.tabla.pack(fill=BOTH, expand=True, padx=12, pady=(0, 12))

        self.scroll = ttk.Scrollbar(self.tabla, orient=VERTICAL)
        self.scroll.pack(side=RIGHT, fill=Y)

        self.canvas_tabla = Canvas(self.tabla, bg="#F7F7F7", highlightthickness=0)
        self.canvas_tabla.pack(side=LEFT, fill=BOTH, expand=True)

        self.scroll.config(command=self.canvas_tabla.yview)
        self.canvas_tabla.config(yscrollcommand=self.scroll.set)

        self.registros = Frame(self.canvas_tabla, bg="#F7F7F7")
        self.ventana_tabla = self.canvas_tabla.create_window(0, 0, window=self.registros, anchor=NW)

        self.registros.bind("<Configure>", self.actualizar_scroll)
        self.canvas_tabla.bind("<Configure>", self.ajustar_tabla)

        for i in range(len(self.columnas)):
            self.registros.columnconfigure(i, weight=self.anchos[i], uniform="columnas")

        # Cantidad de empleados
        self.lbl_cantidad = Label(self.contenedor, text="", font=("Arial", 10), bg="white", fg="#777777")
        self.lbl_cantidad.pack(anchor=W, pady=10)

        self.controlador.consultar_controller()

    def ajustar_buscador(self, event):
        self.canvas_buscador.delete("fondo")
        self.canvas_buscador.delete("lupa")

        self.rounded_rect(self.canvas_buscador, 2, 2, event.width-2, 46, 20, "#EEEEEE", "fondo")

        self.canvas_buscador.tag_lower("fondo")
        self.canvas_buscador.create_image(26, 24, image=self.icono_buscar, tags="lupa")

        self.canvas_buscador.itemconfig(self.entrada_buscar, width=max(1, event.width-65))

    def ajustar_marco_externo(self, event):
        self.canvas_tabla_externa.delete("fondo")

        self.rounded_rect(self.canvas_tabla_externa, 1, 1, event.width-1, event.height-1, 22, "#F7F7F7", "fondo")

        self.canvas_tabla_externa.tag_lower("fondo")

        self.canvas_tabla_externa.itemconfig(self.ventana_marco, width=max(1, event.width-24), height=max(1, event.height-24))

    def actualizar_scroll(self, event):
        self.canvas_tabla.config(scrollregion=self.canvas_tabla.bbox("all"))

    def ajustar_tabla(self, event):
        self.canvas_tabla.itemconfig(self.ventana_tabla, width=event.width)
        self.encabezados.pack_configure(padx=(12, 12+self.scroll.winfo_width()))

    # Filtro por rol
    def abrir_filtro(self, event=None):
        if self.lista_filtro is not None and self.lista_filtro.winfo_exists():
            self.cerrar_filtro()
            return

        self.lista_filtro = Frame(self.contenedor, bg="#EEEEEE")

        x = self.canvas_filtro.winfo_rootx() - self.contenedor.winfo_rootx()
        y = self.canvas_filtro.winfo_rooty() - self.contenedor.winfo_rooty() + 48

        self.lista_filtro.place(x=x, y=y, width=200, height=100)
        self.lista_filtro.lift()

        lista = Listbox(
            self.lista_filtro,
            font=("Arial", 12),
            bg="#EEEEEE",
            fg="#161616",
            selectbackground=self.color,
            selectforeground="white",
            relief=FLAT,
            bd=0,
            highlightthickness=0,
            activestyle="none"
        )

        lista.pack(fill=BOTH, expand=True, padx=5, pady=5)

        for rol in self.roles:
            lista.insert(END, rol)

        lista.bind("<<ListboxSelect>>", self.elegir_filtro)
        lista.bind("<Escape>", self.cerrar_filtro)

        lista.focus_set()

    def cerrar_filtro(self, event=None):
        if self.lista_filtro is not None and self.lista_filtro.winfo_exists():
            self.lista_filtro.destroy()

        self.lista_filtro = None

    def elegir_filtro(self, event):
        lista = event.widget

        if lista.curselection():
            rol = lista.get(lista.curselection()[0])
            self.seleccionar_rol(rol)

    def seleccionar_rol(self, rol):
        self.rol_seleccionado.set(rol)
        self.canvas_filtro.itemconfig(self.texto_filtro, text=rol)

        self.cerrar_filtro()
        self.filtrar_empleados()

    def mostrar_empleados(self, empleados):
        self.empleados = empleados
        self.filtrar_empleados()

    def filtrar_empleados(self, event=None):
        buscar = self._buscar.get().strip().lower()
        rol = self.rol_seleccionado.get()

        resultados = []

        for empleado in self.empleados:

            if rol == "Administrador" and empleado[5] != "admin":
                continue

            if rol == "Usuario" and empleado[5] != "usuario":
                continue

            nombre = f"{empleado[1]} {empleado[2]}".lower()

            if buscar in str(empleado[0]) or buscar in nombre or buscar in str(empleado[4]).lower() or buscar in str(empleado[3] or ""):
                resultados.append(empleado)

        self.mostrar_tabla(resultados)

    def mostrar_tabla(self, empleados):
        for widget in self.registros.winfo_children():
            widget.destroy()

        fila = 0

        for empleado in empleados:

            if fila % 2 == 0:
                fondo = "#EFEFEF"
            else:
                fondo = "white"

            if empleado[5] == "admin":
                rol = "Administrador"
            else:
                rol = "Usuario"

            datos = [
                empleado[0],
                empleado[1],
                empleado[2],
                empleado[3] or "",
                empleado[4],
                rol
            ]

            for i in range(len(datos)):
                Label(
                    self.registros,
                    text=datos[i],
                    width=1,
                    font=("Arial", 10),
                    bg=fondo,
                    fg="#161616"
                ).grid(row=fila, column=i, sticky="nsew", ipady=13)

            # Acciones
            acciones = Frame(self.registros, bg=fondo)
            acciones.grid(row=fila, column=6, sticky="nsew")

            botones = Frame(acciones, bg=fondo)
            botones.place(relx=0.5, rely=0.5, anchor=CENTER)

            Button(
                botones,
                image=self.icono_actualizar,
                bg=fondo,
                activebackground=fondo,
                relief=FLAT,
                cursor="hand2",
                command=lambda id=empleado[0]: self.controlador.buscar_controller(id)
            ).pack(side=LEFT, padx=5)

            if int(empleado[0]) != int(self.empleado[0]):
                Button(
                    botones,
                    image=self.icono_eliminar,
                    bg=fondo,
                    activebackground=fondo,
                    relief=FLAT,
                    cursor="hand2",
                    command=lambda id=empleado[0]: self.controlador.eliminar_controller(id)
                ).pack(side=LEFT, padx=5)

            else:
                Button(
                    botones,
                    image=self.icono_eliminar,
                    bg=fondo,
                    relief=FLAT,
                    state=DISABLED
                ).pack(side=LEFT, padx=5)

            fila = fila + 1

        if len(empleados) == 0:
            Label(
                self.registros,
                text="No se encontraron empleados",
                font=("Arial", 12),
                bg="#F7F7F7",
                fg="#777777"
            ).grid(row=0, column=0, columnspan=len(self.columnas), pady=30)

        self.lbl_cantidad.config(text=f"Mostrando {len(empleados)} de {len(self.empleados)} empleados")

        self.registros.update_idletasks()
        self.canvas_tabla.config(scrollregion=self.canvas_tabla.bbox("all"))
        self.canvas_tabla.yview_moveto(0)

    # Validaciones de escritura
    def validar_nombre(self, valor):
        return re.fullmatch(r"[A-Za-zÁÉÍÓÚáéíóúÑñÜü ]{0,40}", valor) is not None

    def validar_telefono(self, valor):
        return re.fullmatch(r"[0-9]{0,10}", valor) is not None

    def validar_usuario(self, valor):
        return re.fullmatch(r"[A-Za-z0-9_]{0,25}", valor) is not None

    # Campos redondeados del formulario
    def crear_campo(self, texto, ocultar=""):
        Label(self.frame1, text=texto, font=("Arial", 10), bg="white", fg="#161616").pack(anchor=W, pady=(5, 3))

        canvas = Canvas(self.frame1, width=340, height=38, bg="white", highlightthickness=0)
        canvas.pack()

        self.rounded_rect(canvas, 1, 1, 339, 37, 15, "#EEEEEE")

        campo = Entry(canvas, font=("Arial", 11), bg="#EEEEEE", relief=FLAT, bd=0, show=ocultar)

        # Validar nombre y apellido
        if texto in ("Nombre", "Apellido"):
            validacion = (
                self.formulario.register(self.validar_nombre),
                "%P"
            )

            campo.config(validate="key", validatecommand=validacion)

        # Validar telefono
        elif texto == "Teléfono":
            validacion = (
                self.formulario.register(self.validar_telefono),
                "%P"
            )

            campo.config(validate="key", validatecommand=validacion)

        # Validar usuario
        elif texto == "Usuario":
            validacion = (
                self.formulario.register(self.validar_usuario),
                "%P"
            )

            campo.config(validate="key", validatecommand=validacion)

        canvas.create_window(170, 19, window=campo, width=310, height=24)

        return campo

    def crear_formulario(self, titulo):
        self.cerrar_filtro()

        self.formulario = Toplevel(self.ventana)
        self.formulario.title(titulo)
        self.formulario.geometry("440x600")
        self.formulario.resizable(0, 0)
        self.formulario.config(bg="white")
        self.formulario.transient(self.ventana.winfo_toplevel())

        # Centrar formulario
        x = self.ventana.winfo_toplevel().winfo_rootx() + (self.ventana.winfo_toplevel().winfo_width()-440)//2
        y = self.ventana.winfo_toplevel().winfo_rooty() + (self.ventana.winfo_toplevel().winfo_height()-600)//2

        self.formulario.geometry(f"440x600+{x}+{y}")
        self.formulario.grab_set()

        Label(self.formulario, text=titulo, font=("Arial", 20, "bold"), bg="white", fg="#161616").pack(pady=20)

        self.frame1 = Frame(self.formulario, bg="white")
        self.frame1.pack()

        self._nombre = self.crear_campo("Nombre")
        self._apellido = self.crear_campo("Apellido")
        self._telefono = self.crear_campo("Teléfono")
        self._usuario = self.crear_campo("Usuario")

        if titulo == "Actualizar empleado":
            self._contrasena = self.crear_campo("Nueva contraseña (opcional)", "*")
        else:
            self._contrasena = self.crear_campo("Contraseña", "*")

        # Selector personalizado de rol
        Label(self.frame1, text="Rol", font=("Arial", 10), bg="white").pack(anchor=W, pady=(10, 3))

        self._rol = StringVar(value="usuario")

        self.canvas_roles = Canvas(self.frame1, width=340, height=40, bg="white", highlightthickness=0)
        self.canvas_roles.pack()

        self.actualizar_selector_rol()

        self.frame2 = Frame(self.formulario, bg="white")
        self.frame2.pack(pady=20)

        self.crear_boton_formulario("Cancelar", "#EEEEEE", "#161616", self.formulario.destroy)

        self._nombre.focus_set()

    def actualizar_selector_rol(self):
        self.canvas_roles.delete("all")

        if self._rol.get() == "admin":
            fondo_admin = self.color
            texto_admin = "white"
            fondo_usuario = "#EEEEEE"
            texto_usuario = "#161616"

        else:
            fondo_admin = "#EEEEEE"
            texto_admin = "#161616"
            fondo_usuario = self.color
            texto_usuario = "white"

        self.rounded_rect(self.canvas_roles, 1, 1, 165, 39, 15, fondo_admin, "admin")
        self.canvas_roles.create_text(83, 20, text="Administrador", font=("Arial", 11), fill=texto_admin, tags="admin")

        self.rounded_rect(self.canvas_roles, 175, 1, 339, 39, 15, fondo_usuario, "usuario")
        self.canvas_roles.create_text(257, 20, text="Usuario", font=("Arial", 11), fill=texto_usuario, tags="usuario")

        self.canvas_roles.tag_bind("admin", "<Button-1>", lambda e: self.cambiar_rol("admin"))
        self.canvas_roles.tag_bind("usuario", "<Button-1>", lambda e: self.cambiar_rol("usuario"))

    def cambiar_rol(self, rol):
        if self.id_empleado is not None and int(self.id_empleado) == int(self.empleado[0]) and rol != "admin":
            messagebox.showwarning("Advertencia", "No puedes cambiar tu propio rol", parent=self.formulario)
            return

        self._rol.set(rol)
        self.actualizar_selector_rol()

    def crear_boton_formulario(self, texto, fondo, color_texto, comando):
        canvas = Canvas(self.frame2, width=150, height=42, bg="white", highlightthickness=0, cursor="hand2")
        canvas.pack(side=LEFT, padx=5)

        self.rounded_rect(canvas, 1, 1, 149, 41, 18, fondo)
        canvas.create_text(75, 21, text=texto, font=("Arial", 11, "bold"), fill=color_texto)

        canvas.bind("<Button-1>", lambda e: comando())

    def insertar_view(self):
        if self.empleado[3] != "admin":
            return

        self.id_empleado = None

        self.crear_formulario("Agregar empleado")

        self.crear_boton_formulario("Guardar", self.color, "white", self.controlador.insertar_controller)

    def modificar_view(self, empleado):
        if self.empleado[3] != "admin":
            return

        self.id_empleado = empleado[0]

        self.crear_formulario("Actualizar empleado")

        # Cargar los datos existentes sin bloquear registros antiguos
        campos = [
            (self._nombre, empleado[1]),
            (self._apellido, empleado[2]),
            (self._telefono, empleado[3]),
            (self._usuario, empleado[4])
        ]

        for campo, valor in campos:
            campo.config(validate="none")
            campo.insert(0, str(valor) if valor is not None else "")
            campo.config(validate="key")

        self._rol.set(empleado[5])
        self.actualizar_selector_rol()

        self.crear_boton_formulario("Actualizar", self.color, "white", self.controlador.modificar_controller)

    def respuesta_sql(self, respuesta):
        if self.formulario is not None and self.formulario.winfo_exists():
            padre = self.formulario
        else:
            padre = self.ventana.winfo_toplevel()

        if respuesta:
            messagebox.showinfo("Información", "Operación realizada correctamente", parent=padre)

            if self.formulario is not None and self.formulario.winfo_exists():
                self.formulario.destroy()

            self.formulario = None
            self.id_empleado = None

            self.controlador.consultar_controller()

        else:
            messagebox.showerror("Error", "No se pudo realizar la operación. Verifica los datos", parent=padre)