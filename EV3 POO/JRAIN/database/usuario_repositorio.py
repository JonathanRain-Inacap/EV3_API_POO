import logging
import oracledb

from database.conexion_bd import ConexionBD
from models.usuario import Usuario

class UsuarioRepositorio:

    def buscarPorUsername(self, username):
        # Retorna un objeto Usuario con su hash, o None si no existe
        c = ConexionBD()
        if c.conexion is None:
            return None
        try:
            # :uname es una variable bind. Oracle recibe el dato aparte del SQL,
            # así que escribir ' OR '1'='1 no cambia la consulta.
            sql = "SELECT id_usuario, username, password_hash FROM usuario_sistema WHERE username = :uname"
            c.cursor.execute(sql, uname=username)
            fila = c.cursor.fetchone()
            if fila is None:
                return None
            u = Usuario()
            u.id = fila[0]
            u.username = fila[1]
            u.password_hash = fila[2]
            return u
        except oracledb.DatabaseError as error:
            # El error real de Oracle queda en errores.log, no en la pantalla
            logging.error("Oracle: %s", error)
            print("Error al consultar el usuario en la base de datos.")
            return None
        finally:
            c.cerrar()

    def insertar(self, usuario):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            sql = "INSERT INTO usuario_sistema (username, password_hash) VALUES (:uname, :passh)"
            c.cursor.execute(sql, uname=usuario.username, passh=usuario.password_hash)
            c.conexion.commit()
            return True
        except oracledb.DatabaseError as error:
            # El error real de Oracle queda en errores.log, no en la pantalla
            logging.error("Oracle: %s", error)
            # Si algo falla, se deshace lo que se alcanzó a hacer
            c.conexion.rollback()
            print("No se pudo registrar el usuario (puede que ese nombre ya exista).")
            return False
        finally:
            c.cerrar()
