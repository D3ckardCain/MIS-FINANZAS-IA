# Importación Openbank desde imagen

## Flujo

1. Carga una imagen completa de **Cuenta Débito Open Light** o de **Apartado Open**. Se admite PNG/JPEG/WebP/BMP de una página y TIFF multipágina (hasta 20 páginas).
2. La aplicación ejecuta Tesseract local, muestra el original y prepara un plan financiero ligado a su SHA-256 y a la revisión del documento.
3. Revisa período, identidad, saldo inicial/final, totales publicados, movimientos, columnas OCR y advertencias. Cada movimiento conserva su texto, coordenadas y confianza; las cifras del resumen conservan su línea OCR.
4. Confirma solo si el plan concilia y corresponde a la imagen revisada. La confirmación transaccional registra movimientos, evidencia y auditoría; reintentar el mismo plan no duplica operaciones.

Una imagen solo puede contener una de las dos vistas. Si aparece Cuenta Débito, el Apartado se excluye expresamente, y viceversa; no se crea ni se calcula la cuenta ausente. El libro mantiene identidades por producto, por lo que Débito y Apartado no se combinan ni se cuenta dos veces un mismo saldo.

## Criterios de aceptación

- El OCR local conserva el original, su hash, formato, tamaño, orientación, idioma, líneas, palabras, coordenadas y confianza.
- Las posiciones del encabezado **Concepto / Depósito / Retiro / Saldo** determinan las columnas por página física. Toda página con movimientos debe incluir un encabezado completo; no se reutilizan coordenadas de otra página.
- Las filas conservan número de página y línea física OCR en el plan y en la auditoría.
- Se vuelve a usar el lector Openbank para validar identidad, período, cada saldo, totales publicados y conceptos. El saldo no se ajusta para cuadrar.
- Cada línea debe tener confianza OCR de al menos 85. Los importes publicados de resumen y tasa requieren evidencia OCR única y coincidente.
- El plan no escribe en el libro. Confirmar exige la revisión y el hash exactos, preserva evidencias y es atómico, idempotente y reabrible.
- Una imagen con ambas vistas, falta de identidad, conflicto, falta de totales, columna ilegible, OCR insuficiente o saldo no conciliado permanece pendiente. No se convierte un campo desconocido en cero.

## Preparación y pruebas locales

Instala los extras gratuitos en un entorno virtual y configura Tesseract siguiendo [IMAGENES.md](IMAGENES.md) y [ENTORNO-TESSERACT-WINDOWS.md](ENTORNO-TESSERACT-WINDOWS.md). No se hacen llamadas a servicios OCR externos. Tras preparar dependencias e idiomas, el procesamiento funciona offline.

En PowerShell desde la raíz del proyecto:

```powershell
$env:PATH = (Join-Path (Get-Location) '.venv\tesseract\bin') + ';' + (Join-Path (Get-Location) '.venv\build\msys64\mingw64\bin') + ';' + $env:PATH
$env:TESSDATA_PREFIX = Join-Path (Get-Location) '.venv\tesseract\share\tessdata'
python -m unittest tests.test_openbank_image tests.test_openbank tests.test_images -v
$env:FINANZAS_TEST_PYTHON = (Join-Path (Get-Location) '.venv\Scripts\python.exe')
node --check finanzas/web/app.js
node --check tests/browser_openbank_image_smoke.js
node tests/browser_openbank_image_smoke.js
```

Las pruebas crean estados ficticios y revisan débito, Apartado, importación HTTP, Tesseract real local, evidencia por palabra, OCR insuficiente, columnas ambiguas, identidad ausente, ambas vistas en un original, diferencias de saldo, duplicados, reapertura y rollback. Chrome headless comprueba el flujo de revisión, consulta del original, confirmación y auditoría en escritorio y móvil. La suite completa del proyecto se ejecuta con `python -m unittest discover -v`.

## Límites

Se admite un solo período y una sola vista por original. TIFF puede contener hasta 20 páginas; cada página con movimientos requiere su propio encabezado de columnas completo y coordenadas legibles. Otras instituciones aún no pasan la barrera de seguridad TIFF multipágina. No se combinan documentos ni se corrige perspectiva. La prueba con Tesseract usa un estado sintético y no certifica todos los diseños, cámaras, reflejos o calidades de captura. El OCR no sustituye la revisión humana del original. Impuestos, retenciones o comisiones no nulos y conceptos desconocidos siguen bloqueados mientras el lector PDF no los soporte con detalle.

No subir estados, capturas, nombres de archivo personales ni datos reales al repositorio o a los issues. Las capturas del ensayo Chrome son sintéticas y no forman parte del cambio.
