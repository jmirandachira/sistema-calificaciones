from utilidades.excepciones import ValidacionError


class Asistencia:
    ESTADOS_VALIDOS = ("Presente", "Tardanza", "Ausente")

    def __init__(self, codigo_estudiante, codigo_curso, fecha, estado):
        self._codigo_estudiante = codigo_estudiante
        self._codigo_curso = codigo_curso
        self._fecha = fecha
        self._estado = estado

    @property
    def codigo_estudiante(self):
        return self._codigo_estudiante

    @codigo_estudiante.setter
    def codigo_estudiante(self, valor):
        self._codigo_estudiante = valor

    @property
    def codigo_curso(self):
        return self._codigo_curso

    @codigo_curso.setter
    def codigo_curso(self, valor):
        self._codigo_curso = valor

    @property
    def fecha(self):
        return self._fecha

    @fecha.setter
    def fecha(self, valor):
        self._fecha = valor

    @property
    def estado(self):
        return self._estado

    def actualizar_estado(self, nuevo_estado):
        if nuevo_estado not in Asistencia.ESTADOS_VALIDOS:
            raise ValidacionError("estado", f"Estado no válido: {nuevo_estado}.")
        self._estado = nuevo_estado

    @staticmethod
    def calcular_porcentaje(asistencias):
        if not asistencias:
            return 0.0
        asistio = sum(1 for a in asistencias if a.estado != "Ausente")
        return round(asistio / len(asistencias) * 100, 2)

    def a_diccionario(self):
        return {
            "codigo_estudiante": self._codigo_estudiante,
            "codigo_curso": self._codigo_curso,
            "fecha": self._fecha,
            "estado": self._estado,
        }

    @classmethod
    def desde_diccionario(cls, datos):
        return cls(
            datos["codigo_estudiante"],
            datos["codigo_curso"],
            datos["fecha"],
            datos["estado"],
        )

    def __str__(self):
        return f"{self._fecha} - {self._codigo_estudiante} ({self._estado})"