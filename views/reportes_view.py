from tkinter import *
from tkinter import ttk
from PIL import Image, ImageTk
from datetime import datetime
from controllers.reportes_controller import ReportesController

class ReportesView:
    def __init__(self, ventana, empleado):
        self.ventana = ventana
        self.empleado = empleado
        self.controlador = ReportesController(self)
        self.color = "#414184"
        self.lista_filtro = None
        self.filtro_abierto = None

        self.meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]

        self.anios = []

        for anio in range(2000, 2101):
            self.anios.append(str(anio))

        if self.empleado[3] == "admin":
            self.cargar_iconos()
            self.consultar_view()

    def cargar_iconos(self):
        self.icono_filtrar = ImageTk.PhotoImage(Image.open("assets/filtrar.png").resize((22, 22), Image.Resampling.LANCZOS))
        self.icono_pdf = ImageTk.PhotoImage(Image.open("assets/reportes.png").resize((24, 24), Image.Resampling.LANCZOS))

    def borrarPantalla(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

    def rounded_rect(self, canvas, x1, y1, x2, y2, r, color, tag=""):
        puntos = [x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2, x2-r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1]
        return canvas.create_polygon(puntos, smooth=True, fill=color, outline="", tags=tag)

    def consultar_view(self):
        if self.empleado[3] != "admin":
            return

        self.borrarPantalla()

        self.contenedor = Frame(self.ventana, bg="white")
        self.contenedor.pack(fill=BOTH, expand=True, padx=30, pady=25)

        Label(self.contenedor, text="REPORTES", font=("Arial", 28, "bold"), bg="white", fg="#161616").pack(anchor=W)

        # Barra de herramientas
        self.barra = Frame(self.contenedor, bg="white")
        self.barra.pack(fill=X, pady=22)

        self._mes = StringVar(value=self.meses[datetime.now().month-1])
        self._anio = StringVar(value=str(datetime.now().year))

        # Selector de mes
        self.canvas_mes = Canvas(self.barra, width=230, height=48, bg="white", highlightthickness=0, cursor="hand2")
        self.canvas_mes.pack(side=LEFT, padx=(0, 15))

        self.rounded_rect(self.canvas_mes, 2, 2, 228, 46, 20, "#EEEEEE")
        self.canvas_mes.create_image(26, 24, image=self.icono_filtrar)

        self.texto_mes = self.canvas_mes.create_text(115, 24, text=self._mes.get(), font=("Arial", 11), fill="#161616")

        self.canvas_mes.create_line(198, 21, 204, 27, 210, 21, fill=self.color, width=2)

        self.canvas_mes.bind("<Button-1>", lambda e: self.abrir_filtro("mes"))

        # Selector de año
        self.canvas_anio = Canvas(self.barra, width=160, height=48, bg="white", highlightthickness=0, cursor="hand2")
        self.canvas_anio.pack(side=LEFT, padx=(0, 15))

        self.rounded_rect(self.canvas_anio, 2, 2, 158, 46, 20, "#EEEEEE")
        self.canvas_anio.create_image(26, 24, image=self.icono_filtrar)

        self.texto_anio = self.canvas_anio.create_text(80, 24, text=self._anio.get(), font=("Arial", 11), fill="#161616")

        self.canvas_anio.create_line(130, 21, 136, 27, 142, 21, fill=self.color, width=2)

        self.canvas_anio.bind("<Button-1>", lambda e: self.abrir_filtro("anio"))

        # Boton generar PDF
        self.canvas_pdf = Canvas(self.barra, width=200, height=48, bg="white", highlightthickness=0, cursor="hand2")
        self.canvas_pdf.pack(side=RIGHT)

        self.rounded_rect(self.canvas_pdf, 2, 2, 198, 46, 20, self.color)
        self.canvas_pdf.create_image(30, 24, image=self.icono_pdf)
        self.canvas_pdf.create_text(112, 24, text="Generar PDF", font=("Arial", 12, "bold"), fill="white")

        self.canvas_pdf.bind("<Button-1>", lambda e: self.generar_pdf())

        # Tarjetas de resumen
        self.resumen = Frame(self.contenedor, bg="white")
        self.resumen.pack(fill=X, pady=(0, 20))

        self.resumen.columnconfigure(0, weight=1, uniform="tarjetas")
        self.resumen.columnconfigure(1, weight=1, uniform="tarjetas")
        self.resumen.columnconfigure(2, weight=1, uniform="tarjetas")

        self.tarjeta_total = Canvas(self.resumen, width=200, height=105, bg="white", highlightthickness=0)
        self.tarjeta_total.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.tarjeta_activas = Canvas(self.resumen, width=200, height=105, bg="white", highlightthickness=0)
        self.tarjeta_activas.grid(row=0, column=1, sticky="ew", padx=8)

        self.tarjeta_canceladas = Canvas(self.resumen, width=200, height=105, bg="white", highlightthickness=0)
        self.tarjeta_canceladas.grid(row=0, column=2, sticky="ew", padx=(8, 0))

        self.total = "$0.00"
        self.cantidad_activas = "0"
        self.cantidad_canceladas = "0"

        self.tarjeta_total.bind("<Configure>", self.actualizar_tarjetas)
        self.tarjeta_activas.bind("<Configure>", self.actualizar_tarjetas)
        self.tarjeta_canceladas.bind("<Configure>", self.actualizar_tarjetas)

        Label(self.contenedor, text="Resumen mensual", font=("Arial", 14, "bold"), bg="white", fg="#161616").pack(anchor=W, pady=(0, 10))

        # Contenedor redondeado de la tabla
        self.canvas_tabla_externa = Canvas(self.contenedor, bg="white", highlightthickness=0)
        self.canvas_tabla_externa.pack(fill=BOTH, expand=True)

        self.marco_tabla = Frame(self.canvas_tabla_externa, bg="#F7F7F7")
        self.ventana_marco = self.canvas_tabla_externa.create_window(12, 12, window=self.marco_tabla, anchor=NW)

        self.canvas_tabla_externa.bind("<Configure>", self.ajustar_marco_externo)

        # Encabezados
        self.columnas = ["ID", "Empleado", "Fecha", "Total", "Estado"]
        self.anchos = [7, 28, 25, 18, 18]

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

        self.lbl_periodo = Label(self.contenedor, text="", font=("Arial", 10), bg="white", fg="#777777")
        self.lbl_periodo.pack(anchor=W, pady=10)

        self.controlador.consultar_controller()

    # Tarjetas de resumen
    def dibujar_tarjeta(self, canvas, titulo, valor, color_texto):
        canvas.delete("all")

        ancho = canvas.winfo_width()

        if ancho < 10:
            ancho = 200

        self.rounded_rect(canvas, 2, 2, ancho-2, 103, 20, "#F0F0F4")

        canvas.create_text(20, 28, text=titulo, font=("Arial", 11), fill="#555555", anchor=W)

        canvas.create_text(20, 67, text=valor, font=("Arial", 23, "bold"), fill=color_texto, anchor=W)

    def actualizar_tarjetas(self, event=None):
        self.dibujar_tarjeta(self.tarjeta_total, "Ingresos totales", self.total, self.color)

        self.dibujar_tarjeta(self.tarjeta_activas, "Ventas realizadas", self.cantidad_activas, "#25834D")

        self.dibujar_tarjeta(self.tarjeta_canceladas, "Ventas canceladas", self.cantidad_canceladas, "#D64545")

    # Ajustar dimensiones de la tabla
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

    # Selectores personalizados
    def abrir_filtro(self, tipo):
        if self.lista_filtro is not None and self.lista_filtro.winfo_exists():

            if self.filtro_abierto == tipo:
                self.cerrar_filtro()
                return

            self.cerrar_filtro()

        self.filtro_abierto = tipo

        if tipo == "mes":
            canvas = self.canvas_mes
            opciones = self.meses
            seleccionado = self._mes.get()
        else:
            canvas = self.canvas_anio
            opciones = self.anios
            seleccionado = self._anio.get()

        self.lista_filtro = Frame(self.contenedor, bg="#EEEEEE")

        x = canvas.winfo_rootx() - self.contenedor.winfo_rootx()
        y = canvas.winfo_rooty() - self.contenedor.winfo_rooty() + 48

        self.lista_filtro.place(x=x, y=y, width=canvas.winfo_width(), height=280)

        self.lista_filtro.lift()

        barra = ttk.Scrollbar(self.lista_filtro)
        barra.pack(side=RIGHT, fill=Y)

        lista = Listbox(self.lista_filtro, font=("Arial", 11), bg="#EEEEEE", fg="#161616", selectbackground=self.color, selectforeground="white", relief=FLAT, bd=0, highlightthickness=0, activestyle="none", yscrollcommand=barra.set)

        lista.pack(side=LEFT, fill=BOTH, expand=True, padx=5, pady=5)

        barra.config(command=lista.yview)

        for opcion in opciones:
            lista.insert(END, opcion)

        if seleccionado in opciones:
            posicion = opciones.index(seleccionado)
            lista.selection_set(posicion)
            lista.see(posicion)

        lista.bind("<ButtonRelease-1>", self.elegir_filtro)
        lista.bind("<Return>", self.elegir_filtro)
        lista.bind("<Escape>", self.cerrar_filtro)

        lista.focus_set()

    def elegir_filtro(self, event):
        lista = event.widget

        if lista.curselection():
            valor = lista.get(lista.curselection()[0])

            if self.filtro_abierto == "mes":
                self._mes.set(valor)
                self.canvas_mes.itemconfig(self.texto_mes, text=valor)

            elif self.filtro_abierto == "anio":
                self._anio.set(valor)
                self.canvas_anio.itemconfig(self.texto_anio, text=valor)

            self.cerrar_filtro()
            self.controlador.consultar_controller()

    def cerrar_filtro(self, event=None):
        if self.lista_filtro is not None and self.lista_filtro.winfo_exists():
            self.lista_filtro.destroy()

        self.lista_filtro = None
        self.filtro_abierto = None

    # Mostrar reporte mensual
    def mostrar_reporte(self, ventas, total, activas, canceladas):
        self.total = f"${total:,.2f}"
        self.cantidad_activas = str(activas)
        self.cantidad_canceladas = str(canceladas)

        self.actualizar_tarjetas()
        self.mostrar_tabla(ventas)

        self.lbl_periodo.config(text=f"Periodo: {self._mes.get()} de {self._anio.get()} | {len(ventas)} registros")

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

            fila = fila + 1

        if len(ventas) == 0:
            Label(self.registros, text="No hay ventas registradas en este periodo", font=("Arial", 12), bg="#F7F7F7", fg="#777777").grid(row=0, column=0, columnspan=len(self.columnas), pady=30)

        self.registros.update_idletasks()

        self.canvas_tabla.config(scrollregion=self.canvas_tabla.bbox("all"))
        self.canvas_tabla.yview_moveto(0)

    def generar_pdf(self):
        self.cerrar_filtro()
        self.controlador.generar_pdf_controller()
