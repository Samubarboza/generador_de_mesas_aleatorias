# generador_mesas/persistence/excel_exporter.py

from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from config.settings import generar_numeros_mesa_validos


class ExportadorArchivoExcel:

    @staticmethod
    def exportar_mesas(lista_mesas):
        marca_tiempo = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        nombre_archivo = f"mesas_{marca_tiempo}.xlsx"

        libro = Workbook()
        hoja = libro.active
        hoja.title = "Mesas"

        fuente_titulo = Font(bold=True)
        alineacion = Alignment(horizontal="center")
        borde = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        numeros_mesa = generar_numeros_mesa_validos(len(lista_mesas))

        fila = 1
        ancho_max = 0

        for idx, mesa in enumerate(lista_mesas):
            numero_mesa = numeros_mesa[idx]

            celda = hoja.cell(row=fila, column=1, value=f"Mesa {numero_mesa}")
            celda.font = fuente_titulo
            celda.alignment = alineacion
            celda.border = borde

            ancho_max = max(ancho_max, len(f"Mesa {numero_mesa}"))
            fila += 1

            for persona in mesa:
                celda = hoja.cell(row=fila, column=1, value=persona)
                celda.border = borde
                ancho_max = max(ancho_max, len(persona))
                fila += 1

            fila += 1

        hoja.column_dimensions[get_column_letter(1)].width = ancho_max + 5
        libro.save(nombre_archivo)

        return nombre_archivo
