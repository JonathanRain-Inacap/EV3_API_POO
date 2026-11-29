import logging
import oracledb

from database.conexion_bd import ConexionBD
from models.indicador import Indicador

class IndicadorRepositorio:

    def insertar(self, indicador, usuario):
        c = ConexionBD()
        if c.conexion is None:
            return False
        try:
            sql = """INSERT INTO historial_indicadores
                        (codigo_indicador, nombre_indicador, unidad_medida, valor, fecha_indicador, usuario_consulta)
                     VALUES (:codigo, :nombre, :unidad, :valor, :fecha, :usuario)"""
            c.cursor.execute(sql,
                             codigo=indicador.codigo,
                             nombre=indicador.nombre,
                             unidad=indicador.unidad_medida,
                             valor=indicador.valor,
                             fecha=indicador.fecha,
                             usuario=usuario.username)
            c.conexion.commit()
            return True
        except oracledb.DatabaseError as error:
            # El error real de Oracle queda en errores.log, no en la pantalla
            logging.error("Oracle: %s", error)
            c.conexion.rollback()
            print("No se pudo guardar la consulta en la base de datos.")
            return False
        finally:
            c.cerrar()

    def listarPorUsuario(self, usuario):
        # Cada usuario ve solo SUS consultas (filtro con bind :usuario)
        c = ConexionBD()
        lista = []
        if c.conexion is None:
            return lista
        try:
            sql = """SELECT codigo_indicador, nombre_indicador, unidad_medida, valor, fecha_indicador
                     FROM historial_indicadores
                     WHERE usuario_consulta = :usuario
                     ORDER BY fecha_registro DESC"""
            c.cursor.execute(sql, usuario=usuario.username)
            for fila in c.cursor.fetchall():
                # Cada fila (tupla) se transforma en un objeto Indicador
                ind = Indicador(fila[0], fila[1], fila[2], fila[3], fila[4])
                lista.append(ind)
        except oracledb.DatabaseError as error:
            # El error real de Oracle queda en errores.log, no en la pantalla
            logging.error("Oracle: %s", error)
            print("No se pudo leer el historial desde la base de datos.")
        finally:
            c.cerrar()
        return lista
