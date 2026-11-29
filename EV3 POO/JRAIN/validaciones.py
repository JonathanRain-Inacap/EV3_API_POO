import math

# Lista blanca: la guía solo permite estos indicadores
INDICADORES_PERMITIDOS = ["dolar", "euro", "uf", "utm", "ipc"]

def noVacio(texto):
    # strip() saca los espacios. "   " no cuenta como dato.
    return texto is not None and len(texto.strip()) > 0

def usernameValido(username):
    # Entre 3 y 50 caracteres, solo letras, números o guion bajo
    if not noVacio(username) or len(username) < 3 or len(username) > 50:
        return False
    for letra in username:
        if not (letra.isalnum() or letra == "_"):
            return False
    return True

def passwordValidaRegistro(password):
    # Mínimo 8. Máximo 72 bytes porque bcrypt no usa lo que pase de ahí.
    if not noVacio(password) or len(password) < 8 or len(password.encode("utf-8")) > 72:
        return False
    # Además debe tener al menos una mayúscula, una minúscula y un número
    tieneMayuscula = False
    tieneMinuscula = False
    tieneNumero = False
    for letra in password:
        if letra.isupper():
            tieneMayuscula = True
        elif letra.islower():
            tieneMinuscula = True
        elif letra.isdigit():
            tieneNumero = True
    return tieneMayuscula and tieneMinuscula and tieneNumero

def indicadorValido(codigo):
    # Si no está en la lista, ni siquiera se llama a la API.
    # Así nadie puede meter algo como "dolar/../otra-cosa" en la URL.
    return codigo in INDICADORES_PERMITIDOS

def montoValido(texto):
    try:
        monto = float(texto)
    except ValueError:
        return False
    # float() acepta "nan" e "inf", por eso se revisa con isfinite
    return math.isfinite(monto) and monto > 0 and monto <= 1000000000000
