import logging
from getpass import getpass

from models.usuario import Usuario
from database.usuario_repositorio import UsuarioRepositorio
from validaciones import usernameValido, passwordValidaRegistro

# Los errores técnicos se guardan en errores.log (fecha, nivel y mensaje).
# Así el usuario ve un mensaje simple y el detalle queda para revisarlo después.
logging.basicConfig(filename="errores.log", level=logging.ERROR,
                    format="%(asctime)s | %(levelname)s | %(message)s", encoding="utf-8")

# Se corre una vez para crear el usuario que después entra en main.py
print("Registro de usuario - EcoTech Solutions")

username = input("Nombre de usuario: ").strip()
# getpass no muestra lo que se escribe
password = getpass("Contraseña (mínimo 8, con mayúscula, minúscula y número): ")
confirmacion = getpass("Repite la contraseña: ")

if not usernameValido(username):
    print("Usuario no válido: entre 3 y 50 caracteres, solo letras, números o guion bajo.")
elif not passwordValidaRegistro(password):
    print("Contraseña no válida: entre 8 y 72 caracteres, con al menos una mayúscula, una minúscula y un número.")
elif password != confirmacion:
    print("Las contraseñas no coinciden.")
else:
    u = Usuario(username)
    u.generarHash(password)
    if UsuarioRepositorio().insertar(u):
        print("Usuario registrado correctamente.")
