class Calificacion:
    NOTA_MINIMA_APROBATORIA = 13

    def __init__(self, codigo_estudiante, codigo_curso, tipo, nota):
        self._codigo_estudiante = codigo_estudiante
        self._codigo_curso = codigo_curso
        self._tipo = tipo
        self._nota = nota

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
    def tipo(self):
        return self._tipo

    @tipo.setter
    def tipo(self, valor):
        self._tipo = valor

    @property
    def nota(self):
        return self._nota

    @nota.setter
    def nota(self, valor):
        self._nota = valor

    def esta_aprobado(self):
        return self._nota >= Calificacion.NOTA_MINIMA_APROBATORIA

    def estado(self):
        return "Aprobado" if self.esta_aprobado() else "Desaprobado"

    @staticmethod
    def calcular_promedio(calificaciones):
        if not calificaciones:
            return 0.0
        total = sum(c.nota for c in calificaciones)
        return round(total / len(calificaciones), 2)

    def a_diccionario(self):
        return {
            "codigo_estudiante": self._codigo_estudiante,
            "codigo_curso": self._codigo_curso,
            "tipo": self._tipo,
            "nota": self._nota,
        }

    @classmethod
    def desde_diccionario(cls, datos):
        return cls(
            datos["codigo_estudiante"],
            datos["codigo_curso"],
            datos["tipo"],
            datos["nota"],
        )

    def __str__(self):
        return f"{self._codigo_estudiante} - {self._codigo_curso}: {self._nota} ({self.estado()})"