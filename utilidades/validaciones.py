import re

from utilidades.excepciones import ValidacionError, NotaInvalidaError


class Validador:
    PATRON_CORREO = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"
    PATRON_CODIGO = r"^[A-Za-z]{2,5}-\d{2,4}$"
    PATRON_NOMBRE = r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]+$"

    @staticmethod
    def validar_texto(campo, valor):
        valor = valor.strip()
        if not valor:
            raise ValidacionError(campo, "El campo no puede estar vacío.")
        return valor

    @staticmethod
    def validar_codigo(campo, valor):
        valor = valor.strip().upper()
        if not re.match(Validador.PATRON_CODIGO, valor):
            raise ValidacionError(campo, "Use el formato letras-números, ej: EST-001.")
        return valor

    @staticmethod
    def validar_nombre(valor):
        valor = valor.strip()
        if not re.match(Validador.PATRON_NOMBRE, valor):
            raise ValidacionError("nombre", "Solo se permiten letras y espacios.")
        return valor

    @staticmethod
    def validar_correo(valor):
        valor = valor.strip()
        if not re.match(Validador.PATRON_CORREO, valor):
            raise ValidacionError("correo", "El formato del correo no es válido.")
        return valor

    @staticmethod
    def validar_nota(valor):
        try:
            nota = float(valor)
        except (TypeError, ValueError):
            raise NotaInvalidaError(valor)
        if nota < 0 or nota > 20:
            raise NotaInvalidaError(valor)
        return round(nota, 2)