from argparse import ArgumentParser
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import IPv4Address
from pathlib import Path
import secrets
import socket
from urllib.parse import parse_qs, urlsplit
import webbrowser

from .ficha import FichaLocal, normalizar_ficha
from .terceros.qrencoder import QRCode, QRErrorCorrectLevel
from .vistas import offer_page, operator_page, page, plate_page, profile_page

ESTATICOS = Path(__file__).resolve().parent / "estaticos"
ARCHIVOS_ESTATICOS = {
    "/perro.svg": ("perro.svg", "image/svg+xml"),
    "/estilos.css": ("estilos.css", "text/css"),
}


def qr_svg(url):
    code = QRCode(None, QRErrorCorrectLevel.M)
    code.addData(url)
    code.make()
    size = code.getModuleCount()
    cells = " ".join(f"M{x+4} {y+4}h1v1h-1z" for y in range(size) for x in range(size) if code.isDark(y, x))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size+8} {size+8}" '
            f'shape-rendering="crispEdges"><rect width="100%" height="100%" fill="white"/>'
            f'<path fill="black" d="{cells}"/></svg>')

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        target = urlsplit(self.path)
        route = target.path
        query = parse_qs(target.query)
        if route == "/":
            self.respond(200, "text/html", plate_page(self.server.profile_url))
        elif route == "/qr.svg":
            self.respond(200, "image/svg+xml", self.server.qr)
        elif route in ARCHIVOS_ESTATICOS:
            filename, media_type = ARCHIVOS_ESTATICOS[route]
            self.respond(200, media_type, (ESTATICOS / filename).read_text(encoding="utf-8"))
        elif route == "/oferta" and query.get("precio", [""])[0] in ("5000", "7990"):
            self.respond(200, "text/html", offer_page(query["precio"][0]))
        elif route == "/editar" and secrets.compare_digest(query.get("clave", [""])[0].encode(), self.server.demo_key.encode()):
            self.ver_ficha(operador=True)
        elif route == "/m/luna":
            self.ver_ficha()
        else:
            self.respond(404, "text/html", page("Página no encontrada", "<h1>Página no encontrada</h1>"))

    def do_POST(self):
        if self.path != "/editar" or self.headers.get_content_type() != "application/x-www-form-urlencoded":
            self.respond(404, "text/plain", "Ruta no disponible.")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 1 <= length <= 4096:
                raise ValueError
            fields = parse_qs(self.rfile.read(length).decode("utf-8"))
            if not secrets.compare_digest(fields["clave"][0].encode(), self.server.demo_key.encode()):
                self.respond(403, "text/plain", "Acceso restringido a la sesión de prueba.")
                return
            data = normalizar_ficha({name: value[0] for name, value in fields.items()})
        except (KeyError, ValueError):
            self.respond(400, "text/plain", "Revisa los campos de la ficha de prueba.")
            return
        try:
            self.server.ficha.guardar(data)
        except OSError:
            self.respond(503, "text/plain", "No se pudo guardar la ficha de prueba.")
            return
        profile = {key: escape(value) for key, value in data.items()}
        self.respond(200, "text/html", operator_page(profile, self.server.demo_key, saved=True))

    def ver_ficha(self, *, operador=False):
        try:
            profile = {key: escape(value) for key, value in self.server.ficha.leer().items()}
        except (OSError, ValueError, KeyError, TypeError):
            self.respond(503, "text/html", page("Ficha no disponible", "<h1>Ficha no disponible</h1>"))
            return
        representation = operator_page(profile, self.server.demo_key) if operador else profile_page(profile)
        self.respond(200, "text/html", representation)

    def log_message(self, format, *args):
        pass

    def respond(self, status, kind, content):
        payload = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(payload)

def local_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("192.0.2.1", 80))
            return probe.getsockname()[0]
    except OSError:
        return "127.0.0.1"

def main():
    parser = ArgumentParser(description="Prototipo local de la placa QR")
    parser.add_argument("--ip", type=IPv4Address, default=local_ip())
    parser.add_argument("--puerto", type=int, default=8090)
    parser.add_argument("--abrir", action="store_true")
    parser.add_argument("--ficha", type=Path, help="Usa otra ubicación para guardar la ficha local.")
    args = parser.parse_args()
    with ThreadingHTTPServer((str(args.ip), args.puerto), Handler) as server:
        url = f"http://{args.ip}:{server.server_port}"
        server.profile_url = f"{url}/m/luna"
        server.qr = qr_svg(server.profile_url)
        server.demo_key = secrets.token_urlsafe(24)
        server.ficha = FichaLocal(args.ficha)
        print(f"Placa para el facilitador: {url}/", flush=True)
        print(f"Ficha de la mascota: {server.profile_url}", flush=True)
        print(f"Panel privado para esta sesión: {url}/editar?clave={server.demo_key}", flush=True)
        print(f"Tarjetas de precio: {url}/oferta?precio=5000  |  {url}/oferta?precio=7990", flush=True)
        print("Conecta ambos equipos a la misma red. Ctrl+C cierra el prototipo.", flush=True)
        if args.abrir:
            webbrowser.open(f"{url}/")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
