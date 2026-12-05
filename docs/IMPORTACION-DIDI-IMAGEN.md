# DiDi Cuenta desde imagen

El flujo acepta una imagen completa de un estado DiDi Cuenta con las dos vistas del producto visibles en el mismo original. El OCR se ejecuta localmente con Tesseract; no se envía el documento a servicios externos. Las dos vistas corresponden a una sola cuenta remunerada y generan un único plan, sin duplicar depósitos ni rendimientos.

La vista previa conserva el hash del original, revisión, líneas OCR, confianza/coordenadas y evidencia del resumen y de cada movimiento. Antes de confirmar se pueden consultar las líneas y abrir la imagen original. La importación conserva atomicidad e idempotencia del libro; reintentar un plan confirmado no vuelve a escribir movimientos.

La imagen debe mostrar identidad DiDi/Sofiexpress, número de cuenta, período único, tasas divulgadas, resumen completo y detalle de movimientos con fecha, importes/saldos y referencias. El resumen y el detalle deben conciliar exactamente. El OCR no corrige ni reemplaza el texto evidencial: el lector tolera únicamente variantes conocidas en etiquetas al analizar, pero la evidencia original permanece intacta. Confianza inferior a 85, cuenta/período ambiguos, detalle incompleto, cargos tributarios no nulos sin desglose, fechas o referencias contradictorias y cualquier diferencia dejan el plan pendiente. Nunca se crean ajustes para cuadrar.

Las transferencias siguen con origen pendiente hasta una conciliación manual explícita. No se enlazan por fecha o importe. Retenciones no nulas, vigencia contractual de tasas/topes, capturas parciales o de varias páginas y layouts no cubiertos quedan fuera de este incremento. Una imagen completa por archivo; el soporte no implica cobertura de todo documento DiDi.

## Reproducir pruebas locales

Instalar las dependencias gratuitas del repositorio en un entorno virtual local y disponer de Tesseract con los idiomas español e inglés (`spa` y `eng`). En Windows, usando la distribución local del proyecto, configura el proceso de PowerShell así (ajusta `$repo` a tu carpeta):

```powershell
$repo = 'C:\Users\sando\source\repos\MIS-FINANZAS-IA'
$env:PATH = (Join-Path $repo '.venv\tesseract\bin') + ';' + (Join-Path $repo '.venv\build\msys64\mingw64\bin') + ';' + $env:PATH
$env:TESSDATA_PREFIX = Join-Path $repo '.venv\tesseract\share\tessdata'
& (Join-Path $repo '.venv\Scripts\python.exe') -m unittest tests.test_didi tests.test_book_didi tests.test_book_didi_image -v
node --check tests/browser_didi_image_smoke.js
node tests/browser_didi_image_smoke.js
```

Entorno local validado para este incremento: Python 3.11.9, Tesseract 5.5.5, Leptonica 1.87.0, modelos `eng`/`spa`, Pillow 13.0.0, pypdf 6.10.0 y Node 24.22.3. Las pruebas usan fixtures inventados y Tesseract local real; no requieren estados personales ni servicios de pago. La suite completa y Chrome en ambos tamaños se registran en GitHub para el SHA final del PR.
