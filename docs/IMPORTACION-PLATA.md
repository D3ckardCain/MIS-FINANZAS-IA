# Plata: confirmación de débito y ahorro

La aplicación prepara automáticamente el plan de ambos productos al abrir un PDF textual del formato admitido. Tras revisar el plan, **Confirmar** guarda el lote completo en el libro local. Si un control falla, no se confirma ninguna de las dos cuentas.

| Evidencia | Tratamiento financiero |
| --- | --- |
| Cuenta y ahorro con CLABE diferentes | Dos cuentas y dos períodos; el agregado sirve únicamente de control |
| Cashback abonado | Aportación con origen cashback, una sola vez |
| Pareja explícita candidata entre débito y ahorro | Se muestran ambas filas y evidencias; al importar quedan como movimientos con origen pendiente, sin vínculo automático |
| SPEI sin contrapartida acreditada | Aportación/reducción con origen pendiente, sin presumir capital externo |
| Rendimiento del detalle | Interés bruto, separado del capital aunque el resumen combine depósitos e intereses |
| ISR del detalle | Retención registrada una vez; el ISR global informativo no genera otro cargo |
| Comisión / IVA | Cargos separados solo desde filas negativas cuyo concepto contiene el término completo e inequívoco del componente; cada suma debe coincidir exactamente con el total publicado de ambos productos y el agregado |
| ISR cero publicado sin fila | Evidencia de retención cero por producto |
| Apertura y cierre | Anclas documentales; no aportaciones mensuales adicionales |
| Tasa, saldo promedio y GAT | Condiciones históricas publicadas, sin sustituir por tasas actuales |
| Comprobante fiscal anexo | Evidencia identificada por página, sin generar comisiones ni duplicar impuestos |

## Fechas y control

La fecha efectiva del movimiento es la fecha de cargo publicada; operación y cargo se conservan por separado. Si cualquiera queda fuera del período, el documento completo permanece bloqueado, aunque sus sumas cuadren. No se cambia la fecha al lunes o al día del corte, ni se importa solo el producto que sí pasa los controles.

Se exige conciliación de ambos productos y agregado, moneda MXN/tipo de cambio uno, identidad consistente, secuencia cronológica y coincidencia de cierre, depósitos/rendimientos, interés, ISR, comisiones e IVA después de normalizar. Las comisiones e IVA requieren filas negativas explícitas, montos separados y totales concordantes; una fila combinada, positiva o desconocida, o una suma duplicada/contradictoria que no concuerde con lo publicado, permanece pendiente. Nunca se deduce un cargo por la diferencia entre el saldo y el total. Una base agregada de ISR inexplicable, una transferencia propia sin pareja única o conceptos desconocidos bloquean la confirmación. Las parejas candidatas no se enlazan por coincidencia: después de importar las dos patas, el panel **Traspasos entre tus cuentas** exige seleccionar ambas evidencias y declarar propiedad antes de vincularlas. El vínculo se guarda atómicamente e idempotentemente; sin esa confirmación, ambas patas conservan origen pendiente y no se cuentan como capital externo.

Las referencias con guion siguen desconocidas. Cada fila conserva evidencia por documento/página/línea; dos operaciones iguales legítimas permanecen distintas. Entre PDFs se bloquean períodos superpuestos y diferencias de continuidad, sin asumir identidad económica por importe. Se admiten meses fuera de orden; los huecos permanecen visibles.

El original, revisión y estado del libro se comprueban otra vez al confirmar. Documento, aprobación, movimientos y cobertura se guardan en una única transacción; los fallos revierten todo y los reintentos no duplican. El libro muestra cierres documentales por cuenta y fecha, sin convertirlos en un saldo patrimonial actual.

## Límites

La retención no determina el ISR anual definitivo. No se infiere reinversión por dejar intereses en ahorro. Quedan pendientes otros productos/plazos, conciliación entre instituciones, correcciones y confirmación financiera desde imágenes. El OCR local continúa disponible como evidencia documental revisable.

Sin servicios ni dependencias nuevas: este procesamiento funciona localmente y sin conexión después de instalar la aplicación y sus dependencias. Las pruebas usan documentos ficticios; la muestra real se utiliza solo para comprobar el bloqueo temporal, sin confirmar movimientos personales.


## Cobertura de períodos confirmados

La vista de cobertura agrupa productos Plata bajo la misma institución y cuenta cada período solo tras confirmación. La aceptación Chrome usa dos estados sintéticos consecutivos (abril y mayo de 2026), verifica las dos cuentas/productos, cuatro enlaces de evidencia y el rango temporal, y abre el PDF de abril desde la cobertura. Se ejecuta en escritorio y móvil, sin estados personales.

Reproducción en Windows PowerShell con Chrome y el entorno local ya preparado:

`$env:FINANZAS_TEST_PYTHON = ".venv\Scripts\python.exe"; node tests/browser_coverage_smoke.js plata`

En Linux/macOS:

`FINANZAS_TEST_PYTHON=.venv/bin/python node tests/browser_coverage_smoke.js plata`
