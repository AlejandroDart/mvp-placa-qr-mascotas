"""Genera un ejemplo sintético para comprobar las reglas de decisión del informe."""
import csv
from pathlib import Path

def main():
    root = Path(__file__).resolve().parent.parent / "evidencia"
    times = [23, 16, 19, 29, 18, 24, 20, 22, 31, 28, 27, 15, 24, 25, 26, 19, 21, 17, 30, 20]
    with (root / "escenario_sintetico.csv").open("w", encoding="utf-8", newline="") as file:
        rows = csv.writer(file, lineterminator="\n")
        rows.writerow(["origen", "serie", "codigo", "precio_clp", "segundos",
                       "canal_correcto", "asistencia", "interes_reserva", "objecion_conectividad"])
        for i, seconds in enumerate(times, 1):
            rows.writerow(["sintetico", "hallazgo", f"S-H{i:02d}", "", seconds, 1, int(i == 20), "", ""])
        for price, reserves, concerns in [(5000, 7, 4), (7990, 4, 4)]:
            for i in range(1, 16):
                rows.writerow(["sintetico", "oferta", f"S-P{price}-{i:02d}", price, "", "", "",
                               int(i <= reserves), int(i > 15 - concerns)])
