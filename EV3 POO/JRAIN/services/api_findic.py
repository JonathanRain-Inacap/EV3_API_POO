import logging
import requests

from models.indicador import Indicador

# Se cambió de mindicador.cl a findic.cl porque mindicador estaba caído.
# findic entrega el JSON con la misma estructura, así que el resto del código no cambia.
URL_BASE = "https://findic.cl/api"
TIMEOUT = 10

class ApiFindic:

    def obtenerIndicador(self, codigo, usuario):
        # Control de acceso: si el usuario no inició sesión, no se llama a la API
        if usuario is None or not usuario.autenticado:
            print("Debes iniciar sesión para consultar indicadores.")
            return None

        url = f"{URL_BASE}/{codigo}"

        try:
            # PASO 1: pedir los datos con un tiempo máximo de espera
            respuesta = requests.get(url, timeout=TIMEOUT)
            # PASO 2: si vino 404, 500, etc., esto lanza HTTPError y saltamos al except
            respuesta.raise_for_status()
            # PASO 3: pasar el JSON a un diccionario de Python
            dato = respuesta.json()

            # PASO 4: sacar solo lo que necesitamos.
            # Con corchetes, si falta una clave sale KeyError y lo capturamos abajo.
            serie = dato["serie"]
            if len(serie) == 0:
                raise ValueError("serie vacía")
            # La serie viene ordenada del más nuevo al más antiguo, el [0] es el de hoy
            ultimo = serie[0]

            valor = ultimo["valor"]
            if not isinstance(valor, (int, float)) or valor <= 0:
                raise ValueError("valor no numérico")

            indicador = Indicador()
            indicador.codigo = dato["codigo"]
            indicador.nombre = dato["nombre"]
            indicador.unidad_medida = dato["unidad_medida"]
            indicador.valor = float(valor)
            # findic manda la fecha como "2026-11-26". El [:10] asegura ese formato
            # aunque algún día venga con hora ("2026-11-26T03:00:00")
            indicador.fecha = ultimo["fecha"][:10]
            return indicador

        except requests.exceptions.Timeout:
            # Al usuario un mensaje simple. El detalle técnico va al archivo errores.log
            logging.error("Timeout al consultar %s", url)
            print("findic.cl se demoró demasiado en responder. Intenta más tarde.")
        except requests.exceptions.ConnectionError:
            logging.error("Sin conexión al consultar %s", url)
            print("No hay conexión con findic.cl. Revisa tu internet.")
        except requests.exceptions.HTTPError as error:
            # El código HTTP se saca de la misma excepción (error.response),
            # así no dependemos de la variable respuesta de más arriba
            estado = error.response.status_code
            logging.error("HTTP %s al consultar %s", estado, url)
            if estado == 404:
                print("El indicador no existe en el servicio.")
            elif estado == 429:
                print("Se hicieron demasiadas consultas seguidas. Espera un momento.")
            elif estado >= 500:
                print("El servicio de indicadores está caído. Intenta más tarde.")
            else:
                print("El servicio rechazó la consulta.")
        except (ValueError, KeyError) as error:
            # Va ANTES de RequestException porque el error de JSON de requests
            # es ValueError y RequestException a la vez, y queremos este mensaje.
            # ValueError: la respuesta no era JSON o el valor no sirve
            # KeyError: faltaba alguna clave que esperábamos
            logging.error("Formato inesperado desde %s: %s", url, repr(error))
            print("La respuesta del servicio no vino en el formato esperado.")
        except requests.exceptions.RequestException as error:
            # Cualquier otro problema de requests
            logging.error("Error de requests: %s", type(error).__name__)
            print("Ocurrió un problema al consultar el servicio de indicadores.")

        return None
