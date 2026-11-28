from tkinter import *
from tkinter import ttk
from datetime import datetime
from controllers.reportes_controller import ReportesController


class ReportesView:
    def __init__(self, ventana, empleado):
        self.ventana = ventana
        self.empleado = empleado
        self.controlador = ReportesController(self)

        if self.empleado[3] == "admin":
            self.consultar_view()

    def borrarPantalla(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()

    def consultar_view(self):
        self.borrarPantalla()

        Label(self.ventana, text="...::: REPORTE MENSUAL DE VENTAS :::...").pack(pady=20)

        self.frame1 = Frame(self.ventana)
        self.frame1.pack(pady=10)

        Label(self.frame1, text="Mes").grid(row=0, column=0, padx=5, pady=5)

        self._mes = ttk.Combobox(self.frame1, values=["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"], state="readonly", width=15)
        self._mes.grid(row=0, column=1, padx=5)
        self._mes.current(datetime.now().month - 1)

        Label(self.frame1, text="Año").grid(row=0, column=2, padx=5)

        self._anio = Entry(self.frame1, width=10)
        self._anio.grid(row=0, column=3, padx=5)
        self._anio.insert(0, datetime.now().year)

        Button(self.frame1, text="Consultar", command=self.controlador.consultar_controller).grid(row=0, column=4, padx=10)

        self.frame2 = Frame(self.ventana)
        self.frame2.pack(padx=20, pady=15, fill=BOTH, expand=True)

        self.tree = ttk.Treeview(self.frame2, columns=("id", "empleado", "fecha", "total"), show="headings")

        self.tree.heading("id", text="ID Venta")
        self.tree.heading("empleado", text="Empleado")
        self.tree.heading("fecha", text="Fecha")
        self.tree.heading("total", text="Total")

        self.tree.column("id", width=80, anchor=CENTER)
        self.tree.column("empleado", width=200)
        self.tree.column("fecha", width=170, anchor=CENTER)
        self.tree.column("total", width=100, anchor=CENTER)

        self.scroll = ttk.Scrollbar(self.frame2, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.scroll.set)

        self.scroll.pack(side=RIGHT, fill=Y)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)

        self.cantidad = Label(self.ventana, text="Ventas realizadas: 0")
        self.cantidad.pack(pady=5)

        self.total = Label(self.ventana, text="Ingresos totales: $0.00", font=("Arial", 14))
        self.total.pack(pady=5)

        self.frame3 = Frame(self.ventana)
        self.frame3.pack(pady=15)

        Button(self.frame3, text="Generar PDF", width=15, command=self.controlador.generar_pdf_controller).grid(row=0, column=0, padx=10)