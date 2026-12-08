from html import escape


def page(title, body):
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{escape(title)}</title><link rel="stylesheet" href="/estilos.css"></head><body><main>{body}</main></body></html>"""

def profile_page(profile):
    return page("Ficha de mascota", f"""
    <p class="eyebrow">Placa QR para mascotas</p><h1 class="titulo-justificado">¿Encontraste a {profile['nombre']}?</h1>
    <p class="description">Usa el canal elegido por su persona responsable.</p>
    <img class="portrait" src="/perro.svg" alt="Ilustración de una perra con collar verde">
    <div class="pet"><h2>{profile['nombre']}</h2><p>{profile['especie']} · {profile['identificacion']}</p></div>
    <div class="actions"><button type="button" id="contacto">Abrir contacto · {profile['canal']}</button></div>
    <p class="note">Vista previa del canal. No se envían mensajes ni se realizan llamadas desde aquí.</p>
    <dialog aria-labelledby="titulo-contacto"><h2 id="titulo-contacto">Canal seleccionado</h2>
    <p class="description">{profile['canal']} es el canal elegido para avisar del hallazgo de {profile['nombre']}.</p>
    <form method="dialog"><button>Cerrar</button></form></dialog>
    <script>
    document.querySelector('#contacto').addEventListener('click', () => document.querySelector('dialog').showModal());
    </script>""")

def plate_page(url):
    return page("Placa QR para mascotas", f"""
    <p class="eyebrow">Identificación de mascotas</p><h1 class="titulo-justificado">¿Encontraste una mascota?</h1>
    <p class="description">Escanea el código para avisar a su persona responsable.</p>
    <img class="qr" src="/qr.svg" alt="Código QR de acceso a la ficha de la mascota">
    <p class="address">{escape(url)}</p>
    <p class="note">Abre la ficha desde el navegador de tu teléfono.</p>""")

def operator_page(profile, key, saved=False):
    selected = lambda channel: "selected" if profile["canal"] == channel else ""
    feedback = '<p class="feedback" role="status">La ficha se actualizó. Puedes volver a usar el mismo QR.</p>' if saved else ""
    return page("Panel de la ficha", f"""
    <p class="eyebrow">Configuración de la ficha</p><h1>Editar ficha</h1>
    <p class="description">Actualiza los datos de identificación y el canal que aparecerá en la ficha pública.</p>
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
      <button>Guardar cambios</button>
    </form><p class="note">Los cambios se verán al volver a abrir el mismo QR.</p>""")

def offer_page(price):
    amount = "$5.000" if price == "5000" else "$7.990"
    return page("Oferta de prueba", f"""
    <p class="eyebrow">Oferta · Placa QR</p><h1>{amount} CLP</h1>
    <p class="description">Una placa con acceso a una ficha que puedes actualizar si cambia tu canal de contacto.</p>
    <button id="reserve">Marcar interés en reservar</button>
    <p class="note">Puedes indicar tu interés sin pago ni envío de datos personales.</p>
    <dialog aria-labelledby="reserva"><h2 id="reserva">Interés marcado</h2>
    <p class="description">Si estás participando en una sesión, el facilitador registrará tu elección mediante un código.</p>
    <form method="dialog"><button>Cerrar</button></form></dialog>
    <script>document.querySelector('#reserve').onclick=()=>document.querySelector('dialog').showModal()</script>""")
