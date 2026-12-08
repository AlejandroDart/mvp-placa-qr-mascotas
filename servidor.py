from argparse import ArgumentParser
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import IPv4Address
from pathlib import Path
import json
import socket
import secrets
from threading import Lock
from urllib.parse import parse_qs, urlsplit
import webbrowser

from qrencoder import QRCode, QRErrorCorrectLevel

ROOT = Path(__file__).resolve().parent

STYLE = """
*{box-sizing:border-box}
:root{font-family:system-ui,-apple-system,sans-serif;color:#19362b;background:#f1f5ed}
body{margin:0;padding:28px 16px}
main{max-width:460px;margin:0 auto;padding:28px;background:#fff;border:1px solid #d3dfd2;border-radius:20px}
h1,h2,p{margin:0}h1{font-size:2.1rem;line-height:1.08;letter-spacing:-.03em}
h2{font-size:1.35rem}p+p{margin-top:10px}
.eyebrow{font-weight:700;color:#426150;margin-bottom:10px;font-size:.83rem;letter-spacing:.07em;text-transform:uppercase}
.description{margin-top:12px;color:#3d594c;line-height:1.5}
a.button,button{display:block;width:100%;text-align:center;margin-top:22px;padding:14px;
border:0;border-radius:12px;background:#1b533f;color:white;font:inherit;font-weight:700;text-decoration:none;cursor:pointer}
a:focus-visible,button:focus-visible{outline:3px solid #b56220;outline-offset:4px}
.actions{margin-bottom:16px}
.portrait{display:block;width:100%;border-radius:12px;margin-top:22px}
.pet{margin-top:12px!important}
fieldset{border:0;padding:0;margin:20px 0 0}label{display:block;font-weight:700;margin-top:12px}
input,select{display:block;width:100%;margin-top:5px;padding:10px;font:inherit;background:#f3f7f0;border:1px solid #aac0ae;border-radius:8px;color:inherit}
.feedback{background:#dfedde;padding:10px 12px;border-radius:10px;margin-top:14px}
.lighter{color:#416552}
@media print{body{background:#fff} main{border:1px solid #777;max-width:420px}}
.note{font-size:.87rem;line-height:1.45;color:#4a6455;margin-top:18px}
.pet{background:#dfedde;border-radius:12px;padding:18px;margin-top:22px}
.qr{display:block;width:215px;height:215px;margin:20px auto;image-rendering:pixelated}
.address{overflow-wrap:anywhere;text-align:center;font-size:.85rem}
dialog{border:1px solid #b9cebe;border-radius:18px;max-width:min(380px,calc(100% - 30px));padding:24px;color:#19362b}
dialog::backdrop{background:#17392d99}
"""

def page(title, body):
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{title}</title><style>{STYLE}</style></head><body><main>{body}</main></body></html>"""

def read_profile():
    data = json.loads((ROOT / "ficha.json").read_text(encoding="utf-8"))
    profile = {key: data[key].strip() for key in ("nombre", "especie", "identificacion", "canal")}
    if any(not item or len(item) > 90 for item in profile.values()):
        raise ValueError("Campos vacíos o demasiado largos")
    if profile["canal"] not in ("Mensaje", "Llamada", "WhatsApp"):
        raise ValueError("Canal no admitido")
    return {key: escape(value) for key, value in profile.items()}

def profile_page(profile):
    simulation = {"Llamada": "Llamada simulada", "WhatsApp": "Mensaje de WhatsApp simulado", "Mensaje": "Mensaje simulado"}[profile["canal"]]
    return page("Ficha de mascota", f"""
    <p class="eyebrow">Placa QR para mascotas</p><h1>¿Encontraste a {profile['nombre']}?</h1>
    <p class="description">Usa el canal elegido por su persona responsable.</p>
    <img class="portrait" src="/perro.svg" alt="Ilustración de una perra con collar verde">
    <div class="pet"><h2>{profile['nombre']}</h2><p>{profile['especie']} · {profile['identificacion']}</p></div>
    <div class="actions"><button type="button" id="contacto">Abrir contacto · {profile['canal']}</button></div>
    <p class="note">Prueba académica con datos ficticios. El contacto se simula en esta pantalla.</p>
    <dialog aria-labelledby="titulo-contacto"><h2 id="titulo-contacto">Canal abierto</h2>
    <p class="description">{simulation} para avisar el hallazgo de {profile['nombre']}.</p>
    <form method="dialog"><button>Cerrar</button></form></dialog>
    <script>
    document.querySelector('#contacto').addEventListener('click', () => document.querySelector('dialog').showModal());
    </script>""")

def plate_page(url):
    return page("Placa QR de prueba", f"""
    <p class="eyebrow">Placa de prueba</p><h1>¿Encontraste una mascota?</h1>
    <p class="description">Escanea el código para avisar a su persona responsable.</p>
    <img class="qr" src="/qr.svg" alt="Código QR de acceso a la ficha de la mascota">
    <p class="address">{escape(url)}</p>
    <p class="note">Para medir el escaneo, presenta solo el código y deja que la persona use la cámara de su teléfono.</p>""")

def operator_page(profile, key, saved=False):
    selected = lambda channel: "selected" if profile["canal"] == channel else ""
    feedback = '<p class="feedback" role="status">La ficha se actualizó. Puedes volver a usar el mismo QR.</p>' if saved else ""
    return page("Panel de prueba", f"""
    <p class="eyebrow">Configuración de prueba</p><h1>Editar ficha</h1>
    <p class="description">Usa un nombre ficticio. El canal elegido se muestra en la ficha sin publicar números.</p>
    {feedback}
    <form method="post" action="/editar">
      <input type="hidden" name="clave" value="{escape(key)}">
      <label>Nombre<input name="nombre" value="{profile['nombre']}" required maxlength="55"></label>
      <label>Especie<select name="especie">
      <option {"selected" if profile["especie"]=="Perra" else ""}>Perra</option>
      <option {"selected" if profile["especie"]=="Perro" else ""}>Perro</option>
      <option {"selected" if profile["especie"]=="Gata" else ""}>Gata</option>
      <option {"selected" if profile["especie"]=="Gato" else ""}>Gato</option>
      </select></label>
      <label>Rasgo visible<input name="identificacion" value="{profile['identificacion']}" required maxlength="55"></label>
      <label>Canal público<select name="canal">
      <option {selected('Mensaje')}>Mensaje</option><option {selected('Llamada')}>Llamada</option>
      <option {selected('WhatsApp')}>WhatsApp</option></select></label>
      <button>Guardar ficha de prueba</button>
    </form><p class="note">La ilustración y la dirección del QR se mantienen durante la demo.</p>""")

def offer_page(price):
    amount = "$5.000" if price == "5000" else "$7.990"
    return page("Oferta de prueba", f"""
    <p class="eyebrow">Oferta de prueba · Placa QR</p><h1>{amount} CLP</h1>
    <p class="description">Una placa con acceso a una ficha que puedes actualizar si cambia tu canal de contacto.</p>
    <button id="reserve">Marcar interés en reservar</button>
    <p class="note">Ejercicio académico. El botón simula interés en la sesión, sin cobro ni envío de datos.</p>
    <dialog aria-labelledby="reserva"><h2 id="reserva">Interés marcado</h2>
    <p class="description">Si estás participando en una sesión, el facilitador registrará tu elección mediante un código.</p>
    <form method="dialog"><button>Cerrar</button></form></dialog>
    <script>document.querySelector('#reserve').onclick=()=>document.querySelector('dialog').showModal()</script>""")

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
        elif route == "/perro.svg":
            self.respond(200, "image/svg+xml", (ROOT / "perro.svg").read_text(encoding="utf-8"))
        elif route == "/oferta" and query.get("precio", [""])[0] in ("5000", "7990"):
            self.respond(200, "text/html", offer_page(query["precio"][0]))
        elif route == "/editar" and secrets.compare_digest(query.get("clave", [""])[0].encode(), self.server.demo_key.encode()):
            self.respond(200, "text/html", operator_page(read_profile(), self.server.demo_key))
        elif route == "/m/luna":
            try:
                profile = read_profile()
            except (OSError, ValueError, KeyError, AttributeError, TypeError):
                self.respond(503, "text/html", page("Ficha no disponible", "<h1>Ficha no disponible</h1>"))
            else:
                self.respond(200, "text/html", profile_page(profile))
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
            data = {name: fields[name][0].strip() for name in ("nombre", "especie", "identificacion", "canal")}
            if any(not item or len(item) > 55 for item in data.values()):
                raise ValueError
            if data["especie"] not in ("Perra", "Perro", "Gata", "Gato") or data["canal"] not in ("Mensaje", "Llamada", "WhatsApp"):
                raise ValueError
        except (KeyError, ValueError):
            self.respond(400, "text/plain", "Revisa los campos de la ficha de prueba.")
            return
        with self.server.profile_lock:
            temp = ROOT / ".ficha.tmp"
            temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            temp.replace(ROOT / "ficha.json")
        self.respond(200, "text/html", operator_page({k: escape(v) for k, v in data.items()}, self.server.demo_key, saved=True))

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
    args = parser.parse_args()
    with ThreadingHTTPServer((str(args.ip), args.puerto), Handler) as server:
        url = f"http://{args.ip}:{server.server_port}"
        server.profile_url = f"{url}/m/luna"
        server.qr = qr_svg(server.profile_url)
        server.demo_key = secrets.token_urlsafe(24)
        server.profile_lock = Lock()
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

if __name__ == "__main__":
    main()
