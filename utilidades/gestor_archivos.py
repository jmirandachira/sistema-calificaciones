import os
import json
import re

from utilidades.excepciones import ArchivoCorruptoError


class GestorArchivos:
    def __init__(self, directorio="base_datos"):
        self._directorio = directorio

    def _ruta(self, nombre_archivo):
        return os.path.join(self._directorio, nombre_archivo)

    def leer_json(self, nombre_archivo):
        ruta = self._ruta(nombre_archivo)
        if not os.path.exists(ruta):
            return []
        try:
            with open(ruta, "r", encoding="utf-8") as archivo:
                contenido = archivo.read().strip()
                if not contenido:
                    return []
                return json.loads(contenido)
        except json.JSONDecodeError:
            raise ArchivoCorruptoError(ruta)

    def escribir_json(self, nombre_archivo, datos):
        ruta = self._ruta(nombre_archivo)
        with open(ruta, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, indent=2, ensure_ascii=False)

    def agregar_registro(self, nombre_archivo, registro):
        datos = self.leer_json(nombre_archivo)
        datos.append(registro)
        self.escribir_json(nombre_archivo, datos)
        return datos

    def exportar_texto(self, nombre_archivo, contenido):
        ruta = self._ruta(nombre_archivo)
        with open(ruta, "w", encoding="utf-8") as archivo:
            archivo.write(contenido)

    def agregar_linea(self, nombre_archivo, linea):
        ruta = self._ruta(nombre_archivo)
        with open(ruta, "a", encoding="utf-8") as archivo:
            archivo.write(linea + "\n")

    def buscar_en_texto(self, nombre_archivo, patron):
        ruta = self._ruta(nombre_archivo)
        if not os.path.exists(ruta):
            return []
        with open(ruta, "r", encoding="utf-8") as archivo:
            contenido = archivo.read()
        return re.findall(patron, contenido)

    def reemplazar_en_texto(self, nombre_archivo, patron, reemplazo):
        ruta = self._ruta(nombre_archivo)
        if not os.path.exists(ruta):
            return 0
        with open(ruta, "r", encoding="utf-8") as archivo:
            contenido = archivo.read()
        nuevo, cantidad = re.subn(patron, reemplazo, contenido)
        with open(ruta, "w", encoding="utf-8") as archivo:
            archivo.write(nuevo)
        return cantidad