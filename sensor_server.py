"""Sensor server for the Pi: answers 'read' with one JSON line of sensor readings.

Protocol (newline-delimited, UTF-8):
    client -> server:  b"read\n"
    server -> client:  b'{"bmp_t": 23.45, "bmp_p": 997.52, "aht_rh": 42.17, "aht_t": 23.4}\n'
    any other command: b'{"error": "unknown command: <cmd>"}\n'

Config via environment variables:
    SENSOR_HOST  (default "0.0.0.0")
    SENSOR_PORT  (default 5000)
"""

import json
import os
import socket
import threading
import signal

from smbus2 import SMBus

from aht20_read import read_aht20
from bmp280_read import BUS_NUMBER, read_bmp280

HOST = os.environ.get("SENSOR_HOST", "0.0.0.0")  # default if the variable is not set
PORT = int(os.environ.get("SENSOR_PORT", "5000"))  # default if the variable is not set

bus_lock = threading.Lock()

stop_event = threading.Event()

active_threads = []


def read_all(bus: SMBus) -> dict:
    """Read both sensors and return one flat dict with rounded values."""
    temperature, pressure = read_bmp280(bus)
    aht20readings = read_aht20(bus)
    return {
        "bmp_t": round(temperature, 2),
        "bmp_p": round(pressure, 2),
        "aht_rh": round(aht20readings.humidity, 2),
        "aht_t": round(aht20readings.temperature, 2),
    }


def send_json(conn, obj):
    conn.sendall((json.dumps(obj) + "\n").encode("utf-8"))


def handle_client(conn: socket.socket, bus: SMBus) -> None:
    """Serve one client until it closes the connection."""
    with conn:
        conn.settimeout(3.0)
        buffer = b""
        while not stop_event.is_set():
            try:
                data = conn.recv(1024)
            except TimeoutError:
                continue
            buffer += data
            if not data:
                break
            while b"\n" in buffer:
                bytemsg, _, buffer = buffer.partition(b"\n")
                msg = bytemsg.decode("utf-8").strip()
                match msg:
                    case "read":
                        with bus_lock:
                            readings = read_all(bus)
                        send_json(conn, readings)
                    case _:
                        send_json(conn, {"error": f"unknown command: {msg}"})


def request_stop(signum, frame) -> None:
    """Signal handler: only ask the main loop to finish."""
    print(f"got {signal.Signals(signum).name}")
    stop_event.set()


def main() -> None:
    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    with SMBus(BUS_NUMBER) as bus:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
            srv.bind((HOST, PORT))
            srv.settimeout(3.0)
            srv.listen()
            print(f"Listening on {HOST}:{PORT}")
            while not stop_event.is_set():
                try:
                    conn, _ = srv.accept()
                except TimeoutError:
                    continue
                handlethread = threading.Thread(target=handle_client, args=(conn, bus))
                handlethread.start()
                active_threads[:] = [t for t in active_threads if t.is_alive()]
                active_threads.append(handlethread)
        for thread in active_threads:
            thread.join()
    print("server stopped")


if __name__ == "__main__":
    main()
