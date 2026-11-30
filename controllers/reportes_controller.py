from models import reportes_model
from tkinter import messagebox, filedialog
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from decimal import Decimal

class ReportesController:
    def __init__(self, view):
        self.view = view
        self.ventas = []
        self.total = Decimal("0.00")
        self.activas = 0
        self.canceladas = 0
        self.archivo = None
        self.periodo = None

    def consultar_controller(self):
        if self.view.empleado[3] != "admin":
            return

        self.ventas = []
        self.total = Decimal("0.00")
        self.activas = 0
        self.canceladas = 0
        self.archivo = None
        self.periodo = None

        self.view.mostrar_reporte([], self.total, self.activas, self.canceladas)

        try:
            mes = self.view.meses.index(self.view._mes.get()) + 1
            anio = int(self.view._anio.get())

            if anio < 2000 or anio > 2100:
                messagebox.showwarning("Advertencia", "Selecciona un mes y año válidos")
                return

        except ValueError:
            messagebox.showwarning("Advertencia", "Selecciona un periodo válido")
            return

        reporte = reportes_model.ReportesModel(mes, anio)
        ventas = reporte.consultar()

        if ventas is None:
            messagebox.showerror("Error", "No fue posible consultar las ventas")
            return

        self.ventas = ventas
        self.periodo = f"{self.view._mes.get()} {anio}"

        for venta in ventas:

            if venta[4] == "activa":
                self.total = self.total + venta[3]
                self.activas = self.activas + 1

            elif venta[4] == "cancelada":
                self.canceladas = self.canceladas + 1

        self.view.mostrar_reporte(self.ventas, self.total, self.activas, self.canceladas)

        del reporte

    def generar_pdf_controller(self):
        if self.view.empleado[3] != "admin":
            return

        if not self.ventas:
            messagebox.showwarning("Advertencia", "No hay ventas registradas en este periodo")
            return

        archivo = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("Archivo PDF", "*.pdf")], initialfile=f"Reporte_{self.periodo}.pdf")

        if archivo == "":
            return

        try:
            documento = SimpleDocTemplate(archivo, pagesize=letter, rightMargin=45, leftMargin=45, topMargin=40, bottomMargin=40)

            estilos = getSampleStyleSheet()
            elementos = []

            color_principal = colors.HexColor("#414184")
            color_secundario = colors.HexColor("#EEEEEE")

            estilos["Title"].textColor = color_principal
            estilos["Heading2"].textColor = color_principal

            elementos.append(Paragraph("EL BARATERO", estilos["Title"]))
            elementos.append(Paragraph("MINISÚPER", estilos["Normal"]))
            elementos.append(Spacer(1, 20))

            elementos.append(Paragraph("Reporte mensual de ventas", estilos["Heading2"]))
            elementos.append(Paragraph(f"Periodo: {self.periodo}", estilos["Normal"]))
            elementos.append(Spacer(1, 20))

            # Resumen de ventas
            resumen = [
                ["Ingresos totales", "Ventas realizadas", "Ventas canceladas"],
                [f"${self.total:,.2f}", str(self.activas), str(self.canceladas)]
            ]

            tabla_resumen = Table(resumen, colWidths=[170, 170, 170])

            tabla_resumen.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), color_principal),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("BACKGROUND", (0, 1), (-1, 1), color_secundario),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 1), (-1, 1), 15),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 12),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 12)
            ]))

            elementos.append(tabla_resumen)
            elementos.append(Spacer(1, 25))

            elementos.append(Paragraph("Detalle de ventas", estilos["Heading2"]))

            # Tabla de ventas
            datos = [["ID", "Empleado", "Fecha", "Total", "Estado"]]

            for venta in self.ventas:
                datos.append([str(venta[0]), str(venta[1]), venta[2].strftime("%d/%m/%Y %H:%M"), f"${venta[3]:.2f}", venta[4].capitalize()])

            tabla = Table(datos, colWidths=[35, 160, 125, 95, 95], repeatRows=1)

            tabla.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), color_principal),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [color_secundario, colors.white]),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("ALIGN", (3, 1), (3, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ("LINEBELOW", (0, -1), (-1, -1), 0.5, color_principal)
            ]))

            for i in range(len(self.ventas)):

                if self.ventas[i][4] == "cancelada":
                    tabla.setStyle(TableStyle([
                        ("TEXTCOLOR", (4, i+1), (4, i+1), colors.HexColor("#D64545"))
                    ]))

                else:
                    tabla.setStyle(TableStyle([
                        ("TEXTCOLOR", (4, i+1), (4, i+1), colors.HexColor("#25834D"))
                    ]))

            elementos.append(tabla)
            elementos.append(Spacer(1, 25))

            elementos.append(Paragraph(f"Ingresos totales: ${self.total:,.2f}", estilos["Heading2"]))
            elementos.append(Paragraph("Las ventas canceladas no se incluyen en los ingresos totales.", estilos["Normal"]))

            documento.build(elementos)

            self.archivo = archivo

            messagebox.showinfo("Información", "Reporte PDF generado correctamente")

        except Exception:
            messagebox.showerror("Error", "No fue posible generar el reporte PDF")
