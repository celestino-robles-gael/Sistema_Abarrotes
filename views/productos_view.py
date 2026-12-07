from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from controllers.productos_controller import ProductosController
import re


class ProductosView:
    def __init__(self, ventana, empleado):
        self.ventana = ventana
        self.empleado = empleado
        self.controlador = ProductosController(self)
        self.productos = []
        self.categorias = ["Todas"]
        self.id_producto = None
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
        puntos = [x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2, x2-r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1]
        return canvas.create_polygon(puntos, smooth=True, fill=color, outline="", tags=tag)

    def consultar_view(self):
        self.borrarPantalla()

        self.contenedor = Frame(self.ventana, bg="white")
        self.contenedor.pack(fill=BOTH, expand=True, padx=30, pady=25)

        Label(self.contenedor, text="INVENTARIO", font=("Arial", 28, "bold"), bg="white", fg="#161616").pack(anchor=W)

        # Barra de herramientas
        self.barra = Frame(self.contenedor, bg="white")
        self.barra.pack(fill=X, pady=22)
        self.barra.columnconfigure(0, weight=1)

        # Buscador
        self.canvas_buscador = Canvas(self.barra, width=100, height=48, bg="white", highlightthickness=0)
        self.canvas_buscador.grid(row=0, column=0, sticky="ew", padx=(0, 15))

        self._buscar = Entry(self.canvas_buscador, font=("Arial", 12), bg="#EEEEEE", relief=FLAT, bd=0)
        self._buscar.bind("<KeyRelease>", self.filtrar_productos)

        self.entrada_buscar = self.canvas_buscador.create_window(50, 24, window=self._buscar, anchor=W, width=50, height=26)

        self.canvas_buscador.bind("<Configure>", self.ajustar_buscador)

        # Filtro personalizado
        self.categoria_seleccionada = StringVar(value="Todas")

        self.canvas_filtro = Canvas(self.barra, width=200, height=48, bg="white", highlightthickness=0, cursor="hand2")
        self.canvas_filtro.grid(row=0, column=1, padx=(0, 15))

        self.rounded_rect(self.canvas_filtro, 2, 2, 198, 46, 20, "#EEEEEE")
        self.canvas_filtro.create_image(26, 24, image=self.icono_filtrar)
        self.texto_filtro = self.canvas_filtro.create_text(102, 24, text="Todas", font=("Arial", 11), fill="#161616", width=115)
        self.canvas_filtro.create_line(170, 21, 176, 27, 182, 21, fill=self.color, width=2)

        self.canvas_filtro.bind("<Button-1>", self.abrir_filtro)

        # Boton agregar
        if self.empleado[3] == "admin":
            self.canvas_agregar = Canvas(self.barra, width=155, height=48, bg="white", highlightthickness=0, cursor="hand2")
            self.canvas_agregar.grid(row=0, column=2)

            self.rounded_rect(self.canvas_agregar, 2, 2, 153, 46, 20, self.color)
            self.canvas_agregar.create_image(32, 24, image=self.icono_agregar)
            self.canvas_agregar.create_text(94, 24, text="Agregar", font=("Arial", 12, "bold"), fill="white")

            self.canvas_agregar.bind("<Button-1>", lambda e: self.insertar_view())

        # Contenedor redondo de la tabla
        self.canvas_tabla_externa = Canvas(self.contenedor, bg="white", highlightthickness=0)
        self.canvas_tabla_externa.pack(fill=BOTH, expand=True)

        self.marco_tabla = Frame(self.canvas_tabla_externa, bg="#F7F7F7")
        self.ventana_marco = self.canvas_tabla_externa.create_window(12, 12, window=self.marco_tabla, anchor=NW)

        self.canvas_tabla_externa.bind("<Configure>", self.ajustar_marco_externo)

        # Columnas
        self.columnas = ["ID", "Código", "Producto", "Categoría", "Precio", "Stock"]
        self.anchos = [5, 10, 24, 16, 11, 8]

        if self.empleado[3] == "admin":
            self.columnas.append("Acciones")
            self.anchos.append(12)

        # Encabezados de la tabla
        self.encabezados = Frame(self.marco_tabla, bg=self.color)
        self.encabezados.pack(fill=X, padx=12, pady=(12, 0))

        for i in range(len(self.columnas)):
            self.encabezados.columnconfigure(i, weight=self.anchos[i], uniform="columnas")

            Label(self.encabezados, text=self.columnas[i], width=1, font=("Arial", 10, "bold"), bg=self.color, fg="white").grid(row=0, column=i, sticky="nsew", ipady=14)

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

        # Cantidad de productos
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

    # Selector personalizado
    def abrir_filtro(self, event=None):
        if self.lista_filtro is not None and self.lista_filtro.winfo_exists():
            self.cerrar_filtro()
            return

        self.lista_filtro = Frame(self.contenedor, bg="#EEEEEE")

        x = self.canvas_filtro.winfo_rootx() - self.contenedor.winfo_rootx()
        y = self.canvas_filtro.winfo_rooty() - self.contenedor.winfo_rooty() + 48

        self.lista_filtro.place(x=x, y=y, width=200, height=350)
        self.lista_filtro.lift()

        barra = ttk.Scrollbar(self.lista_filtro)
        barra.pack(side=RIGHT, fill=Y)

        lista = Listbox(
            self.lista_filtro,
            font=("Arial", 11),
            bg="#EEEEEE",
            fg="#161616",
            selectbackground=self.color,
            selectforeground="white",
            relief=FLAT,
            bd=0,
            highlightthickness=0,
            activestyle="none",
            yscrollcommand=barra.set
        )

        lista.pack(fill=BOTH, expand=True, padx=5, pady=5)

        barra.config(command=lista.yview)

        for categoria in self.categorias:
            lista.insert(END, categoria)

        lista.bind("<<ListboxSelect>>", self.elegir_filtro)
        lista.bind("<Escape>", self.cerrar_filtro)
        lista.focus_set()

    def clic_externo_filtro(self, event):
        if self.lista_filtro is None or not self.lista_filtro.winfo_exists():
            return

        x = self.lista_filtro.winfo_rootx()
        y = self.lista_filtro.winfo_rooty()
        ancho = self.lista_filtro.winfo_width()
        alto = self.lista_filtro.winfo_height()

        if not (x <= event.x_root < x+ancho and y <= event.y_root < y+alto):
            self.cerrar_filtro()

    def cerrar_filtro(self, event=None):
        if self.lista_filtro is not None and self.lista_filtro.winfo_exists():
            self.lista_filtro.destroy()

        self.lista_filtro = None

    def seleccionar_categoria(self, categoria):
        self.categoria_seleccionada.set(categoria)
        self.canvas_filtro.itemconfig(self.texto_filtro, text=categoria)

        self.cerrar_filtro()
        self.filtrar_productos()

    def mostrar_productos(self, productos):
        self.productos = productos

        self.categorias = [
            "Todas",
            "Abarrotes",
            "Bebidas",
            "Botanas",
            "Lácteos",
            "Panadería",
            "Dulces",
            "Enlatados",
            "Carnes frías",
            "Limpieza",
            "Higiene personal",
            "Desechables",
            "Otros"
        ]

        self.filtrar_productos()

    def filtrar_productos(self, event=None):
        buscar = self._buscar.get().strip().lower()
        categoria = self.categoria_seleccionada.get()

        resultados = []

        for producto in self.productos:

            categoria_producto = producto[3]

            if categoria_producto == "Refrescos":
                categoria_producto = "Bebidas"

            if categoria_producto == "Papas":
                categoria_producto = "Botanas"

            if categoria != "Todas" and categoria_producto != categoria:
                continue

            if buscar in str(producto[0]).lower() or buscar in str(producto[1]).lower() or buscar in producto[2].lower():
                resultados.append(producto)

        self.mostrar_tabla(resultados)

    def mostrar_tabla(self, productos):
        for widget in self.registros.winfo_children():
            widget.destroy()

        fila = 0

        for producto in productos:

            if fila % 2 == 0:
                fondo = "#EFEFEF"
            else:
                fondo = "white"

            datos = [
                producto[0],
                producto[1],
                producto[2],
                producto[3] or "",
                f"${producto[4]:.2f}",
                producto[5]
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

            if self.empleado[3] == "admin":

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
                    command=lambda id=producto[0]: self.controlador.buscar_controller(id)
                ).pack(side=LEFT, padx=5)

                Button(
                    botones,
                    image=self.icono_eliminar,
                    bg=fondo,
                    activebackground=fondo,
                    relief=FLAT,
                    cursor="hand2",
                    command=lambda id=producto[0]: self.controlador.eliminar_controller(id)
                ).pack(side=LEFT, padx=5)

            fila = fila + 1

        if len(productos) == 0:
            Label(
                self.registros,
                text="No se encontraron productos",
                font=("Arial", 12),
                bg="#F7F7F7",
                fg="#777777"
            ).grid(row=0, column=0, columnspan=len(self.columnas), pady=30)

        self.lbl_cantidad.config(text=f"Mostrando {len(productos)} de {len(self.productos)} productos")

        self.registros.update_idletasks()
        self.canvas_tabla.config(scrollregion=self.canvas_tabla.bbox("all"))
        self.canvas_tabla.yview_moveto(0)

    # Validaciones de escritura
    def validar_codigo(self, valor):
        return re.fullmatch(r"[A-Za-z0-9]{0,50}", valor) is not None

    def validar_nombre(self, valor):
        return len(valor) <= 60

    def validar_precio(self, valor):
        if valor == "":
            return True

        return re.fullmatch(r"[0-9]{1,3}(\.[0-9]{0,2})?", valor) is not None

    def validar_stock(self, valor):
        if valor == "":
            return True

        if not re.fullmatch(r"[0-9]{1,5}", valor):
            return False

        return int(valor) <= 65535

    def crear_formulario(self, titulo):
        self.cerrar_filtro()

        self.formulario = Toplevel(self.ventana)
        self.formulario.title(titulo)
        self.formulario.geometry("440x540")
        self.formulario.resizable(0, 0)
        self.formulario.config(bg="white")
        self.formulario.transient(self.ventana.winfo_toplevel())
        self.formulario.grab_set()

        Label(self.formulario, text=titulo, font=("Arial", 20, "bold"), bg="white", fg="#161616").pack(pady=20)

        self.frame1 = Frame(self.formulario, bg="white")
        self.frame1.pack(padx=30)

        # Registrar validaciones
        validacion_codigo = (
            self.formulario.register(self.validar_codigo),
            "%P"
        )

        validacion_nombre = (
            self.formulario.register(self.validar_nombre),
            "%P"
        )

        validacion_precio = (
            self.formulario.register(self.validar_precio),
            "%P"
        )

        validacion_stock = (
            self.formulario.register(self.validar_stock),
            "%P"
        )

        # Campo codigo
        Label(self.frame1, text="Código", font=("Arial", 10), bg="white").pack(anchor=W)

        self._codigo = Entry(
            self.frame1,
            font=("Arial", 11),
            bg="#EEEEEE",
            relief=FLAT,
            width=32,
            validate="key",
            validatecommand=validacion_codigo
        )

        self._codigo.pack(ipady=7, pady=(5, 10))

        # Campo nombre
        Label(self.frame1, text="Nombre del producto", font=("Arial", 10), bg="white").pack(anchor=W)

        self._nombre = Entry(
            self.frame1,
            font=("Arial", 11),
            bg="#EEEEEE",
            relief=FLAT,
            width=32,
            validate="key",
            validatecommand=validacion_nombre
        )

        self._nombre.pack(ipady=7, pady=(5, 10))

        # Campo categoria
        Label(self.frame1, text="Categoría", font=("Arial", 10), bg="white").pack(anchor=W)

        self._categoria = ttk.Combobox(
            self.frame1,
            values=self.categorias[1:],
            font=("Arial", 11),
            width=30,
            state="readonly"
        )

        self._categoria.pack(ipady=5, pady=(5, 10))

        # Campo precio
        Label(self.frame1, text="Precio", font=("Arial", 10), bg="white").pack(anchor=W)

        self._precio = Entry(
            self.frame1,
            font=("Arial", 11),
            bg="#EEEEEE",
            relief=FLAT,
            width=32,
            validate="key",
            validatecommand=validacion_precio
        )

        self._precio.pack(ipady=7, pady=(5, 10))

        # Campo existencias
        Label(self.frame1, text="Existencias", font=("Arial", 10), bg="white").pack(anchor=W)

        self._stock = Entry(
            self.frame1,
            font=("Arial", 11),
            bg="#EEEEEE",
            relief=FLAT,
            width=32,
            validate="key",
            validatecommand=validacion_stock
        )

        self._stock.pack(ipady=7, pady=(5, 10))

        self.frame2 = Frame(self.formulario, bg="white")
        self.frame2.pack(pady=15)

        Button(
            self.frame2,
            text="Cancelar",
            font=("Arial", 11),
            bg="#EEEEEE",
            relief=FLAT,
            width=12,
            cursor="hand2",
            command=self.formulario.destroy
        ).pack(side=LEFT, padx=5, ipady=7)

        self._codigo.focus()

    def insertar_view(self):
        if self.empleado[3] != "admin":
            return

        self.id_producto = None

        self.crear_formulario("Agregar producto")

        Button(
            self.frame2,
            text="Guardar",
            font=("Arial", 11, "bold"),
            bg=self.color,
            fg="white",
            relief=FLAT,
            width=12,
            cursor="hand2",
            command=self.controlador.insertar_controller
        ).pack(side=LEFT, padx=5, ipady=7)

    def modificar_view(self, producto):
        if self.empleado[3] != "admin":
            return

        self.id_producto = producto[0]

        self.crear_formulario("Actualizar producto")

        # Cargar los datos existentes
        campos = [
            (self._codigo, producto[1]),
            (self._nombre, producto[2]),
            (self._precio, producto[4]),
            (self._stock, producto[5])
        ]

        for campo, valor in campos:
            campo.config(validate="none")
            campo.insert(0, str(valor) if valor is not None else "")
            campo.config(validate="key")

        categoria = producto[3] or ""

        # Compatibilidad con categorias anteriores
        if categoria == "Refrescos":
            categoria = "Bebidas"

        elif categoria == "Papas":
            categoria = "Botanas"

        self._categoria.set(categoria)

        Button(
            self.frame2,
            text="Actualizar",
            font=("Arial", 11, "bold"),
            bg=self.color,
            fg="white",
            relief=FLAT,
            width=12,
            cursor="hand2",
            command=self.controlador.modificar_controller
        ).pack(side=LEFT, padx=5, ipady=7)

    def respuesta_sql(self, respuesta):
        if respuesta:
            messagebox.showinfo(
                "Información",
                "Operación realizada correctamente",
                parent=self.formulario
            )

            self.formulario.destroy()
            self.formulario = None
            self.id_producto = None

            self.controlador.consultar_controller()

        else:
            messagebox.showerror(
                "Error",
                "No se pudo realizar la operación. Verifica los datos y que el código no esté repetido",
                parent=self.formulario
            )

    def elegir_filtro(self, event):
        lista = event.widget

        if lista.curselection():
            categoria = lista.get(lista.curselection()[0])
            self.seleccionar_categoria(categoria)