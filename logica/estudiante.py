class Estudiante:
    def __init__(self, codigo, nombre, correo, carrera):
        self._codigo = codigo
        self._nombre = nombre
        self._correo = correo
        self._carrera = carrera

    @property
    def codigo(self):
        return self._codigo

    @codigo.setter
    def codigo(self, valor):
        self._codigo = valor

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = valor

    @property
    def correo(self):
        return self._correo

    @correo.setter
    def correo(self, valor):
        self._correo = valor

    @property
    def carrera(self):
        return self._carrera

    @carrera.setter
    def carrera(self, valor):
        self._carrera = valor

    def a_diccionario(self):
        return {
            "codigo": self._codigo,
            "nombre": self._nombre,
            "correo": self._correo,
            "carrera": self._carrera,
        }

    @classmethod
    def desde_diccionario(cls, datos):
        return cls(
            datos["codigo"],
            datos["nombre"],
            datos["correo"],
            datos["carrera"],
        )

    def __str__(self):
        return f"{self._codigo} - {self._nombre} ({self._carrera})"