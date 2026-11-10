import os
import socket
from datetime import datetime

HOST = os.environ.get("LOGGER_HOST", "0.0.0.0")
PORT = int(os.environ.get("LOGGER_PORT", 9000))
LOG_FILE = os.environ.get("LOG_FILE", "/logs/eventos.log")


def main():
    log_dir = os.path.dirname(LOG_FILE)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, PORT))
    print(f"[LOGGER] Servidor UDP escuchando en {HOST}:{PORT}")

    while True:
        datos, direccion = sock.recvfrom(4096)
        mensaje = datos.decode("utf-8").strip()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        linea = f"[{timestamp}] [{direccion[0]}] {mensaje}"
        print(linea, flush=True)

        if LOG_FILE:
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(linea + "\n")


if __name__ == "__main__":
    main()
