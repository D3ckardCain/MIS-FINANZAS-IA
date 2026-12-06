# Lectura de fotos y capturas

## Estado implementado

Las 30 vistas documentales existentes aceptan imágenes mediante read_image. BingX y Pionex tienen, además, lectores de capturas de operaciones; el catálogo suma 32 entradas. Se mantienen los lectores PDF existentes.

El motor es Tesseract local, con Pillow para abrir la imagen. No se contratan APIs, no se requiere tarjeta ni cuenta de un proveedor OCR. Una vez instalados el motor y los modelos de idioma, la lectura funciona offline. Instalar paquetes/modelos y actualizar GitHub sí necesita conexión.

La carga visual de la aplicación sigue siendo una vista documental con revisión pendiente; no confirma por sí sola movimientos. Como excepciones acotadas, Fondeadora, Mifel y Openbank pueden abrir un plan financiero independiente para formatos completos compatibles. Mifel admite un original completo con dos vistas de la misma cuenta; Openbank admite una vista por original para Cuenta Débito o Apartado. En ambos casos el OCR queda ligado al original y la confirmación revisada es necesaria para crear movimientos.

## Instalación para desarrollo

En Debian/Ubuntu:

```sh
sudo apt-get install tesseract-ocr tesseract-ocr-eng tesseract-ocr-spa
python -m pip install -r requirements-pdf.txt -r requirements-image.txt
```

En Windows, el proyecto puede usar una instalación aislada dentro de `.venv`:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-pdf.txt -r requirements-image.txt
```

Coloca `tesseract.exe` en `.venv\tesseract\bin`, sus DLL junto a él o en `.venv\build\msys64\mingw64\bin`, y los modelos `eng.traineddata` y `spa.traineddata` en `.venv\tesseract\share\tessdata`. `iniciar.bat` antepone esas rutas solo al proceso local. En esta rama se validó Tesseract 5.5.5 compilado desde el tag oficial `5.5.5` (commit `4292f6890aa86ef64eba32090358f40f69dd6d28`) y los modelos `tessdata_fast` en el commit `87416418657359cb625c412a48b6e1d6d41c29bd`. La instalación y compilación son locales y no se incluyen en Git.

La ejecución del lector no necesita Internet; la descarga/verificación de fuentes, modelos y paquetes sí requiere conexión durante la preparación. No desactives la verificación TLS ni la firma de paquetes. Consulta el procedimiento de versiones y compilación reproducible en [ENTORNO-TESSERACT-WINDOWS.md](ENTORNO-TESSERACT-WINDOWS.md).

El lector consulta los idiomas locales. Prefiere spa+eng cuando ambos están disponibles; si solo usa inglés, conserva una advertencia. Un idioma solicitado que no está instalado produce un error explícito.

Referencia técnica: [documentación de Tesseract](https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html).

## Usar imágenes en una institución

```python
from pathlib import Path
from finanzas.readers import reader_for

image = Path("captura_privada.jpg").read_bytes()
preview = reader_for("mifel", "investments").read_image(image)
print(preview.issues)
```

read_document detecta PDF por su contenido; para otros archivos usa el lector de imagen. No confía en la extensión. Las clases específicas OpenbankDebitReader y OpenbankInvestmentReader también ofrecen read_image.

```sh
python -m finanzas.readers captura_privada.jpg --institution mifel --lane investments
python -m finanzas.readers operacion_privada.png --institution bingx --lane investments --ocr-language eng
```

La consola muestra estado y nombres de campos, sin valores financieros por defecto. --details imprime la evidencia y valores privados para revisión local; no publicar esa salida en GitHub.

## Evidencia y calidad

- Huella SHA-256 de los bytes originales; la entrada no se modifica.
- Tamaño original, tamaño de trabajo, formato, idioma y orientación EXIF aplicada.
- Texto, rectángulo y confianza mínima de palabras por línea.
- Coordenadas relativas a la imagen de trabajo ya orientada, no a la imagen original sin rotación.
- Confianza inferior a 85 genera una alerta. Ese valor es una medida del OCR, no una probabilidad garantizada de exactitud.
- Se conserva el texto dudoso: nunca se convierte automáticamente O en 0, I en 1 ni se inventan signos o decimales.

El lector recibe bytes y devuelve evidencia; no archiva la imagen ni sus copias. El llamador debe conservar el archivo original privado. La base de datos actual solo registra la referencia documental cuando se use su flujo de revisión; no almacena imágenes dentro de SQLite.

Una imagen sin texto no significa saldo cero. Identidad institucional no visible, fechas ilegibles y columnas dudosas quedan pendientes. La conciliación del PDF de Openbank solo se reutiliza cuando su versión fotográfica reconstruye columnas con coordenadas OCR inequívocas y vuelve a pasar todos los controles del lector.

## Formatos y límites

Se admiten PNG, JPEG, WebP, BMP y TIFF de una sola imagen, hasta 30 millones de píxeles. TIFF multipágina se admite únicamente para Plata: hasta 20 páginas, 30 millones de píxeles por página y 60 millones en total; cada página se procesa con OCR local y sus citas conservan el número de página. El OCR completo del archivo tiene un límite de 45 segundos. Si una página no produce texto reconocible, el documento permanece pendiente; no se trata como una página vacía. El plan muestra enlaces para abrir cada página como PNG compatible con el navegador y conserva el TIFF original descargable. Las demás instituciones permanecen pendientes para TIFF multipágina. HEIC, corrección automática de perspectiva y reconstrucción de tablas OCR no están implementados.

Las fotos pueden tener desenfoque, reflejos, rotaciones sin EXIF, recortes o fondos oscuros. El motor intenta leerlas, pero esos casos requieren comprobar el original. No se promete exactitud por detectar texto con confianza alta.

Varias fotos no se unen automáticamente como si fueran un estado completo. Mantienen evidencia independiente; TIFF multipágina sí conserva sus páginas como un solo original Plata, con plan indivisible. No se infiere que archivos separados sean páginas del mismo estado.

## Revisión pendiente

`ready_to_import` permanece False en la vista documental OCR. Los adaptadores específicos de Fondeadora, Mifel y Openbank pueden crear planes financieros separados, ligados al hash y a la evidencia OCR, con sus propias comprobaciones de conciliación, revisión, atomicidad e idempotencia. No se generaliza esa capacidad a los demás lectores.

Para Mifel, una fotografía recortada o varias imágenes/páginas no constituyen un estado completo. Se exige una única imagen que contenga identidad, MXN, período, cuenta, resumen, movimientos y sección de rendimientos. Para Openbank, se admite una imagen completa de una sola vista: Cuenta Débito o Apartado; las columnas se reconstruyen a partir de coordenadas OCR. Cada línea debe alcanzar confianza OCR 85; solo se determina el sentido de un movimiento mediante columnas y conceptos explícitos. El usuario debe comprobar las citas contra la imagen antes de confirmar. Consulte [IMPORTACION-OPENBANK-IMAGEN.md](IMPORTACION-OPENBANK-IMAGEN.md).

Los originales privados, capturas, texto reconocido y datos de cuentas quedan fuera del repositorio público. Las pruebas generan imágenes ficticias en memoria o en archivos temporales.
