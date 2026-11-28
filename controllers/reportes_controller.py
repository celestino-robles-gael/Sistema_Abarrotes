from models import reportes_model
from tkinter import messagebox, filedialog
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors


class ReportesController:
    def __init__(self, view):
        self.view = view
        self.ventas = []
        self.total = 0
        self.archivo = None
        self.periodo = None

    def consultar_controller(self):
        self.ventas = []
        self.total = 0
        self.archivo = None
        self.periodo = None

        for row in self.view.tree.get_children():
            self.view.tree.delete(row)

        self.view.total.config(text="Ingresos totales: $0.00")
        self.view.cantidad.config(text="Ventas realizadas: 0")

        try:
            mes = self.view._mes.current() + 1
            anio = int(self.view._anio.get())

            if mes < 1 or anio < 2000 or anio > 2100:
                messagebox.showwarning("Advertencia", "Selecciona un mes y año validos")
                return

        except ValueError:
            messagebox.showwarning("Advertencia", "Ingresa un año valido")
            return

        reporte = reportes_model.ReportesModel(mes, anio)
        ventas = reporte.consultar()

        if ventas is None:
            messagebox.showerror("Error", "No fue posible consultar las ventas")
            return

        self.ventas = ventas
        self.periodo = f"{self.view._mes.get()} {anio}"

        for venta in ventas:
            self.view.tree.insert("", "end", values=venta)
            self.total = self.total + venta[3]

        self.view.total.config(text=f"Ingresos totales: ${self.total:.2f}")
        self.view.cantidad.config(text=f"Ventas realizadas: {len(ventas)}")

        if len(ventas) == 0:
            messagebox.showinfo("Informacion", "No hay ventas registradas en este periodo")

        del reporte

    def generar_pdf_controller(self):
        if not self.ventas:
            messagebox.showwarning("Advertencia", "Consulta primero un reporte con ventas")
            return

        archivo = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("Archivo PDF", "*.pdf")], initialfile=f"Reporte_{self.periodo}.pdf")

        if archivo == "":
            return

        try:
            documento = SimpleDocTemplate(archivo, pagesize=letter)
            estilos = getSampleStyleSheet()
            elementos = []

            elementos.append(Paragraph("SISTEMA DE ABARROTES", estilos["Title"]))
            elementos.append(Paragraph("Reporte mensual de ventas", estilos["Heading2"]))
            elementos.append(Paragraph(f"Periodo: {self.periodo}", estilos["Normal"]))
            elementos.append(Spacer(1, 20))

            datos = [["ID", "Empleado", "Fecha", "Total"]]

            for venta in self.ventas:
                datos.append([str(venta[0]), str(venta[1]), str(venta[2]), f"${venta[3]:.2f}"])

            tabla = Table(datos, colWidths=[40, 180, 140, 90], repeatRows=1)

            tabla.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("ALIGN", (0, 0), (0, -1), "CENTER"),
                ("ALIGN", (3, 1), (3, -1), "RIGHT"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9)
            ]))

            elementos.append(tabla)
            elementos.append(Spacer(1, 20))
            elementos.append(Paragraph(f"Ventas realizadas: {len(self.ventas)}", estilos["Normal"]))
            elementos.append(Paragraph(f"Ingresos totales: ${self.total:.2f}", estilos["Heading2"]))

            documento.build(elementos)

            self.archivo = archivo

            messagebox.showinfo("Informacion", "Reporte PDF generado correctamente")

        except Exception:
            messagebox.showerror("Error", "No fue posible generar el reporte PDF")
