class Curso:
    def __init__(self, codigo, nombre, creditos, docente, nombre_corto=""):
        self._codigo = codigo
        self._nombre = nombre
        self._creditos = creditos
        self._docente = docente
        self._nombre_corto = nombre_corto or nombre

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
    def creditos(self):
        return self._creditos

    @creditos.setter
    def creditos(self, valor):
        self._creditos = valor

    @property
    def docente(self):
        return self._docente

    @docente.setter
    def docente(self, valor):
        self._docente = valor
    
    @property
    def nombre_corto(self):
        return self._nombre_corto

    @nombre_corto.setter
    def nombre_corto(self, valor):
        self._nombre_corto = valor

    def a_diccionario(self):
        return {
            "codigo": self._codigo,
            "nombre": self._nombre,
            "nombre_corto": self._nombre_corto,
            "creditos": self._creditos,
            "docente": self._docente,
        }

    @classmethod
    def desde_diccionario(cls, datos):
        return cls(
            datos["codigo"],
            datos["nombre"],
            datos["creditos"],
            datos["docente"],
            datos.get("nombre_corto", ""),
        )

    def __str__(self):
        return f"{self._codigo} - {self._nombre_corto}"