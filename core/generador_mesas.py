# generador_mesas/core/generador_mesas.py

import random
from config.settings import ConfiguracionAplicacion


class GeneradorMesasAleatorias:
    def __init__(self, diccionario_nombres):
        self.diccionario_nombres = diccionario_nombres

    def _es_mujer(self, nombre):    
        return nombre in self.diccionario_nombres["mujeres"]

    def _contar_mujeres(self, mesa):
        return sum(1 for persona in mesa if self._es_mujer(persona))

    def _mesa_existe_en_historial(self, mesa, historial):
        conjunto = set(mesa)
        return any(set(mesa_anterior) == conjunto for mesa_anterior in historial)

    def _crear_mesa(self, hombres, mujeres, cant_h, cant_m):
        if len(hombres) < cant_h or len(mujeres) < cant_m:
            return None

        mesa = []
        mesa.extend([mujeres.pop() for _ in range(cant_m)])
        mesa.extend([hombres.pop() for _ in range(cant_h)])
        mesa.sort()
        return mesa

    def _redistribuir_sobrantes(self, mesas, sobrantes):
        for persona in sobrantes:
            mesa_con_espacio = next(
                (mesa for mesa in mesas if len(mesa) < ConfiguracionAplicacion.CANTIDAD_MAXIMA_PERSONAS_POR_MESA),
                None
            )
            if mesa_con_espacio:
                mesa_con_espacio.append(persona)
            else:
                mesas.append([persona])

    def _corregir_mesas_de_tres(self, mesas):
        mesas_de_3 = [m for m in mesas if len(m) == 3]
        mesas_de_5 = [m for m in mesas if len(m) == 5]

        for mesa_3 in mesas_de_3:
            if not mesas_de_5:
                break

            mesa_5 = mesas_de_5.pop()

            # buscamos alguien que podamos mover sin romper reglas
            for persona in mesa_5:
                es_mujer = self._es_mujer(persona)

                mujeres_en_5 = self._contar_mujeres(mesa_5)
                mujeres_en_3 = self._contar_mujeres(mesa_3)

                # reglas de seguridad
                if es_mujer and mujeres_en_5 <= 2:
                    continue
                if not es_mujer and mujeres_en_3 == 1:
                    continue

                mesa_5.remove(persona)
                mesa_3.append(persona)
                break


    def _balancear_mujeres_solas(self, mesas):
        for mesa in mesas:
            if self._contar_mujeres(mesa) == 1:
                for otra in mesas:
                    if self._contar_mujeres(otra) >= 2:
                        mujer = next(p for p in mesa if self._es_mujer(p))
                        hombre = next(p for p in otra if not self._es_mujer(p))

                        mesa.remove(mujer)
                        otra.remove(hombre)

                        mesa.append(hombre)
                        otra.append(mujer)
                        break
    



    def generar_mesas(self, historial):
        hombres = self.diccionario_nombres["hombres"].copy()
        mujeres = self.diccionario_nombres["mujeres"].copy()

        random.shuffle(hombres)
        random.shuffle(mujeres)

        mesas = []

        while (
            len(hombres) >= ConfiguracionAplicacion.COMPOSICION_MESA_IDEAL["hombres"]
            and len(mujeres) >= ConfiguracionAplicacion.COMPOSICION_MESA_IDEAL["mujeres"]
        ):
            mesa = self._crear_mesa(
                hombres,
                mujeres,
                ConfiguracionAplicacion.COMPOSICION_MESA_IDEAL["hombres"],
                ConfiguracionAplicacion.COMPOSICION_MESA_IDEAL["mujeres"],
            )

            if mesa and not self._mesa_existe_en_historial(mesa, historial):
                mesas.append(mesa)
                historial.append(mesa)
            else:
                if mesa:
                    mujeres.extend([p for p in mesa if self._es_mujer(p)])
                    hombres.extend([p for p in mesa if not self._es_mujer(p)])
                break

        sobrantes = hombres + mujeres
        if sobrantes:
            self._redistribuir_sobrantes(mesas, sobrantes)

        self._corregir_mesas_de_tres(mesas)


        self._balancear_mujeres_solas(mesas)

        for mesa in mesas:
            mesa.sort()

        return mesas, historial
