<p align="center">
  <img src="docs/portada.svg" alt="Placa QR para mascotas: un prototipo académico con una ficha editable" width="100%">
</p>

<h1 align="center">Placa QR para mascotas</h1>

<p align="center">
  <a href="#puesta-en-marcha">Puesta en marcha</a> ·
  <a href="#recorrido-de-la-demo">Recorrido de la demo</a> ·
  <a href="#estructura-del-repositorio">Código</a> ·
  <a href="#verificación-y-evidencia">Evidencia</a>
</p>

<p align="justify">Una persona que encuentra una mascota escanea la placa con la cámara del teléfono y accede a una ficha de contacto. Su responsable puede cambiar el canal desde un panel y <strong>seguir usando el mismo QR</strong>. La aplicación funciona en una red local con Python 3 y su biblioteca estándar.</p>

## Recorrido de la demo

<table>
  <tr>
    <th scope="col">1. Escanear la placa</th>
    <th scope="col">2. Consultar la ficha</th>
    <th scope="col">3. Actualizar los datos</th>
  </tr>
  <tr>
    <td align="center"><img src="docs/demo/placa-qr.png" width="205" alt="Pantalla con el código QR de prueba"></td>
    <td align="center"><img src="docs/demo/ficha-luna.png" width="205" alt="Ficha móvil de Luna y botón de contacto"></td>
    <td align="center"><img src="docs/demo/panel.png" width="205" alt="Panel de edición de la ficha"></td>
  </tr>
  <tr>
    <td align="justify">La cámara abre la ficha sin instalar una app.</td>
    <td align="justify">El botón muestra una vista previa del canal elegido.</td>
    <td align="justify">El mismo código muestra el canal o rasgo actualizado.</td>
  </tr>
</table>

<p align="justify">La demo también incluye <a href="docs/oferta-7990.png">tarjetas de oferta</a> de <strong>$5.000 y $7.990 CLP</strong> para registrar interés en una sesión, sin cobro ni envío de datos.</p>

## Puesta en marcha

<div align="justify">

1. Descarga el proyecto con **Code → Download ZIP** o clónalo con Git.
2. En la carpeta del proyecto, ejecuta:

   ```sh
   python3 servidor.py --abrir
   ```

   En macOS también puedes abrir `Iniciar.command`. En Windows, usa `py -3 servidor.py --abrir`.
3. Conecta el computador y el teléfono a la **misma Wi-Fi privada**. Escanea el QR que genera la app. El de las capturas corresponde a otra ejecución.
4. En la terminal encontrarás los enlaces del panel y de las ofertas. Cambia el canal en el panel, guarda y vuelve a escanear la placa para confirmar el cambio. Para terminar, usa **Ctrl+C**.

</div>

<blockquote>
<p align="justify">La app es un prototipo local. La ficha de ejemplo permite recorrer el flujo sin publicar teléfonos. El MVP no envía mensajes ni tramita pagos. Los cambios se guardan en <code>.local/ficha.json</code>.</p>
</blockquote>

## Estructura del repositorio

| Carpeta | Qué contiene |
| --- | --- |
| [`placa_qr/`](placa_qr/) | Servidor, pantallas, almacenamiento local, estilos y generador de QR. |
| [`datos/`](datos/) | Ficha de ejemplo que se carga al iniciar. |
| [`scripts/`](scripts/) | Verificación técnica de la aplicación. |
| [`evidencia/`](evidencia/) | Mediciones HTTP e instrumento de campo. |
| [`docs/`](docs/) | Capturas y recursos visuales del README. |

<p align="justify">Los archivos <code>servidor.py</code> y <code>verificar.py</code> en la raíz conservan los comandos citados en el informe.</p>

## Verificación y evidencia

```sh
python3 verificar.py nueva_prueba.csv
```

<div align="justify">

- **[Pruebas técnicas](evidencia/pruebas_tecnicas.csv):** 20 solicitudes HTTP registradas. El verificador comprueba la ficha, la edición con la misma URL y las tarjetas de oferta.
- **[Registro de campo](evidencia/Registro.txt):** plantilla vacía para las sesiones con participantes.

</div>

<p align="justify">El archivo técnico mide respuestas del servidor local. Para una prueba con personas se utiliza un registro de campo independiente. El módulo generador de QR conserva su <a href="placa_qr/terceros/LICENCIA-QR.txt">licencia MIT</a>.</p>
