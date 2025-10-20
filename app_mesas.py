# tkinter para la interfaz grafica
import tkinter as tk
from tkinter import filedialog, messagebox
# utilidades
import json
import os
import random
from datetime import datetime
# leer y escribir excel
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
# generar pdf
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas


# configuraciones generales, historial, personas por mesa y todo eso
class ConfiguracionAplicacion:
    ARCHIVO_NOMBRES_GUARDADOS = "nombres.json"
    ARCHIVO_HISTORIAL_MESAS = "historial.json"
    COMPOSICION_MESA_IDEAL = {"hombres": 3, "mujeres": 2}
    COMPOSICION_MESA_ALTERNATIVA = {"hombres": 2, "mujeres": 3}
    CANTIDAD_MAXIMA_PERSONAS_POR_MESA = 5


# lleer/guardar json - carga de nombres - carga de historial de mesas previas
class AdministradorArchivos:
    @staticmethod
    def cargar_archivo_json(ruta_archivo, valor_por_defecto=None):
        if os.path.exists(ruta_archivo):
            with open(ruta_archivo, "r", encoding='utf-8') as archivo_abierto:
                return json.load(archivo_abierto)
        return valor_por_defecto or {}

    @staticmethod
    def guardar_archivo_json(ruta_archivo, datos_a_guardar):
        with open(ruta_archivo, "w", encoding='utf-8') as archivo_abierto:
            json.dump(datos_a_guardar, archivo_abierto, ensure_ascii=False, indent=2)

    @staticmethod
    def cargar_nombres_participantes():
        return AdministradorArchivos.cargar_archivo_json(
            ConfiguracionAplicacion.ARCHIVO_NOMBRES_GUARDADOS,
            {"hombres": [], "mujeres": []}
        )

    @staticmethod
    def cargar_historial_mesas_anteriores():
        historial = AdministradorArchivos.cargar_archivo_json(
            ConfiguracionAplicacion.ARCHIVO_HISTORIAL_MESAS,
            []
        )
        return historial if isinstance(historial, list) else []


# generador - recibe nombres, arma mesas evitando repetir el historial, intenta composicion ideal 3(h) 2(m) - balance para que ninguna mujer quede sola
class GeneradorMesasAleatorias:
    def __init__(self, diccionario_nombres):
        self.diccionario_nombres = diccionario_nombres

    def _verificar_es_mujer(self, nombre_persona):
        return nombre_persona in self.diccionario_nombres["mujeres"]

    def _contar_cantidad_mujeres_en_mesa(self, lista_personas_mesa):
        return sum(1 for persona in lista_personas_mesa if self._verificar_es_mujer(persona))

    def _verificar_mesa_ya_existe_en_historial(self, lista_personas_mesa, historial_mesas_anteriores):
        conjunto_personas_mesa = set(lista_personas_mesa)
        return any(set(mesa_anterior) == conjunto_personas_mesa for mesa_anterior in historial_mesas_anteriores)

    def _crear_mesa_con_composicion_especifica(self, lista_hombres_disponibles, lista_mujeres_disponibles, cantidad_hombres_requerida, cantidad_mujeres_requerida):
        if len(lista_hombres_disponibles) < cantidad_hombres_requerida or len(lista_mujeres_disponibles) < cantidad_mujeres_requerida:
            return None
        lista_personas_nueva_mesa = []
        lista_personas_nueva_mesa.extend([lista_mujeres_disponibles.pop() for _ in range(cantidad_mujeres_requerida)])
        lista_personas_nueva_mesa.extend([lista_hombres_disponibles.pop() for _ in range(cantidad_hombres_requerida)])
        lista_personas_nueva_mesa.sort()
        return lista_personas_nueva_mesa

    def _redistribuir_personas_sobrantes_en_mesas_existentes(self, lista_todas_las_mesas, lista_personas_sobrantes):
        for persona_sobrante in lista_personas_sobrantes:
            mesa_con_espacio_disponible = next(
                (mesa for mesa in lista_todas_las_mesas if len(mesa) < ConfiguracionAplicacion.CANTIDAD_MAXIMA_PERSONAS_POR_MESA),
                None
            )
            if mesa_con_espacio_disponible:
                mesa_con_espacio_disponible.append(persona_sobrante)
            else:
                lista_todas_las_mesas.append([persona_sobrante])

    def _balancear_mesas_evitando_mujeres_solitarias(self, lista_todas_las_mesas):
        for mesa_a_evaluar in lista_todas_las_mesas:
            if self._contar_cantidad_mujeres_en_mesa(mesa_a_evaluar) == 1:
                for otra_mesa_disponible in lista_todas_las_mesas:
                    if self._contar_cantidad_mujeres_en_mesa(otra_mesa_disponible) >= 2:
                        mujer_solitaria = next(persona for persona in mesa_a_evaluar if self._verificar_es_mujer(persona))
                        hombre_para_intercambio = next(persona for persona in otra_mesa_disponible if not self._verificar_es_mujer(persona))
                        mesa_a_evaluar.remove(mujer_solitaria)
                        otra_mesa_disponible.remove(hombre_para_intercambio)
                        mesa_a_evaluar.append(hombre_para_intercambio)
                        otra_mesa_disponible.append(mujer_solitaria)
                        break

    def generar_mesas_aleatorias(self, historial_mesas_anteriores):
        lista_hombres_disponibles = self.diccionario_nombres["hombres"].copy()
        lista_mujeres_disponibles = self.diccionario_nombres["mujeres"].copy()
        random.shuffle(lista_hombres_disponibles)
        random.shuffle(lista_mujeres_disponibles)

        lista_todas_las_mesas_generadas = []

        while (len(lista_hombres_disponibles) >= ConfiguracionAplicacion.COMPOSICION_MESA_IDEAL["hombres"] and len(lista_mujeres_disponibles) >= ConfiguracionAplicacion.COMPOSICION_MESA_IDEAL["mujeres"]):
            nueva_mesa_ideal = self._crear_mesa_con_composicion_especifica(
                lista_hombres_disponibles,
                lista_mujeres_disponibles,
                ConfiguracionAplicacion.COMPOSICION_MESA_IDEAL["hombres"],
                ConfiguracionAplicacion.COMPOSICION_MESA_IDEAL["mujeres"]
            )
            if nueva_mesa_ideal and not self._verificar_mesa_ya_existe_en_historial(nueva_mesa_ideal, historial_mesas_anteriores):
                lista_todas_las_mesas_generadas.append(nueva_mesa_ideal)
                historial_mesas_anteriores.append(nueva_mesa_ideal)
            else:
                if nueva_mesa_ideal:
                    lista_mujeres_disponibles.extend(
                        [persona for persona in nueva_mesa_ideal if self._verificar_es_mujer(persona)])
                    lista_hombres_disponibles.extend(
                        [persona for persona in nueva_mesa_ideal if not self._verificar_es_mujer(persona)])
                break

        lista_personas_sobrantes = lista_hombres_disponibles + lista_mujeres_disponibles
        if lista_personas_sobrantes:
            self._redistribuir_personas_sobrantes_en_mesas_existentes(lista_todas_las_mesas_generadas, lista_personas_sobrantes)

        self._balancear_mesas_evitando_mujeres_solitarias(lista_todas_las_mesas_generadas)
        for mesa_a_ordenar in lista_todas_las_mesas_generadas:
            mesa_a_ordenar.sort()
        return lista_todas_las_mesas_generadas, historial_mesas_anteriores


# crea un xml con una hoja mesas
class ExportadorArchivoExcel:
    @staticmethod
    def exportar_mesas_a_excel(lista_mesas_para_exportar):
        marca_tiempo_actual = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        nombre_archivo_excel = f"mesas_{marca_tiempo_actual}.xlsx"

        libro_trabajo_excel = Workbook()
        hoja_trabajo_excel = libro_trabajo_excel.active
        hoja_trabajo_excel.title = "Mesas"

        estilo_fuente_titulo = Font(bold=True)
        alineacion_centrada = Alignment(horizontal="center")
        estilo_borde_celda = Border(left=Side(style="thin"), right=Side(style="thin"), top=Side(style="thin"), bottom=Side(style="thin"))

        numero_fila_actual = 1
        ancho_maximo_columna = 0

        for indice_mesa, lista_personas_mesa in enumerate(lista_mesas_para_exportar, 1):
            celda_titulo_mesa = hoja_trabajo_excel.cell(row=numero_fila_actual, column=1, value=f"Mesa {indice_mesa}")
            celda_titulo_mesa.font = estilo_fuente_titulo
            celda_titulo_mesa.alignment = alineacion_centrada
            celda_titulo_mesa.border = estilo_borde_celda
            ancho_maximo_columna = max(ancho_maximo_columna, len(f"Mesa {indice_mesa}"))
            numero_fila_actual += 1

            for nombre_persona in lista_personas_mesa:
                celda_nombre_persona = hoja_trabajo_excel.cell(row=numero_fila_actual, column=1, value=nombre_persona)
                celda_nombre_persona.border = estilo_borde_celda
                ancho_maximo_columna = max(ancho_maximo_columna, len(str(nombre_persona)))
                numero_fila_actual += 1

            numero_fila_actual += 1

        hoja_trabajo_excel.column_dimensions[get_column_letter(1)].width = ancho_maximo_columna + 5
        libro_trabajo_excel.save(nombre_archivo_excel)
        return nombre_archivo_excel


# genera pdf con titulo y lista de mesas
class ExportadorArchivoPDF:
    @staticmethod
    def exportar_mesas_a_pdf(lista_mesas_para_exportar):
        marca_tiempo_actual = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        nombre_archivo_pdf = f"mesas_{marca_tiempo_actual}.pdf"

        pdf = canvas.Canvas(nombre_archivo_pdf, pagesize=A4)
        ancho_pagina, alto_pagina = A4
        y_posicion = alto_pagina - 3 * cm

        pdf.setTitle("Mesas")
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawCentredString(ancho_pagina / 2, alto_pagina - 2 * cm, "Mesas generadas")

        pdf.setFont("Helvetica", 12)
        for indice_mesa, lista_personas_mesa in enumerate(lista_mesas_para_exportar, 1):
            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(2 * cm, y_posicion, f"Mesa {indice_mesa}")
            y_posicion -= 0.6 * cm

            pdf.setFont("Helvetica", 11)
            for nombre in lista_personas_mesa:
                pdf.drawString(3 * cm, y_posicion, f"- {nombre}")
                y_posicion -= 0.5 * cm

            y_posicion -= 0.7 * cm
            if y_posicion < 3 * cm:
                pdf.showPage()
                y_posicion = alto_pagina - 3 * cm
                pdf.setFont("Helvetica", 12)

        pdf.save()
        return nombre_archivo_pdf


# interfaz - crea ventana principal con 3 secciones - 
class InterfazGraficoUsuario:
    def __init__(self):
        self.diccionario_nombres_participantes = AdministradorArchivos.cargar_nombres_participantes()
        self.generador_mesas = GeneradorMesasAleatorias(self.diccionario_nombres_participantes)
        self.configurar_interfaz_usuario()

    def exportar_mesas_a_pdf(self):
        if not self.diccionario_nombres_participantes["hombres"] and not self.diccionario_nombres_participantes["mujeres"]:
            messagebox.showwarning("Advertencia", "No hay nombres para exportar.")
            return

        historial_mesas_anteriores = AdministradorArchivos.cargar_historial_mesas_anteriores()
        lista_mesas_generadas, historial_actualizado = self.generador_mesas.generar_mesas_aleatorias(historial_mesas_anteriores)

        nombre_archivo_pdf = ExportadorArchivoPDF.exportar_mesas_a_pdf(lista_mesas_generadas)
        AdministradorArchivos.guardar_archivo_json(ConfiguracionAplicacion.ARCHIVO_HISTORIAL_MESAS, historial_actualizado)

        messagebox.showinfo("Éxito", f"Mesas exportadas a PDF correctamente.\nArchivo: {nombre_archivo_pdf}")

    def configurar_interfaz_usuario(self):
        self.ventana_principal = tk.Tk()
        self.ventana_principal.title("Generador de mesas aleatorias CodePro")
        self.ventana_principal.geometry("900x600")
        self.ventana_principal.configure(bg='#28274a')

        self._crear_seccion_entrada_datos()
        self._crear_seccion_listas_participantes()
        self._crear_seccion_botones_principales()
        self.actualizar_contenido_listas_participantes()

    def _crear_seccion_entrada_datos(self):
        marco_entrada_datos = tk.Frame(self.ventana_principal)
        marco_entrada_datos.pack(pady=10)

        tk.Label(marco_entrada_datos, text="Hombre:").grid(row=0, column=0, padx=5)
        self.campo_entrada_hombre = tk.Entry(marco_entrada_datos, width=20)
        self.campo_entrada_hombre.grid(row=0, column=1, padx=5)
        self.campo_entrada_hombre.bind('<Return>', lambda evento: self.agregar_hombre_a_lista())
        tk.Button(marco_entrada_datos, text="Agregar", command=self.agregar_hombre_a_lista).grid(row=0, column=2, padx=5)

        tk.Label(marco_entrada_datos, text="Mujer:").grid(row=1, column=0, padx=5)
        self.campo_entrada_mujer = tk.Entry(marco_entrada_datos, width=20)
        self.campo_entrada_mujer.grid(row=1, column=1, padx=5)
        self.campo_entrada_mujer.bind('<Return>', lambda evento: self.agregar_mujer_a_lista())
        tk.Button(marco_entrada_datos, text="Agregar", command=self.agregar_mujer_a_lista).grid(row=1, column=2, padx=5)

    def _crear_seccion_listas_participantes(self):
        marco_listas_participantes = tk.Frame(self.ventana_principal)
        marco_listas_participantes.pack(pady=10, expand=True, fill='both')

        tk.Label(marco_listas_participantes, text="Hombres", font=('Arial', 12, 'bold')).grid(row=0, column=0)
        tk.Label(marco_listas_participantes, text="Mujeres", font=('Arial', 12, 'bold')).grid(row=0, column=1)

        marco_lista_hombres = tk.Frame(marco_listas_participantes)
        marco_lista_hombres.grid(row=1, column=0, padx=10, sticky='nsew')
        self.lista_visual_hombres = tk.Listbox(marco_lista_hombres)
        barra_desplazamiento_hombres = tk.Scrollbar(marco_lista_hombres, orient='vertical',
                                                    command=self.lista_visual_hombres.yview)
        self.lista_visual_hombres.config(yscrollcommand=barra_desplazamiento_hombres.set)
        self.lista_visual_hombres.pack(side='left', fill='both', expand=True)
        barra_desplazamiento_hombres.pack(side='right', fill='y')

        marco_lista_mujeres = tk.Frame(marco_listas_participantes)
        marco_lista_mujeres.grid(row=1, column=1, padx=10, sticky='nsew')
        self.lista_visual_mujeres = tk.Listbox(marco_lista_mujeres)
        barra_desplazamiento_mujeres = tk.Scrollbar(marco_lista_mujeres, orient='vertical',
                                                    command=self.lista_visual_mujeres.yview)
        self.lista_visual_mujeres.config(yscrollcommand=barra_desplazamiento_mujeres.set)
        self.lista_visual_mujeres.pack(side='left', fill='both', expand=True)
        barra_desplazamiento_mujeres.pack(side='right', fill='y')

        marco_listas_participantes.grid_columnconfigure(0, weight=1)
        marco_listas_participantes.grid_columnconfigure(1, weight=1)
        marco_listas_participantes.grid_rowconfigure(1, weight=1)

    def _crear_seccion_botones_principales(self):
        marco_botones_principales = tk.Frame(self.ventana_principal)
        marco_botones_principales.pack(pady=10)

        lista_configuracion_botones = [
            ("Guardar Nombres", self.guardar_nombres_participantes),
            ("Generar Mesas (Excel)", self.generar_mesas_aleatorias),
            ("Exportar a PDF", self.exportar_mesas_a_pdf),
            ("Cargar desde Excel", self.cargar_nombres_desde_archivo_excel),
            ("Salir", self.ventana_principal.quit)
        ]

        for indice_boton, (texto_boton, comando_boton) in enumerate(lista_configuracion_botones):
            tk.Button(marco_botones_principales, text=texto_boton, command=comando_boton, width=15).grid(row=0, column=indice_boton, padx=5)

    def actualizar_contenido_listas_participantes(self):
        self.lista_visual_hombres.delete(0, tk.END)
        self.lista_visual_mujeres.delete(0, tk.END)
        self.generador_mesas = GeneradorMesasAleatorias(self.diccionario_nombres_participantes)
        for nombre_hombre in self.diccionario_nombres_participantes["hombres"]:
            self.lista_visual_hombres.insert(tk.END, nombre_hombre)
        for nombre_mujer in self.diccionario_nombres_participantes["mujeres"]:
            self.lista_visual_mujeres.insert(tk.END, nombre_mujer)

    def agregar_hombre_a_lista(self):
        nombre_hombre_ingresado = self.campo_entrada_hombre.get().strip()
        if nombre_hombre_ingresado and nombre_hombre_ingresado not in self.diccionario_nombres_participantes["hombres"]:
            self.diccionario_nombres_participantes["hombres"].append(nombre_hombre_ingresado)
            self.campo_entrada_hombre.delete(0, tk.END)
            self.actualizar_contenido_listas_participantes()

    def agregar_mujer_a_lista(self):
        nombre_mujer_ingresado = self.campo_entrada_mujer.get().strip()
        if nombre_mujer_ingresado and nombre_mujer_ingresado not in self.diccionario_nombres_participantes["mujeres"]:
            self.diccionario_nombres_participantes["mujeres"].append(nombre_mujer_ingresado)
            self.campo_entrada_mujer.delete(0, tk.END)
            self.actualizar_contenido_listas_participantes()

    def guardar_nombres_participantes(self):
        AdministradorArchivos.guardar_archivo_json(ConfiguracionAplicacion.ARCHIVO_NOMBRES_GUARDADOS, self.diccionario_nombres_participantes)
        messagebox.showinfo("Guardado", "Nombres guardados correctamente.")

    def generar_mesas_aleatorias(self):
        if not self.diccionario_nombres_participantes["hombres"] and not self.diccionario_nombres_participantes["mujeres"]:
            messagebox.showwarning("Advertencia", "No hay nombres para generar mesas.")
            return

        historial_mesas_anteriores = AdministradorArchivos.cargar_historial_mesas_anteriores()
        lista_mesas_generadas, historial_actualizado = self.generador_mesas.generar_mesas_aleatorias(historial_mesas_anteriores)
        nombre_archivo_exportado = ExportadorArchivoExcel.exportar_mesas_a_excel(lista_mesas_generadas)
        AdministradorArchivos.guardar_archivo_json(ConfiguracionAplicacion.ARCHIVO_HISTORIAL_MESAS, historial_actualizado)
        messagebox.showinfo("Éxito", f"Mesas generadas: {len(lista_mesas_generadas)}\nArchivo: {nombre_archivo_exportado}")

    def cargar_nombres_desde_archivo_excel(self):
        ruta_archivo_seleccionado = filedialog.askopenfilename(
            title="Seleccionar archivo Excel",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        if not ruta_archivo_seleccionado:
            return
        try:
            libro_trabajo_cargado = load_workbook(ruta_archivo_seleccionado, read_only=True)
            hoja_trabajo_activa = libro_trabajo_cargado.active
            lista_hombres_cargados, lista_mujeres_cargadas = [], []
            for fila_datos in hoja_trabajo_activa.iter_rows(min_row=2, values_only=True):
                if not fila_datos:
                    continue
                nombre_hombre_en_fila = fila_datos[0] if len(fila_datos) > 0 else None
                nombre_mujer_en_fila = fila_datos[1] if len(fila_datos) > 1 else None
                if nombre_hombre_en_fila and isinstance(nombre_hombre_en_fila, str):
                    nombre_hombre_procesado = nombre_hombre_en_fila.strip()
                    if nombre_hombre_procesado and nombre_hombre_procesado.lower() != "hombres nombre":
                        lista_hombres_cargados.append(nombre_hombre_procesado)
                if nombre_mujer_en_fila and isinstance(nombre_mujer_en_fila, str):
                    nombre_mujer_procesado = nombre_mujer_en_fila.strip()
                    if nombre_mujer_procesado and nombre_mujer_procesado.lower() != "mujeres nombre":
                        lista_mujeres_cargadas.append(nombre_mujer_procesado)
            self.diccionario_nombres_participantes["hombres"] = list(set(lista_hombres_cargados))
            self.diccionario_nombres_participantes["mujeres"] = list(set(lista_mujeres_cargadas))
            self.actualizar_contenido_listas_participantes()
            messagebox.showinfo("Éxito", f"Cargados {len(lista_hombres_cargados)} hombres y {len(lista_mujeres_cargadas)} mujeres.")
        except Exception as error_carga_archivo:
            messagebox.showerror("Error", f"Error al cargar archivo: {str(error_carga_archivo)}")

    def ejecutar_aplicacion(self):
        self.ventana_principal.mainloop()


# punto de entrada del programa
if __name__ == "__main__":
    aplicacion_generador_mesas = InterfazGraficoUsuario()
    aplicacion_generador_mesas.ejecutar_aplicacion()
