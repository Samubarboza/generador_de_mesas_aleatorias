# generador_mesas/config/settings.py

class ConfiguracionAplicacion:
    ARCHIVO_NOMBRES_GUARDADOS = "nombres.json"
    ARCHIVO_HISTORIAL_MESAS = "historial.json"

    # Reglas de composición
    COMPOSICION_MESA_IDEAL = {"hombres": 3, "mujeres": 2}
    COMPOSICION_MESA_ALTERNATIVA = {"hombres": 2, "mujeres": 3}

    CANTIDAD_MAXIMA_PERSONAS_POR_MESA = 5

    # Mesas que NO se deben usar
    MESAS_PROHIBIDAS = {1, 2, 19, 20}


def generar_numeros_mesa_validos(cantidad):
    numeros = []
    numero_actual = 1

    while len(numeros) < cantidad:
        if numero_actual not in ConfiguracionAplicacion.MESAS_PROHIBIDAS:
            numeros.append(numero_actual)
        numero_actual += 1

    return numeros
