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

Una persona que encuentra una mascota escanea la placa con la cámara del teléfono y accede a una ficha de contacto. Su responsable puede cambiar el canal desde un panel y **seguir usando el mismo QR**. La aplicación funciona en una red local con Python 3 y su biblioteca estándar.

## Recorrido de la demo

<table>
  <tr>
    <th scope="col">1. Escanear la placa</th>
    <th scope="col">2. Consultar la ficha</th>
    <th scope="col">3. Actualizar los datos</th>
  </tr>
  <tr>
    <td align="center"><img src="docs/placa.png" width="205" alt="Pantalla con el código QR de prueba"></td>
    <td align="center"><img src="docs/ficha.png" width="205" alt="Ficha móvil de Luna y botón de contacto"></td>
    <td align="center"><img src="docs/panel.png" width="205" alt="Panel de edición de la ficha"></td>
  </tr>
  <tr>
    <td>La cámara abre la ficha sin instalar una app.</td>
    <td>El botón confirma el canal de contacto simulado.</td>
    <td>El mismo código muestra el canal o rasgo actualizado.</td>
  </tr>
</table>

La demo también incluye [tarjetas de oferta](docs/oferta-7990.png) de **$5.000 y $7.990 CLP** para registrar interés en una sesión, sin cobro ni envío de datos.

## Puesta en marcha

1. Descarga el proyecto con **Code → Download ZIP** o clónalo con Git.
2. En la carpeta del proyecto, ejecuta:

   ```sh
   python3 servidor.py --abrir
   ```

   En macOS también puedes abrir `Iniciar.command`. En Windows, usa `py -3 servidor.py --abrir`.
3. Conecta el computador y el teléfono a la **misma Wi-Fi privada**. Escanea el QR que genera la app. El de las capturas corresponde a otra ejecución.
4. En la terminal encontrarás los enlaces del panel y de las ofertas. Cambia el canal en el panel, guarda y vuelve a escanear la placa para confirmar el cambio. Para terminar, usa **Ctrl+C**.

> La ficha representa una mascota ficticia. Los botones simulan contactos y reservas. Los cambios se guardan en `.local/` y puedes recuperar el perfil de ejemplo eliminando el archivo local `ficha.json`.

## Estructura del repositorio

| Carpeta | Qué contiene |
| --- | --- |
| [`placa_qr/`](placa_qr/) | Servidor, pantallas, almacenamiento local, estilos y generador de QR. |
| [`datos/`](datos/) | Perfil ficticio que se carga al iniciar. |
| [`scripts/`](scripts/) | Prueba técnica y generador del escenario sintético. |
| [`evidencia/`](evidencia/) | Datos de prueba, escenario sintético e instrumento de campo. |
| [`docs/`](docs/) | Capturas y recursos visuales del README. |

Los archivos `servidor.py`, `verificar.py` y `simular.py` en la raíz ejecutan los módulos correspondientes y conservan los comandos citados en el informe.

## Verificación y evidencia

```sh
python3 verificar.py nueva_prueba.csv
python3 simular.py
```

- **[Pruebas técnicas](evidencia/pruebas_tecnicas.csv):** 20 solicitudes HTTP registradas. El verificador comprueba la ficha, la edición con la misma URL y las tarjetas de oferta.
- **[Escenario sintético](evidencia/escenario_sintetico.csv):** valores ficticios para ensayar el cálculo de los indicadores del informe.
- **[Registro de campo](evidencia/Registro.txt):** plantilla vacía para las sesiones con participantes.

La configuración local, los datos sintéticos y las comprobaciones del servidor se mantienen separados. El módulo generador de QR conserva su [licencia MIT](placa_qr/terceros/LICENCIA-QR.txt).
