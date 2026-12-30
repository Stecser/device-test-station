"""Sensor client for the PC: asks the Pi sensor server for readings several times.

Config via environment variables:
    SENSOR_HOST     (default "raspberrypi.local")
    SENSOR_PORT     (default 5000)
    SENSOR_TIMEOUT  (seconds, default 3.0)
"""

import json
import os
import socket
import time

READS = 5  # how many readings to request
INTERVAL = 1.0  # seconds between requests

HOST = os.environ.get("SENSOR_HOST", "raspberrypi.local")
PORT = int(os.environ.get("SENSOR_PORT", "5000"))
TIMEOUT = float(os.environ.get("SENSOR_TIMEOUT", "3.0"))


def recv_line(sock: socket.socket, buffer: bytes) -> tuple[bytes, bytes]:
    """Return (one line without b"\\n", leftover bytes after it).

    Raise ConnectionError if the server closes before a full line arrives.
    """
    while b"\n" not in buffer:
        data = sock.recv(1024)
        if not data:
            raise ConnectionError("The server closes before a full line arrives")
        buffer += data
    line, _, rest = buffer.partition(b"\n")
    return (line, rest)


def main() -> None:
    try:
        with socket.create_connection((HOST, PORT), timeout=TIMEOUT) as sock:
            buffer = bytes()
            for _ in range(0, READS):
                sock.sendall(b"read\n")
                line, rest = recv_line(sock, buffer)
                buffer = rest
                data = json.loads(line.decode("utf-8"))
                try:
                    bmp_t, bmp_p, aht_rh, aht_t = (
                        data["bmp_t"],
                        data["bmp_p"],
                        data["aht_rh"],
                        data["aht_t"],
                    )
                    print(
                        f"BMP280 {bmp_t:.2f} C {bmp_p:.2f} hPa | "
                        f"AHT20 {aht_rh:.2f} %RH {aht_t:.2f} C"
                    )
                except KeyError:
                    print(data)
                time.sleep(INTERVAL)

    except TimeoutError:
        print(f"no answer from {HOST}:{PORT} within {TIMEOUT} s")
    except ConnectionError as e:
        print(f"connection problem: {e}")


if __name__ == "__main__":
    main()
