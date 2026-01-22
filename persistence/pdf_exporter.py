# generador_mesas/persistence/pdf_exporter.py

from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas

from config.settings import generar_numeros_mesa_validos


class ExportadorArchivoPDF:

    @staticmethod
    def exportar_mesas(lista_mesas):
        marca_tiempo = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        nombre_archivo = f"mesas_{marca_tiempo}.pdf"

        pdf = canvas.Canvas(nombre_archivo, pagesize=A4)
        ancho, alto = A4
        y = alto - 3 * cm

        pdf.setTitle("Mesas")
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawCentredString(ancho / 2, alto - 2 * cm, "Mesas generadas")

        numeros_mesa = generar_numeros_mesa_validos(len(lista_mesas))

        pdf.setFont("Helvetica", 11)

        for idx, mesa in enumerate(lista_mesas):
            numero_mesa = numeros_mesa[idx]

            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(2 * cm, y, f"Mesa {numero_mesa}")
            y -= 0.6 * cm

            pdf.setFont("Helvetica", 11)
            for persona in mesa:
                pdf.drawString(3 * cm, y, f"- {persona}")
                y -= 0.5 * cm

            y -= 0.7 * cm
            if y < 3 * cm:
                pdf.showPage()
                y = alto - 3 * cm
                pdf.setFont("Helvetica", 11)

        pdf.save()
        return nombre_archivo
