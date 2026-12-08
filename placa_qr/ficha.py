"""Lectura y escritura de la ficha de ejemplo sin alterar los datos de ejemplo."""

import json
from pathlib import Path
from threading import Lock

RAIZ = Path(__file__).resolve().parent.parent
FICHA_EJEMPLO = RAIZ / "datos" / "ficha_ejemplo.json"
FICHA_LOCAL = RAIZ / ".local" / "ficha.json"
CAMPOS = ("nombre", "especie", "identificacion", "canal")


def normalizar_ficha(data):
    ficha = {}
    for campo in CAMPOS:
        valor = data[campo]
        if not isinstance(valor, str) or not valor.strip() or len(valor.strip()) > 55:
            raise ValueError(f"Campo incorrecto: {campo}")
        ficha[campo] = valor.strip()

    if ficha["especie"] not in ("Perra", "Perro", "Gata", "Gato"):
        raise ValueError("Especie no admitida")
    if ficha["canal"] not in ("Mensaje", "Llamada", "WhatsApp"):
        raise ValueError("Canal no admitido")
    return ficha


class FichaLocal:
    def __init__(self, destino=None):
        self.destino = destino or FICHA_LOCAL
        self.candado = Lock()

    def leer(self):
        archivo = self.destino if self.destino.is_file() else FICHA_EJEMPLO
        datos = json.loads(archivo.read_text(encoding="utf-8"))
        if not isinstance(datos, dict):
            raise ValueError("La ficha debe ser un objeto")
        return normalizar_ficha(datos)

    def guardar(self, ficha):
        contenido = json.dumps(ficha, ensure_ascii=False, indent=2) + "\n"
        with self.candado:
            self.destino.parent.mkdir(parents=True, exist_ok=True)
            temporal = self.destino.with_suffix(".tmp")
            temporal.write_text(contenido, encoding="utf-8")
            temporal.replace(self.destino)
