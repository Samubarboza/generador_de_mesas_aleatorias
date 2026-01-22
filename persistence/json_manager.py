# generador_mesas/persistence/json_manager.py

import json
import os
from config.settings import ConfiguracionAplicacion


class AdministradorArchivos:

    @staticmethod
    def cargar_archivo_json(ruta_archivo, valor_por_defecto=None):
        if os.path.exists(ruta_archivo):
            with open(ruta_archivo, "r", encoding="utf-8") as archivo:
                return json.load(archivo)
        return valor_por_defecto if valor_por_defecto is not None else {}

    @staticmethod
    def guardar_archivo_json(ruta_archivo, datos_a_guardar):
        with open(ruta_archivo, "w", encoding="utf-8") as archivo:
            json.dump(datos_a_guardar, archivo, ensure_ascii=False, indent=2)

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
