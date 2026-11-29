import logging
from getpass import getpass

from models.usuario import Usuario
from services.api_findic import ApiFindic
from database.conexion_bd import ConexionBD
from database.usuario_repositorio import UsuarioRepositorio
from database.indicador_repositorio import IndicadorRepositorio
from validaciones import noVacio, usernameValido, indicadorValido, montoValido, INDICADORES_PERMITIDOS

# Los errores técnicos se guardan en errores.log (fecha, nivel y mensaje).
# Así el usuario ve un mensaje simple y el detalle queda para revisarlo después.
logging.basicConfig(filename="errores.log", level=logging.ERROR,
                    format="%(asctime)s | %(levelname)s | %(message)s", encoding="utf-8")

MAX_INTENTOS = 3


def iniciarSesion():
    # Retorna el Usuario autenticado, o None si se acabaron los intentos
    repo = UsuarioRepositorio()
    for intento in range(1, MAX_INTENTOS + 1):
        print(f"\nInicio de sesión (intento {intento} de {MAX_INTENTOS})")
        username = input("USUARIO: ").strip()
        password = getpass("PASSWORD: ")

        # Primero se valida aquí, antes de ir a la BD
        if not noVacio(username) or not noVacio(password):
            print("El usuario y la contraseña no pueden estar vacíos.")
            continue
        if not usernameValido(username):
            print("Usuario o contraseña incorrectos.")
            continue

        usuario = repo.buscarPorUsername(username)
        if usuario is None:
            # Aunque no exista, comparamos igual para que demore lo mismo
            Usuario().compararConHashFalso(password)
        elif usuario.verificarPassword(password):
            print(f"Bienvenido, {usuario.username}")
            return usuario

        # Mismo mensaje si el usuario no existe o si la clave está mal,
        # así no se puede adivinar qué usuarios hay
        print("Usuario o contraseña incorrectos.")

    return None


def pedirIndicador():
    print(f"Indicadores disponibles: {', '.join(INDICADORES_PERMITIDOS)}")
    codigo = input("Indicador: ").strip().lower()
    if not indicadorValido(codigo):
        print("Ese indicador no está permitido.")
        return None
    return codigo


def consultarIndicador(usuario):
    codigo = pedirIndicador()
    if codigo is None:
        return
    indicador = ApiFindic().obtenerIndicador(codigo, usuario)
    if indicador is None:
        return
    print(indicador)
    if IndicadorRepositorio().insertar(indicador, usuario):
        print("Consulta guardada en el historial.")


def calcularPago(usuario):
    # Usa el valor del día para pasar un pago en pesos a otra moneda
    codigo = pedirIndicador()
    if codigo is None:
        return
    monto = input("Monto del pago en pesos chilenos (CLP): ").strip()
    if not montoValido(monto):
        print("Monto no válido: debe ser un número mayor que 0.")
        return

    indicador = ApiFindic().obtenerIndicador(codigo, usuario)
    if indicador is None:
        return
    # Se verifica que el dato sirva para convertir antes de usarlo
    if not indicador.estaEnPesos():
        print(f"El {indicador.nombre} se mide en {indicador.unidad_medida}, no sirve para convertir pagos.")
        return

    convertido = indicador.convertirDesdePesos(float(monto))
    if convertido is None:
        print("El valor del indicador no permite hacer la conversión.")
        return
    print(indicador)
    print(f"Pago: {float(monto):,.0f} CLP = {convertido:,.2f} {indicador.codigo.upper()}")
    IndicadorRepositorio().insertar(indicador, usuario)


def verHistorial(usuario):
    lista = IndicadorRepositorio().listarPorUsuario(usuario)
    if len(lista) == 0:
        print("Todavía no tienes consultas guardadas.")
    for ind in lista:
        print(ind)


print("EcoTech Solutions - Indicadores económicos (findic.cl)")

# Antes del login se prueba la BD. Si no hay conexión no tiene sentido
# pedir la clave, porque nunca se podría verificar.
prueba = ConexionBD()
hayBD = prueba.conexion is not None
prueba.cerrar()

usuario = None
if hayBD:
    usuario = iniciarSesion()

# Sin usuario autenticado el programa termina aquí y el menú nunca aparece
if not hayBD:
    print("El sistema no puede iniciar sin la base de datos.")
elif usuario is None:
    print("Se agotaron los intentos. Acceso denegado.")
else:
    while True:
        print("\n1. Consultar indicador económico")
        print("2. Calcular pago en moneda extranjera")
        print("3. Ver mi historial de consultas")
        print("0. Salir")
        opcion = input("Opción: ").strip()

        # Por si se escapa algo que no tengamos previsto: avisa y vuelve al menú
        try:
            if opcion == "1":
                consultarIndicador(usuario)
            elif opcion == "2":
                calcularPago(usuario)
            elif opcion == "3":
                verHistorial(usuario)
            elif opcion == "0":
                break
            else:
                print("Opción no válida.")
        except Exception:
            print("Ocurrió un error inesperado. Vuelve a intentarlo.")

print("Programa finalizado.")
