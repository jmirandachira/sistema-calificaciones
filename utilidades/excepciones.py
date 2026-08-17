class SistemaAcademicoError(Exception):
    def __init__(self, mensaje="Ocurrió un error en el sistema académico"):
        self.mensaje = mensaje
        super().__init__(self.mensaje)


class ValidacionError(SistemaAcademicoError):
    def __init__(self, campo, detalle):
        self.campo = campo
        super().__init__(f"Error de validación en '{campo}': {detalle}")


class NotaInvalidaError(SistemaAcademicoError):
    def __init__(self, nota):
        self.nota = nota
        super().__init__(f"La nota '{nota}' no es válida. Debe estar entre 0 y 20.")


class EstudianteNoEncontradoError(SistemaAcademicoError):
    def __init__(self, codigo):
        self.codigo = codigo
        super().__init__(f"No se encontró un estudiante con el código '{codigo}'.")


class CursoNoEncontradoError(SistemaAcademicoError):
    def __init__(self, codigo):
        self.codigo = codigo
        super().__init__(f"No se encontró un curso con el código '{codigo}'.")


class DatoDuplicadoError(SistemaAcademicoError):
    def __init__(self, valor):
        self.valor = valor
        super().__init__(f"El registro '{valor}' ya existe en el sistema.")


class ArchivoCorruptoError(SistemaAcademicoError):
    def __init__(self, ruta):
        self.ruta = ruta
        super().__init__(f"El archivo '{ruta}' está corrupto o mal formateado.")