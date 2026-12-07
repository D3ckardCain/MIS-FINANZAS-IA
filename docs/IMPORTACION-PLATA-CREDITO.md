# Importar y revisar Plata Crédito

Este flujo mantiene la deuda de la tarjeta en un libro local separado. No la suma a efectivo, inversiones ni aportaciones; no calcula rendimiento de inversión.

## Importación

1. En **Archivo financiero**, carga el PDF o imagen del estado de la tarjeta. El contenido, el original y las citas se procesan y guardan localmente.
2. Abre la vista **Tarjeta de crédito**. Revisa el período, cada movimiento, fecha de operación, fecha de aplicación, importe, concepto y cita del original. La extracción propone filas; no las confirma.
3. Identifica expresamente MXN con una cita literal del original. Captura y cita los saldos inicial y final y los totales publicados por concepto.
4. Marca titularidad y revisión completa. Prepara el plan y confirma solo si todos los detalles coinciden con los totales publicados y la ecuación del saldo en Decimal.
5. El **Resumen financiero** muestra la deuda al último corte, cargos clasificados, pagos, intereses y comisiones aparte. Es un cierre documental, no el saldo actual en tiempo real.

Un desconocido no vale cero. El selector de concepto inicia vacío para una fila sin clasificación; hay que elegirla explícitamente. Una fila sin cita exacta, moneda distinta/ambigua, totales no acreditados, conflicto, período superpuesto o diferencia deja el estado pendiente. Las fechas del archivo no sustituyen las fechas impresas. Los estados que cubren períodos consecutivos deben conciliar apertura y cierre.

## Imágenes

Las imágenes pasan por OCR local y conservan su hash, páginas, líneas y confianza. Solo se puede preparar el plan con todas las páginas y confianza mínima de 85; la revisión visual contra el original sigue siendo obligatoria. OCR sin texto, incompleto o de baja confianza no crea movimientos. Tesseract real se validó con una imagen sintética del formato; esto no acredita escaneos reales ni otros layouts. La instalación y versiones reproducibles están en [ENTORNO-TESSERACT-WINDOWS.md](ENTORNO-TESSERACT-WINDOWS.md).

## Vincular pagos con una cuenta bancaria

Después de importar el estado, el control **Pagos desde cuentas bancarias** permite seleccionar manualmente un movimiento de pago de tarjeta y un retiro MXN de una cuenta operativa confirmada. Se requieren importe exacto, citas conservadas de ambos documentos, confirmación de cuentas propias y una declaración expresa de que el retiro seleccionado pagó ese movimiento. Las fechas pueden diferir; no se emparejan automáticamente por fecha, importe ni descripción.

El vínculo conserva ambos identificadores, fechas, cuentas y evidencias para auditoría. No modifica el saldo bancario, el pasivo, el origen del retiro ni el principal global. Un pago partido en varios retiros, una moneda distinta, una diferencia de importes o una contraparte que no se pueda acreditar se queda pendiente. Cada pata solo se puede usar una vez; la revisión se invalida si cambia la selección o el libro. La interfaz también conserva visibles los vínculos anteriores. Si el retiro se corrige después, el enlace pasa a pendiente y deja de contarse como conciliado; su plan original queda en auditoría para revisión.

Cada movimiento debe coincidir con importe, fechas y descripción de su fila citada, y una fila documental solo puede usarse una vez. Las filas reconocidas por el lector deben aparecer todas en la revisión, incluso si dos conceptos se compensan y el saldo final cuadra. Los totales publicados adicionales también se cotejan; una omisión o una cita reutilizada bloquea la confirmación.

## Alcance actual

- Una cuenta de tarjeta Plata y MXN. Varias tarjetas, moneda extranjera, conversión, diferimientos/MSI y cambios o cancelaciones entre cortes no tienen reglas económicas específicas y quedan fuera de confirmación.
- Se registran solo conceptos y cantidades acreditados por el estado. Interés cobrado es un cargo de tarjeta; no es rendimiento de ahorro. No se deduce comisión por diferencias, no se estima deuda futura y no se interpreta ISR anual.
- Pagos relacionados uno a uno por importe exacto. Tramos o un pago que cubre varios cortes requieren una revisión nueva.
- La titularidad y el vínculo del pago son declaraciones revisadas por el usuario, no verificaciones bancarias o blockchain.
- El repositorio y las pruebas usan fixtures ficticios. No añadir estados personales, nombres, cifras ni capturas al repositorio o a GitHub.

## Validación

Las pruebas `tests.test_plata_credit` cubren PDF, OCR local simulado con evidencias sintéticas, saldos y totales, desconocidos, moneda, idempotencia, rollback, reintento, conciliación manual del pago y cambios de versión. `tests/browser_plata_credit_smoke.js` recorre selección obsoleta, importación, vínculo bancario con evidencia y ancho móvil en Chrome real. La comprobación de suite completa se reporta en el PR del incremento.
