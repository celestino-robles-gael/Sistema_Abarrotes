from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from decimal import Decimal
import re
from controllers.ventas_controller import VentasController


class VentasView:

    def __init__(self, ventana, empleado):
        self.ventana = ventana
        self.empleado = empleado
        self.controlador = VentasController(self)
        self.ventas = []
        self.productos = []
        self.productos_disponibles = []
        self.productos_originales = {}
        self.producto_seleccionado = None
        self.id_venta = None
        self.formulario = None
        self.lista_filtro = None
        self.lista_productos = None
        self.estados = ["Todas", "Activas", "Canceladas"]
        self.color = "#414184"

        self.cargar_iconos()

    def cargar_iconos(self):
        self.icono_agregar = ImageTk.PhotoImage(Image.open("assets/agregar.png").resize((22, 22), Image.Resampling.LANCZOS))
        self.icono_buscar = ImageTk.PhotoImage(Image.open("assets/buscar.png").resize((22, 22), Image.Resampling.LANCZOS))
        self.icono_actualizar = ImageTk.PhotoImage(Image.open("assets/actualizar.png").resize((20, 20), Image.Resampling.LANCZOS))
        self.icono_eliminar = ImageTk.PhotoImage(Image.open("assets/eliminar.png").resize((20, 20), Image.Resampling.LANCZOS))
        self.icono_filtrar = ImageTk.PhotoImage(Image.open("assets/filtrar.png").resize((22, 22), Image.Resampling.LANCZOS))
        self.icono_detalle = ImageTk.PhotoImage(Image.open("assets/buscar.png").resize((20, 20), Image.Resampling.LANCZOS))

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

        Label(self.contenedor, text="VENTAS", font=("Arial", 28, "bold"), bg="white", fg="#161616").pack(anchor=W)

        # Barra de herramientas
        self.barra = Frame(self.contenedor, bg="white")
        self.barra.pack(fill=X, pady=22)
        self.barra.columnconfigure(0, weight=1)

        # Buscador
        self.canvas_buscador = Canvas(self.barra, width=100, height=48, bg="white", highlightthickness=0)
        self.canvas_buscador.grid(row=0, column=0, sticky="ew", padx=(0, 15))

        self._buscar = Entry(self.canvas_buscador, font=("Arial", 12), bg="#EEEEEE", relief=FLAT, bd=0)
        self._buscar.bind("<KeyRelease>", self.filtrar_ventas)

        self.entrada_buscar = self.canvas_buscador.create_window(50, 24, window=self._buscar, anchor=W, width=50, height=26)
        self.canvas_buscador.bind("<Configure>", self.ajustar_buscador)

        # Filtro personalizado
        self.estado_seleccionado = StringVar(value="Todas")

        self.canvas_filtro = Canvas(self.barra, width=200, height=48, bg="white", highlightthickness=0, cursor="hand2")
        self.canvas_filtro.grid(row=0, column=1, padx=(0, 15))

        self.rounded_rect(self.canvas_filtro, 2, 2, 198, 46, 20, "#EEEEEE")
        self.canvas_filtro.create_image(26, 24, image=self.icono_filtrar)
        self.texto_filtro = self.canvas_filtro.create_text(102, 24, text="Todas", font=("Arial", 11), fill="#161616", width=115)
        self.canvas_filtro.create_line(170, 21, 176, 27, 182, 21, fill=self.color, width=2)

        self.canvas_filtro.bind("<Button-1>", self.abrir_filtro)

        # Nueva venta
        self.canvas_agregar = Canvas(self.barra, width=180, height=48, bg="white", highlightthickness=0, cursor="hand2")
        self.canvas_agregar.grid(row=0, column=2)

        self.rounded_rect(self.canvas_agregar, 2, 2, 178, 46, 20, self.color)
        self.canvas_agregar.create_image(30, 24, image=self.icono_agregar)
        self.canvas_agregar.create_text(105, 24, text="Nueva venta", font=("Arial", 12, "bold"), fill="white")

        self.canvas_agregar.bind("<Button-1>", lambda e: self.insertar_view())

        # Contenedor de la tabla
        self.canvas_tabla_externa = Canvas(self.contenedor, bg="white", highlightthickness=0)
        self.canvas_tabla_externa.pack(fill=BOTH, expand=True)

        self.marco_tabla = Frame(self.canvas_tabla_externa, bg="#F7F7F7")
        self.ventana_marco = self.canvas_tabla_externa.create_window(12, 12, window=self.marco_tabla, anchor=NW)

        self.canvas_tabla_externa.bind("<Configure>", self.ajustar_marco_externo)

        # Encabezados
        self.columnas = ["ID", "Empleado", "Fecha", "Total", "Estado", "Acciones"]
        self.anchos = [5, 24, 22, 12, 14, 18]

        self.encabezados = Frame(self.marco_tabla, bg=self.color)
        self.encabezados.pack(fill=X, padx=12, pady=(12, 0))

        for i in range(len(self.columnas)):
            self.encabezados.columnconfigure(i, weight=self.anchos[i], uniform="columnas")
            Label(self.encabezados, text=self.columnas[i], width=1, font=("Arial", 10, "bold"), bg=self.color, fg="white").grid(row=0, column=i, sticky="nsew", ipady=14)

        # Registros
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

    # Filtro por estado
    def abrir_filtro(self, event=None):
        if self.lista_filtro is not None and self.lista_filtro.winfo_exists():
            self.cerrar_filtro()
            return

        self.lista_filtro = Frame(self.contenedor, bg="#EEEEEE")

        x = self.canvas_filtro.winfo_rootx() - self.contenedor.winfo_rootx()
        y = self.canvas_filtro.winfo_rooty() - self.contenedor.winfo_rooty() + 48

        self.lista_filtro.place(x=x, y=y, width=200, height=100)
        self.lista_filtro.lift()

        lista = Listbox(self.lista_filtro, font=("Arial", 12), bg="#EEEEEE", fg="#161616", selectbackground=self.color, selectforeground="white", relief=FLAT, bd=0, highlightthickness=0, activestyle="none")

        lista.pack(fill=BOTH, expand=True, padx=5, pady=5)

        for estado in self.estados:
            lista.insert(END, estado)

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
            estado = lista.get(lista.curselection()[0])
            self.seleccionar_estado(estado)

    def seleccionar_estado(self, estado):
        self.estado_seleccionado.set(estado)
        self.canvas_filtro.itemconfig(self.texto_filtro, text=estado)

        self.cerrar_filtro()
        self.filtrar_ventas()

    def mostrar_ventas(self, ventas):
        self.ventas = ventas
        self.filtrar_ventas()

    def filtrar_ventas(self, event=None):
        buscar = self._buscar.get().strip().lower()
        estado = self.estado_seleccionado.get()

        resultados = []

        for venta in self.ventas:

            if estado == "Activas" and venta[4] != "activa":
                continue

            if estado == "Canceladas" and venta[4] != "cancelada":
                continue

            if buscar in str(venta[0]) or buscar in venta[1].lower() or buscar in str(venta[2]):
                resultados.append(venta)

        self.mostrar_tabla(resultados)

    def mostrar_tabla(self, ventas):
        for widget in self.registros.winfo_children():
            widget.destroy()

        fila = 0

        for venta in ventas:

            if fila % 2 == 0:
                fondo = "#EFEFEF"
            else:
                fondo = "white"

            if venta[4] == "activa":
                estado = "Activa"
                color_estado = "#25834D"
            else:
                estado = "Cancelada"
                color_estado = "#D64545"

            datos = [venta[0], venta[1], venta[2].strftime("%d/%m/%Y %H:%M"), f"${venta[3]:.2f}", estado]

            for i in range(len(datos)):

                if i == 4:
                    color_texto = color_estado
                else:
                    color_texto = "#161616"

                Label(self.registros, text=datos[i], width=1, font=("Arial", 10), bg=fondo, fg=color_texto).grid(row=fila, column=i, sticky="nsew", ipady=13)

            # Acciones
            acciones = Frame(self.registros, bg=fondo)
            acciones.grid(row=fila, column=5, sticky="nsew")

            botones = Frame(acciones, bg=fondo)
            botones.place(relx=0.5, rely=0.5, anchor=CENTER)

            Button(botones, image=self.icono_detalle, bg=fondo, activebackground=fondo, relief=FLAT, cursor="hand2", command=lambda id=venta[0]: self.controlador.detalle_controller(id)).pack(side=LEFT, padx=4)

            if self.empleado[3] == "admin":

                if venta[4] == "activa":
                    Button(botones, image=self.icono_actualizar, bg=fondo, activebackground=fondo, relief=FLAT, cursor="hand2", command=lambda id=venta[0]: self.controlador.buscar_controller(id)).pack(side=LEFT, padx=4)

                    Button(botones, image=self.icono_eliminar, bg=fondo, activebackground=fondo, relief=FLAT, cursor="hand2", command=lambda id=venta[0]: self.controlador.eliminar_controller(id)).pack(side=LEFT, padx=4)

                else:
                    Button(botones, image=self.icono_actualizar, bg=fondo, relief=FLAT, state=DISABLED).pack(side=LEFT, padx=4)

                    Button(botones, image=self.icono_eliminar, bg=fondo, relief=FLAT, state=DISABLED).pack(side=LEFT, padx=4)

            fila = fila + 1

        if len(ventas) == 0:
            Label(self.registros, text="No se encontraron ventas", font=("Arial", 12), bg="#F7F7F7", fg="#777777").grid(row=0, column=0, columnspan=len(self.columnas), pady=30)

        self.lbl_cantidad.config(text=f"Mostrando {len(ventas)} de {len(self.ventas)} ventas")

        self.registros.update_idletasks()
        self.canvas_tabla.config(scrollregion=self.canvas_tabla.bbox("all"))
        self.canvas_tabla.yview_moveto(0)

    # Botones redondeados
    def crear_boton(self, padre, texto, fondo, color_texto, comando, ancho=150):
        canvas = Canvas(padre, width=ancho, height=42, bg="white", highlightthickness=0, cursor="hand2")
        canvas.pack(side=LEFT, padx=5)

        self.rounded_rect(canvas, 1, 1, ancho-1, 41, 18, fondo)
        canvas.create_text(ancho/2, 21, text=texto, font=("Arial", 11, "bold"), fill=color_texto)

        canvas.bind("<Button-1>", lambda e: comando())

    def centrar_ventana(self, ventana, ancho, alto):
        principal = self.ventana.winfo_toplevel()

        x = principal.winfo_rootx() + (principal.winfo_width()-ancho)//2
        y = principal.winfo_rooty() + (principal.winfo_height()-alto)//2

        ventana.geometry(f"{ancho}x{alto}+{x}+{y}")

    def validar_cantidad(self, valor):
        return valor == "" or (re.fullmatch(r"[0-9]{1,5}", valor) is not None and int(valor) <= 65535)

    # Formulario de venta
    def crear_formulario(self, titulo, nombre_empleado):
        self.cerrar_filtro()

        self.productos = []
        self.productos_disponibles = []
        self.producto_seleccionado = None
        self.lista_productos = None

        self.formulario = Toplevel(self.ventana)
        self.formulario.title(titulo)
        self.formulario.resizable(0, 0)
        self.formulario.config(bg="white")
        self.formulario.transient(self.ventana.winfo_toplevel())

        self.centrar_ventana(self.formulario, 820, 600)
        self.formulario.grab_set()
        self.formulario.protocol("WM_DELETE_WINDOW", self.cerrar_formulario)

        Label(self.formulario, text=titulo, font=("Arial", 22, "bold"), bg="white", fg="#161616").pack(pady=(20, 5))

        Label(self.formulario, text=f"Empleado: {nombre_empleado}", font=("Arial", 11), bg="white", fg="#777777").pack()

        # Seleccionar producto
        self.frame1 = Frame(self.formulario, bg="white")
        self.frame1.pack(fill=X, padx=30, pady=20)

        Label(self.frame1, text="Producto", font=("Arial", 10), bg="white").grid(row=0, column=0, sticky=W, padx=5)

        Label(self.frame1, text="Cantidad", font=("Arial", 10), bg="white").grid(row=0, column=1, sticky=W, padx=5)

        self.canvas_producto = Canvas(self.frame1, width=420, height=42, bg="white", highlightthickness=0, cursor="hand2")
        self.canvas_producto.grid(row=1, column=0, padx=5, pady=5)

        self.rounded_rect(self.canvas_producto, 1, 1, 419, 41, 18, "#EEEEEE")

        self.canvas_producto.create_image(24, 21, image=self.icono_buscar)

        self.texto_producto = self.canvas_producto.create_text(210, 21, text="Seleccionar producto", font=("Arial", 11), fill="#161616", width=335)

        self.canvas_producto.create_line(389, 18, 395, 24, 401, 18, fill=self.color, width=2)

        self.canvas_producto.bind("<Button-1>", self.abrir_productos)

        # Cantidad
        self.canvas_cantidad = Canvas(self.frame1, width=100, height=42, bg="white", highlightthickness=0)
        self.canvas_cantidad.grid(row=1, column=1, padx=5)

        self.rounded_rect(self.canvas_cantidad, 1, 1, 99, 41, 18, "#EEEEEE")

        self._cantidad = Entry(self.canvas_cantidad, font=("Arial", 12), bg="#EEEEEE", relief=FLAT, bd=0, justify=CENTER, validate="key", validatecommand=(self.formulario.register(self.validar_cantidad), "%P"))

        self.canvas_cantidad.create_window(50, 21, window=self._cantidad, width=70, height=25)

        self._cantidad.insert(0, "1")

        self.frame_boton = Frame(self.frame1, bg="white")
        self.frame_boton.grid(row=1, column=2, padx=5)

        self.crear_boton(self.frame_boton, "Agregar", self.color, "white", self.controlador.agregar_producto_controller, 160)

        self.lbl_stock = Label(self.formulario, text="Selecciona un producto para consultar sus existencias", font=("Arial", 10), bg="white", fg="#777777")
        self.lbl_stock.pack(anchor=W, padx=35)

        # Tabla de productos
        self.frame_tabla = Frame(self.formulario, bg="#F7F7F7")
        self.frame_tabla.pack(fill=BOTH, expand=True, padx=30, pady=10)

        self.estilo_tabla()

        self.tree_productos = ttk.Treeview(self.frame_tabla, columns=("id", "producto", "precio", "cantidad", "subtotal"), show="headings", height=6, style="Ventas.Treeview")

        self.tree_productos.heading("id", text="ID")
        self.tree_productos.heading("producto", text="Producto")
        self.tree_productos.heading("precio", text="Precio")
        self.tree_productos.heading("cantidad", text="Cantidad")
        self.tree_productos.heading("subtotal", text="Subtotal")

        self.tree_productos.column("id", width=55, anchor=CENTER)
        self.tree_productos.column("producto", width=275)
        self.tree_productos.column("precio", width=120, anchor=CENTER)
        self.tree_productos.column("cantidad", width=120, anchor=CENTER)
        self.tree_productos.column("subtotal", width=135, anchor=CENTER)

        barra = ttk.Scrollbar(self.frame_tabla, orient=VERTICAL, command=self.tree_productos.yview)
        barra.pack(side=RIGHT, fill=Y)

        self.tree_productos.config(yscrollcommand=barra.set)
        self.tree_productos.pack(side=LEFT, fill=BOTH, expand=True)

        # Total y quitar producto
        self.frame_total = Frame(self.formulario, bg="white")
        self.frame_total.pack(fill=X, padx=30, pady=5)

        Button(self.frame_total, text="  Quitar producto", image=self.icono_eliminar, compound=LEFT, font=("Arial", 11), bg="white", fg="#D64545", relief=FLAT, cursor="hand2", command=self.quitar_producto).pack(side=LEFT)

        self.total = Label(self.frame_total, text="Total: $0.00", font=("Arial", 22, "bold"), bg="white", fg=self.color)
        self.total.pack(side=RIGHT)

        self.frame2 = Frame(self.formulario, bg="white")
        self.frame2.pack(pady=20)

        self.crear_boton(self.frame2, "Cancelar", "#EEEEEE", "#161616", self.cerrar_formulario)

        if not self.controlador.cargar_productos():
            self.cerrar_formulario()
            return False

        return True

    def estilo_tabla(self):
        estilo = ttk.Style()

        estilo.theme_use("clam")

        estilo.configure("Ventas.Treeview", background="#F7F7F7", fieldbackground="#F7F7F7", foreground="#161616", font=("Arial", 11), rowheight=32, borderwidth=0, relief=FLAT)

        estilo.configure("Ventas.Treeview.Heading", background=self.color, foreground="white", font=("Arial", 10, "bold"), relief=FLAT, padding=8)

        estilo.map("Ventas.Treeview", background=[("selected", "#56569B")], foreground=[("selected", "white")])

    # Selector personalizado de productos
    def abrir_productos(self, event=None):
        if self.lista_productos is not None and self.lista_productos.winfo_exists():
            self.cerrar_productos()
            return

        self.lista_productos = Frame(self.formulario, bg="#EEEEEE")

        x = self.canvas_producto.winfo_rootx() - self.formulario.winfo_rootx()
        y = self.canvas_producto.winfo_rooty() - self.formulario.winfo_rooty() + 42

        self.lista_productos.place(x=x, y=y, width=420, height=235)
        self.lista_productos.lift()

        self.buscador_producto = Entry(self.lista_productos, font=("Arial", 11), bg="white", relief=FLAT, bd=0)
        self.buscador_producto.pack(fill=X, padx=8, pady=8, ipady=7)

        self.buscador_producto.bind("<KeyRelease>", self.filtrar_productos)

        marco = Frame(self.lista_productos, bg="#EEEEEE")
        marco.pack(fill=BOTH, expand=True, padx=5, pady=(0, 5))

        barra = ttk.Scrollbar(marco)
        barra.pack(side=RIGHT, fill=Y)

        self.lista = Listbox(marco, font=("Arial", 11), bg="#EEEEEE", fg="#161616", selectbackground=self.color, selectforeground="white", relief=FLAT, bd=0, highlightthickness=0, activestyle="none", yscrollcommand=barra.set)

        self.lista.pack(side=LEFT, fill=BOTH, expand=True)

        barra.config(command=self.lista.yview)

        self.lista.bind("<<ListboxSelect>>", self.elegir_producto)
        self.lista.bind("<Escape>", self.cerrar_productos)
        self.buscador_producto.bind("<Escape>", self.cerrar_productos)

        self.filtrar_productos()
        self.buscador_producto.focus_set()

    def filtrar_productos(self, event=None):
        buscar = self.buscador_producto.get().strip().lower()

        self.resultados_productos = []
        self.lista.delete(0, END)

        for producto in self.productos_disponibles:

            if buscar in producto[1].lower() or buscar in str(producto[0]):
                self.resultados_productos.append(producto)
                self.lista.insert(END, f"{producto[1]} - ${producto[2]:.2f}")

    def elegir_producto(self, event):
        if self.lista.curselection():
            posicion = self.lista.curselection()[0]

            self.producto_seleccionado = self.resultados_productos[posicion]

            producto = self.producto_seleccionado

            self.canvas_producto.itemconfig(self.texto_producto, text=f"{producto[1]} - ${producto[2]:.2f}")

            stock = producto[3] + self.productos_originales.get(producto[0], 0)

            self.lbl_stock.config(text=f"Existencias disponibles para la venta: {stock}")

            self.cerrar_productos()
            self._cantidad.focus_set()

    def cerrar_productos(self, event=None):
        if self.lista_productos is not None and self.lista_productos.winfo_exists():
            self.lista_productos.destroy()

        self.lista_productos = None

    def cerrar_formulario(self):
        self.cerrar_productos()

        if self.formulario is not None and self.formulario.winfo_exists():
            self.formulario.destroy()

        self.formulario = None
        self.id_venta = None

    # Agregar productos a la venta
    def agregar_producto(self, producto, cantidad):
        id_producto = producto[0]
        nombre = producto[1]
        precio = producto[2]
        stock = producto[3] + self.productos_originales.get(id_producto, 0)

        if self.tree_productos.exists(str(id_producto)):
            datos = self.tree_productos.item(str(id_producto), "values")
            cantidad = cantidad + int(datos[3])

        if cantidad <= 0 or cantidad > 65535:
            messagebox.showwarning("Advertencia", "Cantidad fuera del límite permitido", parent=self.formulario)
            return

        if cantidad > stock:
            messagebox.showwarning("Advertencia", "No hay suficientes existencias", parent=self.formulario)
            return

        subtotal = precio * cantidad
        total = subtotal + sum((Decimal(self.tree_productos.item(fila, "values")[4]) for fila in self.tree_productos.get_children() if fila != str(id_producto)), Decimal("0.00"))

        if subtotal <= 0 or total > Decimal("99999.99"):
            messagebox.showwarning("Advertencia", "El total supera el límite permitido o el precio no es válido", parent=self.formulario)
            return

        if self.tree_productos.exists(str(id_producto)):
            self.tree_productos.item(str(id_producto), values=(id_producto, nombre, precio, cantidad, subtotal))
        else:
            self.tree_productos.insert("", "end", iid=str(id_producto), values=(id_producto, nombre, precio, cantidad, subtotal))

        self._cantidad.delete(0, END)
        self._cantidad.insert(0, "1")

        self.actualizar_total()

    def quitar_producto(self):
        seleccionado = self.tree_productos.selection()

        if seleccionado:
            self.tree_productos.delete(seleccionado[0])
            self.actualizar_total()
        else:
            messagebox.showwarning("Advertencia", "Selecciona un producto de la tabla", parent=self.formulario)

    def actualizar_total(self):
        total = Decimal("0.00")
        self.productos = []

        for row in self.tree_productos.get_children():
            datos = self.tree_productos.item(row, "values")

            id_producto = int(datos[0])
            cantidad = int(datos[3])
            subtotal = Decimal(datos[4])

            self.productos.append((id_producto, cantidad))
            total = total + subtotal

        self.total.config(text=f"Total: ${total:.2f}")

    # Registrar venta
    def insertar_view(self):
        self.id_venta = None
        self.productos_originales = {}

        if self.crear_formulario("Registrar venta", f"{self.empleado[1]} {self.empleado[2]}"):
            self.crear_boton(self.frame2, "Registrar venta", self.color, "white", self.controlador.insertar_controller, 180)

    # Actualizar venta
    def modificar_view(self, venta, detalle):
        if self.empleado[3] != "admin":
            return

        self.id_venta = venta[0]
        self.productos_originales = {}

        for producto in detalle:
            self.productos_originales[producto[0]] = producto[3]

        if not self.crear_formulario(f"Actualizar venta #{venta[0]}", venta[1]):
            return

        for producto in detalle:
            precio = producto[2]

            for disponible in self.productos_disponibles:
                if disponible[0] == producto[0]:
                    precio = disponible[2]
                    break
            else:
                self.productos_disponibles.append((producto[0], producto[1], precio, 0))

            subtotal = precio * producto[3]

            self.tree_productos.insert("", "end", iid=str(producto[0]), values=(producto[0], producto[1], precio, producto[3], subtotal))

        self.actualizar_total()

        self.crear_boton(self.frame2, "Actualizar venta", self.color, "white", self.controlador.modificar_controller, 180)

    # Consultar detalle
    def detalle_view(self, venta, detalle):
        self.cerrar_filtro()

        ventana_detalle = Toplevel(self.ventana)
        ventana_detalle.title("Detalle de venta")
        ventana_detalle.resizable(0, 0)
        ventana_detalle.config(bg="white")
        ventana_detalle.transient(self.ventana.winfo_toplevel())

        self.centrar_ventana(ventana_detalle, 750, 450)
        ventana_detalle.grab_set()

        Label(ventana_detalle, text=f"DETALLE DE VENTA #{venta[0]}", font=("Arial", 22, "bold"), bg="white", fg="#161616").pack(pady=(20, 10))

        Label(ventana_detalle, text=f"Empleado: {venta[1]}", font=("Arial", 11), bg="white").pack()

        Label(ventana_detalle, text=f"Fecha: {venta[2]}", font=("Arial", 10), bg="white", fg="#777777").pack()

        if venta[4] == "activa":
            color_estado = "#25834D"
        else:
            color_estado = "#D64545"

        Label(ventana_detalle, text=f"Estado: {venta[4].capitalize()}", font=("Arial", 11, "bold"), bg="white", fg=color_estado).pack(pady=5)

        marco = Frame(ventana_detalle, bg="#F7F7F7")
        marco.pack(fill=BOTH, expand=True, padx=25, pady=10)

        self.estilo_tabla()

        tabla = ttk.Treeview(marco, columns=("id", "producto", "precio", "cantidad", "subtotal"), show="headings", style="Ventas.Treeview")

        tabla.heading("id", text="ID")
        tabla.heading("producto", text="Producto")
        tabla.heading("precio", text="Precio")
        tabla.heading("cantidad", text="Cantidad")
        tabla.heading("subtotal", text="Subtotal")

        tabla.column("id", width=50, anchor=CENTER)
        tabla.column("producto", width=220)
        tabla.column("precio", width=125, anchor=CENTER)
        tabla.column("cantidad", width=100, anchor=CENTER)
        tabla.column("subtotal", width=125, anchor=CENTER)

        barra = ttk.Scrollbar(marco, orient=VERTICAL, command=tabla.yview)
        barra.pack(side=RIGHT, fill=Y)

        tabla.config(yscrollcommand=barra.set)
        tabla.pack(side=LEFT, fill=BOTH, expand=True)

        for producto in detalle:
            tabla.insert("", "end", values=(producto[0], producto[1], f"${producto[2]:.2f}", producto[3], f"${producto[4]:.2f}"))

        Label(ventana_detalle, text=f"Total: ${venta[3]:.2f}", font=("Arial", 20, "bold"), bg="white", fg=self.color).pack(pady=5)

        frame = Frame(ventana_detalle, bg="white")
        frame.pack(pady=15)

        self.crear_boton(frame, "Cerrar", self.color, "white", ventana_detalle.destroy)

    def respuesta_sql(self, respuesta):
        if self.formulario is not None and self.formulario.winfo_exists():
            padre = self.formulario
        else:
            padre = self.ventana.winfo_toplevel()

        if respuesta:
            messagebox.showinfo("Información", "Operación realizada correctamente", parent=padre)

            self.cerrar_formulario()
            self.controlador.consultar_controller()

        else:
            messagebox.showerror("Error", "No se pudo realizar la operación. Verifica los productos y las existencias", parent=padre)
