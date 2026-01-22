# generador_mesas/ui/app.py

import tkinter as tk
from tkinter import filedialog, messagebox
from openpyxl import load_workbook

from persistence.json_manager import AdministradorArchivos
from core.generador_mesas import GeneradorMesasAleatorias
from persistence.excel_exporter import ExportadorArchivoExcel
from persistence.pdf_exporter import ExportadorArchivoPDF


class InterfazGraficoUsuario:
    def __init__(self):
        self.diccionario_nombres = AdministradorArchivos.cargar_nombres_participantes()
        self.generador = GeneradorMesasAleatorias(self.diccionario_nombres)
        self._configurar_ui()

    def _configurar_ui(self):
        self.ventana = tk.Tk()
        self.ventana.title("Generador de mesas aleatorias CodePro")
        self.ventana.geometry("900x600")

        self._crear_seccion_entrada()
        self._crear_seccion_listas()
        self._crear_seccion_botones()
        self._refrescar_listas()

    def _crear_seccion_entrada(self):
        frame = tk.Frame(self.ventana)
        frame.pack(pady=10)

        tk.Label(frame, text="Hombre:").grid(row=0, column=0)
        self.entry_hombre = tk.Entry(frame)
        self.entry_hombre.grid(row=0, column=1)
        tk.Button(frame, text="Agregar", command=self._agregar_hombre).grid(row=0, column=2)

        tk.Label(frame, text="Mujer:").grid(row=1, column=0)
        self.entry_mujer = tk.Entry(frame)
        self.entry_mujer.grid(row=1, column=1)
        tk.Button(frame, text="Agregar", command=self._agregar_mujer).grid(row=1, column=2)

    def _crear_seccion_listas(self):
        frame = tk.Frame(self.ventana)
        frame.pack(expand=True, fill="both")

        self.lista_hombres = tk.Listbox(frame)
        self.lista_mujeres = tk.Listbox(frame)

        self.lista_hombres.pack(side="left", expand=True, fill="both", padx=10)
        self.lista_mujeres.pack(side="right", expand=True, fill="both", padx=10)

    def _crear_seccion_botones(self):
        frame = tk.Frame(self.ventana)
        frame.pack(pady=10)

        botones = [
            ("Guardar nombres", self._guardar),
            ("Generar Excel", self._generar_excel),
            ("Exportar PDF", self._exportar_pdf),
            ("Cargar desde Excel", self._cargar_excel),
            ("Salir", self.ventana.quit),
        ]

        for i, (texto, accion) in enumerate(botones):
            tk.Button(frame, text=texto, command=accion).grid(row=0, column=i, padx=5)

    def _refrescar_listas(self):
        self.lista_hombres.delete(0, tk.END)
        self.lista_mujeres.delete(0, tk.END)

        for h in self.diccionario_nombres["hombres"]:
            self.lista_hombres.insert(tk.END, h)

        for m in self.diccionario_nombres["mujeres"]:
            self.lista_mujeres.insert(tk.END, m)

        self.generador = GeneradorMesasAleatorias(self.diccionario_nombres)

    def _agregar_hombre(self):
        nombre = self.entry_hombre.get().strip()
        if nombre and nombre not in self.diccionario_nombres["hombres"]:
            self.diccionario_nombres["hombres"].append(nombre)
            self.entry_hombre.delete(0, tk.END)
            self._refrescar_listas()

    def _agregar_mujer(self):
        nombre = self.entry_mujer.get().strip()
        if nombre and nombre not in self.diccionario_nombres["mujeres"]:
            self.diccionario_nombres["mujeres"].append(nombre)
            self.entry_mujer.delete(0, tk.END)
            self._refrescar_listas()

    def _guardar(self):
        AdministradorArchivos.guardar_archivo_json(
            "nombres.json", self.diccionario_nombres
        )
        messagebox.showinfo("OK", "Nombres guardados")

    def _generar_excel(self):
        historial = AdministradorArchivos.cargar_historial_mesas_anteriores()
        mesas, historial = self.generador.generar_mesas(historial)

        archivo = ExportadorArchivoExcel.exportar_mesas(mesas)
        AdministradorArchivos.guardar_archivo_json("historial.json", historial)

        messagebox.showinfo("OK", f"Excel generado: {archivo}")

    def _exportar_pdf(self):
        historial = AdministradorArchivos.cargar_historial_mesas_anteriores()
        mesas, historial = self.generador.generar_mesas(historial)

        archivo = ExportadorArchivoPDF.exportar_mesas(mesas)
        AdministradorArchivos.guardar_archivo_json("historial.json", historial)

        messagebox.showinfo("OK", f"PDF generado: {archivo}")

    def _cargar_excel(self):
        ruta = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx")])
        if not ruta:
            return

        wb = load_workbook(ruta, read_only=True)
        ws = wb.active

        hombres, mujeres = [], []

        for fila in ws.iter_rows(min_row=2, values_only=True):
            if fila and fila[0]:
                hombres.append(str(fila[0]).strip())
            if fila and len(fila) > 1 and fila[1]:
                mujeres.append(str(fila[1]).strip())

        self.diccionario_nombres["hombres"] = list(set(hombres))
        self.diccionario_nombres["mujeres"] = list(set(mujeres))
        self._refrescar_listas()

    def ejecutar(self):
        self.ventana.mainloop()
