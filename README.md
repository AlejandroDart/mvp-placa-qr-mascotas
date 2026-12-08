# MVP de placa QR para mascotas

Prototipo académico para facilitar el contacto cuando se encuentra una mascota. El QR abre una ficha móvil con un canal elegido por su responsable. El panel permite actualizar la ficha conservando el mismo código.

![Ficha móvil de ejemplo de Luna](docs/ficha.png)

## Cómo probarlo

1. Descarga el repositorio desde **Code → Download ZIP** y descomprímelo. Necesitas Python 3.
2. Desde la carpeta del proyecto, ejecuta:

   ```sh
   python3 servidor.py --abrir
   ```

   En macOS también puedes abrir `Iniciar.command`. En Windows puedes usar `py -3 servidor.py --abrir`.

3. Conecta el computador y el teléfono a la misma Wi-Fi privada. Usa la cámara del teléfono para escanear el QR que aparece en el computador.
4. Abre el enlace de edición que aparece en la terminal. Cambia el canal o el rasgo y guarda. Vuelve a escanear el mismo QR para comprobar el cambio.
5. Abre las tarjetas de $5.000 y $7.990 CLP desde la terminal. El botón de interés muestra una confirmación de prueba. Detén el servidor con **Ctrl+C** cuando termines.

El QR de la captura es de un entorno local de laboratorio. Usa el QR que genera tu instancia. Si cambia la dirección de red, genera de nuevo la placa de prueba. El panel de edición debe usarse en una red privada con datos ficticios.

## Evidencia y reproducción

| Archivo | Qué contiene |
| --- | --- |
| [`pruebas_tecnicas.csv`](pruebas_tecnicas.csv) | 20 solicitudes HTTP ejecutadas en un entorno local. |
| [`escenario_sintetico.csv`](escenario_sintetico.csv) | Escenario ilustrativo con datos ficticios para probar el cálculo de los indicadores. |
| [`Registro.txt`](Registro.txt) | Instrumento vacío para registrar futuras sesiones con usuarios. |
| [`docs/`](docs/) | Capturas del QR, la ficha, el panel y una tarjeta de oferta. |

```sh
python3 verificar.py nueva_prueba.csv
python3 simular.py
```

El prototipo simula contactos y reservas. Las verificaciones técnicas reproducen el flujo en una red local y el conjunto sintético sirve para ensayar el análisis. La validación con participantes se realiza por separado.

El módulo `qrencoder.py` conserva su [licencia MIT](LICENCIA-QR.txt).
