"""Prueba reproducible de caja negra en loopback. No ejecuta sesiones con personas."""
import csv
from pathlib import Path
import re
import statistics
import subprocess
import sys
import time
from tempfile import TemporaryDirectory
from urllib.parse import urlencode
from urllib.request import Request, urlopen

root = Path(__file__).resolve().parent.parent


def run_trial():
    with TemporaryDirectory() as tmp:
        return run_server(Path(tmp) / "ficha.json")


def run_server(ficha):
    command = [sys.executable, str(root / "servidor.py"), "--ip", "127.0.0.1", "--puerto", "0", "--ficha", str(ficha)]
    with subprocess.Popen(command, stdout=subprocess.PIPE, text=True, encoding="utf-8") as server:
        try:
            base = re.search(r"http://\S+", server.stdout.readline()).group()
            profile = re.search(r"http://\S+", server.stdout.readline()).group()
            panel = re.search(r"http://\S+", server.stdout.readline()).group()
            key = panel.split("=", 1)[1]
            def request(url, expected, data=None):
                body = urlencode(data).encode() if data else None
                with urlopen(Request(url, data=body), timeout=5) as result:
                    if expected not in result.read().decode():
                        raise AssertionError(f"Respuesta inesperada en {url.split('?')[0]}")
            request(base, "Código QR de acceso")
            request(base + "qr.svg", "<svg")
            request(base + "estilos.css", "box-sizing")
            request(base + "perro.svg", "<svg")
            request(profile, "¿Encontraste a")
            request(panel, "Guardar ficha de prueba")
            data = dict(clave=key, nombre="Luna", especie="Perra", identificacion="Collar verde", canal="Llamada")
            request(base + "editar", "La ficha se actualizó", data)
            request(profile, "Abrir contacto · Llamada")
            request(base + "oferta?precio=5000", "$5.000")
            request(base + "oferta?precio=7990", "$7.990")
            times = []
            for _ in range(20):
                start = time.perf_counter()
                request(profile, "Abrir contacto · Llamada")
                times.append((time.perf_counter() - start) * 1000)
            return times
        finally:
            server.terminate()
            server.wait(timeout=5)


def main():
    times = run_trial()
    print(f"20/20 cargas HTTP correctas. Mediana técnica local: {statistics.median(times):.2f} ms.")
    if len(sys.argv) == 2:
        with Path(sys.argv[1]).open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(["ejecucion", "tipo", "resultado", "ms_http"])
            writer.writerows((i, "prueba_tecnica_local", "correcta", f"{elapsed:.2f}") for i, elapsed in enumerate(times, 1))
