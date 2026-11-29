import os
import logging
import oracledb

class ConexionBD:
    def __init__(self):
        # Partimos en None para que existan aunque falle la conexión
        self.conexion = None
        self.cursor = None

        user = os.environ.get("ORACLE_USER")
        password = os.environ.get("ORACLE_PASSWORD")
        dsn = os.environ.get("ORACLE_DSN")

        if not user or not password or not dsn:
            print("Faltan las variables de entorno de Oracle (ORACLE_USER, ORACLE_PASSWORD, ORACLE_DSN).")
            return

        try:
            self.conexion = oracledb.connect(user=user, password=password, dsn=dsn)
            self.cursor = self.conexion.cursor()
        except oracledb.DatabaseError as error:
            logging.error("No se pudo conectar a Oracle: %s", error)
            # No mostramos el error de Oracle porque trae datos internos (usuario, servidor, etc.)
            self.conexion = None
            print("No se pudo conectar a la base de datos. Revisa que Oracle esté encendido.")

    def cerrar(self):
        # Se cierra primero el cursor y después la conexión, solo si existen
        if self.cursor:
            self.cursor.close()
        if self.conexion:
            self.conexion.close()
