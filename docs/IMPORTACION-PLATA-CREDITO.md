# Importar y revisar Plata Crédito

Este flujo mantiene la deuda de la tarjeta en un libro local separado. No la suma a efectivo, inversiones ni aportaciones; no calcula rendimiento de inversión.

## Importación

1. En **Archivo financiero**, carga el PDF o imagen del estado de la tarjeta. El contenido, el original y las citas se procesan y guardan localmente.
2. Abre la vista **Tarjeta de crédito**. Asigna un alias local estable por cuenta de tarjeta (por ejemplo, `principal` o `plata-secundaria`) y reutilízalo exactamente en todos los períodos de ese plástico. La lista de aliases previos sirve como sugerencia. No escribas el número completo de tarjeta. Alias distintos mantienen pasivos, períodos y pagos separados.
3. Revisa el período, cada movimiento, fecha de operación, fecha de aplicación, importe, concepto y cita del original. La extracción propone filas; no las confirma.
4. Identifica expresamente MXN con una cita literal del original. Captura y cita los saldos inicial y final y los totales publicados por concepto.
5. Marca titularidad y revisión completa. Prepara el plan y confirma solo si todos los detalles coinciden con los totales publicados y la ecuación del saldo en Decimal.
6. El **Resumen financiero** muestra la deuda al último corte por alias, cargos clasificados, pagos, intereses y comisiones aparte. Es un cierre documental, no el saldo actual en tiempo real.

Un desconocido no vale cero. El selector de concepto inicia vacío para una fila sin clasificación; hay que elegirla explícitamente. Una fila sin cita exacta, moneda distinta/ambigua, totales no acreditados, conflicto, período superpuesto o diferencia deja el estado pendiente. Las fechas del archivo no sustituyen las fechas impresas. Los estados que cubren períodos consecutivos deben conciliar apertura y cierre.

## Imágenes

Las imágenes pasan por OCR local y conservan su hash, páginas, líneas y confianza. Solo se puede preparar el plan con todas las páginas y confianza mínima de 85; la revisión visual contra el original sigue siendo obligatoria. OCR sin texto, incompleto o de baja confianza no crea movimientos. Tesseract real se validó con una imagen sintética del formato; esto no acredita escaneos reales ni otros layouts. La instalación y versiones reproducibles están en [ENTORNO-TESSERACT-WINDOWS.md](ENTORNO-TESSERACT-WINDOWS.md).

## Vincular pagos con una cuenta bancaria

Después de importar el estado, el control **Pagos desde cuentas bancarias** permite seleccionar manualmente uno o varios movimientos de pago del mismo estado y uno o varios retiros MXN de cuentas operativas confirmadas. Se requiere que la suma Decimal exacta de las patas bancarias iguale la suma exacta de los pagos seleccionados, conservar cita por movimiento y confirmar titularidad y relación. Las fechas pueden diferir; no se emparejan automáticamente por fecha, importe ni descripción.

El vínculo conserva cada identificador, fecha, cuenta y evidencia para auditoría. La confirmación es atómica e idempotente: cada pago y retiro queda bloqueado contra reutilización; una falla revierte el grupo completo. No modifica saldos bancarios, pasivo, origen de retiros ni principal global. Importe distinto, moneda no admitida o contraparte no acreditada queda pendiente. La revisión se invalida si cambia la selección o el libro. La interfaz conserva visibles vínculos anteriores; si luego se corrige cualquiera de los retiros, el grupo entero pasa a pendiente y deja de contarse como conciliado.

Cada movimiento debe coincidir con importe, fechas y descripción de su fila citada, y una fila documental solo puede usarse una vez. Las filas reconocidas por el lector deben aparecer todas en la revisión, incluso si dos conceptos se compensan y el saldo final cuadra. Los totales publicados adicionales también se cotejan; una omisión o una cita reutilizada bloquea la confirmación.

## Alcance actual

- Varias cuentas de tarjeta Plata MXN pueden confirmarse por separado mediante aliases locales estables. La identidad depende de la selección revisada; no se comprueba automáticamente contra un número de tarjeta. Repetir por error un alias puede mezclar historiales, por lo que la selección debe validarse antes de confirmar.
- El alias nuevo `primary` se conserva como tal. Solo la migración única de la llave histórica `plata:credit:primary` puede renombrarla a `principal`.
- Moneda extranjera, conversión, diferimientos/MSI y cambios o cancelaciones entre cortes no tienen reglas económicas específicas y quedan fuera de confirmación.
- Se registran solo conceptos y cantidades acreditados por el estado. Interés cobrado es un cargo de tarjeta; no es rendimiento de ahorro. No se deduce comisión por diferencias, no se estima deuda futura y no se interpreta ISR anual.
- Hasta diez pagos y diez retiros del mismo estado pueden agruparse con selección expresa cuando ambas sumas coinciden exactamente. No se mezclan cortes ni tarjetas; más de diez patas sigue pendiente.
- La titularidad y el vínculo del pago son declaraciones revisadas por el usuario, no verificaciones bancarias o blockchain.
- El repositorio y las pruebas usan fixtures ficticios. No añadir estados personales, nombres, cifras ni capturas al repositorio o a GitHub.

## Validación

Las pruebas `tests.test_plata_credit` cubren PDF, OCR local simulado con evidencias sintéticas, saldos y totales, desconocidos, moneda, idempotencia, rollback, reintento, conciliación manual del pago y cambios de versión. `tests/browser_plata_credit_smoke.js` recorre selección obsoleta, importación, vínculo bancario con evidencia y ancho móvil en Chrome real. La comprobación de suite completa se reporta en el PR del incremento.
