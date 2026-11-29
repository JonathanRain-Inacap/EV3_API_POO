# Clase del dominio: solo guarda los datos del indicador que le sirven a EcoTech.
# No sabe nada de la API ni de Oracle, eso está en services/ y database/.
class Indicador:
    codigo: str
    nombre: str
    unidad_medida: str
    valor: float
    fecha: str

    def __init__(self, codigo="", nombre="", unidad_medida="", valor=0.0, fecha=""):
        self.codigo = codigo
        self.nombre = nombre
        self.unidad_medida = unidad_medida
        self.valor = valor
        self.fecha = fecha

    def estaEnPesos(self):
        # dolar, euro, uf y utm vienen en "Pesos". El ipc viene en "Porcentaje".
        return self.unidad_medida.lower() == "pesos"

    def convertirDesdePesos(self, montoCLP):
        # Ej: 950.000 pesos / 950 (dólar) = 1.000 dólares
        # Si el valor no sirve, no se divide (evita dividir por cero)
        if self.valor is None or self.valor <= 0:
            return None
        return round(montoCLP / self.valor, 2)

    def __str__(self):
        return f"{self.nombre} ({self.codigo}) | Valor: {self.valor} {self.unidad_medida} | Fecha: {self.fecha}"
