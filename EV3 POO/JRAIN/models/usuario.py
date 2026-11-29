import bcrypt

# Hash de relleno: se usa cuando el usuario no existe, para que bcrypt igual
# haga el mismo trabajo y la respuesta tarde lo mismo. Así no se puede
# adivinar si un usuario existe midiendo el tiempo.
HASH_FALSO = bcrypt.hashpw(b"relleno-sin-uso", bcrypt.gensalt())

class Usuario:
    id: int
    username: str
    password_hash: str
    autenticado: bool

    def __init__(self, username=""):
        self.id = None
        self.username = username
        self.password_hash = None
        # Nadie parte autenticado. Solo cambia a True si la contraseña coincide.
        self.autenticado = False

    def generarHash(self, password):
        # bcrypt trabaja con bytes, por eso se usa encode("utf-8").
        # gensalt() agrega la "sal": la misma clave da un hash distinto cada vez.
        hash_bytes = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
        # Para guardarlo en Oracle (VARCHAR2) lo pasamos de vuelta a texto
        self.password_hash = hash_bytes.decode("utf-8")

    def verificarPassword(self, password):
        # checkpw compara la clave escrita con el hash que estaba guardado
        if self.password_hash is None:
            return False
        coincide = bcrypt.checkpw(password.encode("utf-8"), self.password_hash.encode("utf-8"))
        self.autenticado = coincide
        return coincide

    def compararConHashFalso(self, password):
        # Siempre retorna False, pero gasta el mismo tiempo que un login real
        bcrypt.checkpw(password.encode("utf-8"), HASH_FALSO)
        return False

    def __str__(self):
        return f"Usuario: {self.username}"
