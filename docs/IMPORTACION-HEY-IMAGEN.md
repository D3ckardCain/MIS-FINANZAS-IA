# Importación Hey desde imagen

La aplicación admite una sola imagen completa del estado Hey del formato que ya reconoce el lector PDF. El OCR usa Tesseract local `5.5.5` con Leptonica `1.87.0` y modelos `eng`/`spa`; la instalación reproducible y sus versiones están en [Entorno Tesseract Windows](ENTORNO-TESSERACT-WINDOWS.md). Una vez instalado, la lectura funciona sin Internet.

La imagen debe mostrar la cuenta operativa, el resumen de inversiones, el período y los pagarés/filas necesarios para que el lector Hey concilie. El sistema conserva el original, su SHA-256, texto OCR, coordenadas y confianza. Cada movimiento y observación contractual enlaza a su línea OCR; el plan confirmado y la auditoría preservan estas citas.

## Revisión y confirmación

1. Sube el archivo en **Archivo financiero** y abre la vista Hey.
2. Consulta la imagen original y las alertas OCR. Revisa manualmente cifras, signos, fechas, referencias y columnas.
3. Prepara el plan financiero y consulta las citas de cada movimiento y pagaré.
4. Confirma solo si cuenta operativa, interés bruto, ISR y saldos concilian exactamente. El neto del resumen no se vuelve a registrar como interés ni se descuenta otra vez.
5. Reabre el plan confirmado para consultar el lote auditable. Repetir la confirmación no duplica movimientos.

La confirmación es atómica: si falla la escritura, no quedan movimientos parciales y el documento original permite reintentar. Las tasas, GAT y posiciones vigentes permanecen como observaciones; las renovaciones siguen requiriendo su revisión explícita.

## Límites

No se confirman imágenes parciales o multipágina, layouts no reconocidos, OCR con confianza menor a 85, datos o identidad ambiguos, líneas sin cita única, comisiones sin mapeo, ni diferencias. Los casos bloqueados conservan original y alertas, sin crear movimientos ni sustituir datos desconocidos por cero. La cobertura se valida con fixtures ficticios, no certifica todo formato real de Hey.

## Pruebas locales

Con el entorno descrito en `ENTORNO-TESSERACT-WINDOWS.md`, desde la raíz del repositorio:

```powershell
$env:PATH = (Join-Path (Get-Location) '.venv\tesseract\bin') + ';' + (Join-Path (Get-Location) '.venv\build\msys64\mingw64\bin') + ';' + $env:PATH
$env:TESSDATA_PREFIX = Join-Path (Get-Location) '.venv\tesseract\share\tessdata'
.\.venv\Scripts\python.exe -m unittest tests.test_book_hey_image -v
$env:FINANZAS_TEST_PYTHON = (Resolve-Path '.venv\Scripts\python.exe').Path
node --check tests/browser_hey_image_smoke.js
node tests/browser_hey_image_smoke.js
```

La prueba de navegador usa un estado artificial, Tesseract local y Chrome headless para confirmar original, evidencia auditada y vista de escritorio/móvil.
