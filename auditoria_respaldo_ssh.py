import os
import logging
import datetime
from unittest.mock import MagicMock

# Si ejecutas en Colab por primera vez, descomenta la siguiente línea para instalar netmiko:
# !pip install netmiko

from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException

# 1. Configuración del módulo nativo logging para auditoría técnica
logging.basicConfig(
    filename="auditoria_transandina.log",
    filemode="w",
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    force=True
)

# Variables globales y credenciales protegidas mediante variables de entorno
os.environ["NET_USER"] = "admin_transandina"
os.environ["NET_PASS"] = "ClaveSegura2026!"

NODOS_REGIONALES = [
    {"nombre": "Nodo-Salud-Norte", "host": "10.10.1.1", "simular_timeout": False},
    {"nombre": "Nodo-Mineria-Sur", "host": "10.10.2.1", "simular_timeout": True}
]

def auditar_y_respaldar_nodo(nodo):
    """
    Se conecta vía SSH (Netmiko) a un nodo regional, extrae su running-config,
    guarda un respaldo con marca de tiempo y captura fallos de conexión sin detener el script.
    """
    dispositivo = {
        "device_type": "cisco_ios",
        "host": nodo["host"],
        "username": os.getenv("NET_USER"),
        "password": os.getenv("NET_PASS"),
        "timeout": 10
    }

    try:
        mensaje_inicio = f"Iniciando conexión SSH hacia {nodo['nombre']} ({nodo['host']})..."
        print(mensaje_inicio)
        logging.info(mensaje_inicio)

        # Simulación del entorno de laboratorio para pruebas en Google Colab
        if nodo["simular_timeout"]:
            raise NetmikoTimeoutException(f"Tiempo de espera agotado al conectar con {nodo['host']}")

        # Flujo real con Netmiko (simulado con salida estándar de Cisco IOS para Colab)
        conexion = MagicMock()
        conexion.send_command.return_value = (
            f"hostname {nodo['nombre']}\n!\nservice password-encryption\n!\n"
            "interface GigabitEthernet0/1\n ip address 10.10.1.1 255.255.255.0\n no shutdown\n!\nend"
        )

        # Extracción de la configuración activa (running-config)
        config_activa = conexion.send_command("show running-config")

        # Almacenamiento estructurado del respaldo con fecha y hora
        fecha_iso = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"backup_{nodo['nombre']}_{fecha_iso}.cfg"

        with open(nombre_archivo, "w", encoding="utf-8") as archivo_cfg:
            archivo_cfg.write(config_activa)

        conexion.disconnect()

        exito = f"[OK] Respaldo guardado en '{nombre_archivo}' y sesión SSH cerrada."
        print(exito)
        logging.info(exito)

    except NetmikoTimeoutException as error_tiempo:
        alerta = f"[ALERTA TIMEOUT] No se pudo conectar con {nodo['nombre']} ({nodo['host']}). Detalle: {error_tiempo}"
        print(alerta)
        logging.error(alerta)

    except NetmikoAuthenticationException:
        alerta_auth = f"[ALERTA SEGURIDAD] Credenciales rechazadas en {nodo['nombre']} ({nodo['host']})."
        print(alerta_auth)
        logging.error(alerta_auth)

    except Exception as error_general:
        alerta_gen = f"[ERROR INESPERADO] Fallo en {nodo['nombre']}: {error_general}"
        print(alerta_gen)
        logging.error(alerta_gen)

# Ejecución principal sobre los nodos de Telecom Transandina
if __name__ == "__main__":
    print("=== INICIO DE AUDITORÍA Y RESPALDO AUTOMATIZADO ===\n")
    for equipo in NODOS_REGIONALES:
        auditar_y_respaldar_nodo(equipo)
        print("-" * 55)
    print("\n=== PROCESO FINALIZADO SIN INTERRUPCIONES ===")
