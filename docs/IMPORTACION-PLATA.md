# Plata: confirmación de débito y ahorro

La aplicación prepara automáticamente el plan de ambos productos al abrir un PDF textual del formato admitido. Tras revisar el plan, **Confirmar** guarda el lote completo en el libro local. Si un control falla, no se confirma ninguna de las dos cuentas.

| Evidencia | Tratamiento financiero |
| --- | --- |
| Cuenta y ahorro con CLABE diferentes | Dos cuentas y dos períodos; el agregado sirve únicamente de control |
| Varias cuentas Ahorro Flexible | Cada CLABE es una cuenta separada. Cada resumen debe tener su propia sección de movimientos, conciliar individualmente y cuadrar con el agregado. Una sección ausente solo se acepta si todos sus flujos están publicados explícitamente como cero, el saldo inicial iguala al final y el total también concilia; se muestra como advertencia. Si un campo falta o no es cero, queda pendiente. |
| Cashback abonado | Aportación con origen cashback, una sola vez |
| Pareja candidata o traspaso sin pareja única entre débito y ahorro | Las patas se conservan como movimientos firmados con origen pendiente si cada cuenta concilia. Nunca se enlazan por coincidencia; después de importar, el panel **Traspasos entre tus cuentas** exige seleccionar ambas evidencias y declarar propiedad. |
| SPEI sin contrapartida acreditada | Aportación/reducción con origen pendiente, sin presumir capital externo |
| Concepto sin clasificación | Conserva signo, importe, fecha y evidencia como movimiento con origen pendiente; no se cuenta como capital externo. Solo se confirma si todos los totales y saldos siguen conciliando. |
| Rendimiento del detalle | Interés bruto, separado del capital aunque el resumen combine depósitos e intereses |
| ISR del detalle | Retención registrada una vez; el ISR global informativo no genera otro cargo |
| Comisión / IVA | Cargos separados solo desde filas negativas cuyo concepto contiene el término completo e inequívoco del componente; cada suma debe coincidir exactamente con el total publicado de ambos productos y el agregado |
| ISR cero publicado sin fila | Evidencia de retención cero por producto |
| Apertura y cierre | Anclas documentales; no aportaciones mensuales adicionales |
| Tasa, saldo promedio y GAT | Condiciones históricas publicadas, sin sustituir por tasas actuales |
| Comprobante fiscal anexo | Evidencia identificada por página, sin generar comisiones ni duplicar impuestos |

## Fechas y control

La fecha efectiva del movimiento es la fecha de cargo publicada; operación y cargo se conservan por separado. Un cargo fuera del período bloquea el documento aunque las sumas cuadren. Una operación previa al período con cargo dentro se conserva y se advierte; el cargo determina el período efectivo. Una operación posterior al período con cargo dentro queda pendiente por inconsistencia temporal. No se cambia ninguna fecha ni se importa solo el producto que sí pasa los controles.

Se exige conciliación de ambos productos y agregado, moneda MXN/tipo de cambio uno, identidad consistente, secuencia cronológica y coincidencia de cierre, depósitos/rendimientos, interés, ISR, comisiones e IVA después de normalizar. Las comisiones e IVA requieren filas negativas explícitas, montos separados y totales concordantes; una fila combinada, positiva o desconocida, o una suma duplicada/contradictoria que no concuerde con lo publicado, permanece pendiente. Nunca se deduce un cargo por la diferencia entre el saldo y el total. Una base agregada de ISR inexplicable bloquea la confirmación. Conceptos no clasificados conservan su importe firmado con origen pendiente y no cuentan como capital externo; la conciliación exacta sigue siendo obligatoria. Traspasos sin pareja única se guardan como patas pendientes únicamente si las cifras del documento concilian; no afectan capital externo. El panel **Traspasos entre tus cuentas** exige selección manual de ambas evidencias y declaración de propiedad antes de enlazarlas. El vínculo se guarda atómicamente e idempotentemente.

Las referencias con guion siguen desconocidas. Cada fila conserva evidencia por documento/página/línea; dos operaciones iguales legítimas permanecen distintas. Entre PDFs se bloquean períodos superpuestos y diferencias de continuidad, sin asumir identidad económica por importe. Se admiten meses fuera de orden; los huecos permanecen visibles.

El original, revisión y estado del libro se comprueban otra vez al confirmar. Documento, aprobación, movimientos y cobertura se guardan en una única transacción; los fallos revierten todo y los reintentos no duplican. El libro muestra cierres documentales por cuenta y fecha, sin convertirlos en un saldo patrimonial actual.

## Límites

La retención no determina el ISR anual definitivo. No se infiere reinversión por dejar intereses en ahorro. Quedan pendientes otros productos/plazos, conciliación entre instituciones, correcciones y diseños incompletos. La imagen completa PNG/JPEG/WebP/BMP/TIFF de una página y el TIFF multipágina cubierto pueden confirmar con el mismo plan OCR revisable.

Para TIFF multipágina se admiten hasta 20 páginas, 30 millones de píxeles por página y 60 millones en total, con un límite OCR de 45 segundos para todo el archivo. Cada página debe producir texto verificable; una página sin texto, resumen o movimientos suficientes se deja pendiente. Citas y auditoría incluyen número de página y línea. La revisión en navegador permite abrir cada página renderizada como PNG; el original TIFF permanece descargable e inalterado. No se combinan imágenes distintas ni se aplica este soporte a otras instituciones.

Sin servicios ni dependencias nuevas: este procesamiento funciona localmente y sin conexión después de instalar la aplicación y sus dependencias. Las pruebas usan documentos ficticios; la muestra real se utiliza solo para comprobar el bloqueo temporal, sin confirmar movimientos personales.


## Cobertura de períodos confirmados

La vista de cobertura agrupa productos Plata bajo la misma institución y cuenta cada período solo tras confirmación. La aceptación Chrome usa dos estados sintéticos consecutivos (abril y mayo de 2026), verifica las dos cuentas/productos, cuatro enlaces de evidencia y el rango temporal, y abre el PDF de abril desde la cobertura. Se ejecuta en escritorio y móvil, sin estados personales.

Los estados PDF e imagen completa admitidos con varias cuentas Ahorro Flexible se importan como cuentas distintas mediante su CLABE y nombre de producto. Para imágenes, OCR local debe reconocer la CLABE, el resumen individual, sus filas y el bloque agregado; cada cita se vincula a la línea OCR correspondiente. El resumen de cada CLABE necesita movimientos explícitos y conciliados; el `Total` general solo se usa como control. Los datos monetarios de resúmenes repetidos de una CLABE deben coincidir; un conflicto de saldo, movimientos o rendimiento bruto deja la cuenta pendiente. Tasas brutas repetidas solo se conservan si son iguales; una ausencia o contradicción deja la tasa como desconocida y genera un aviso, sin estimación.

La revisión OCR conserva el original y muestra períodos/cuentas por separado. El usuario compara las citas por CLABE y el total agregado antes de confirmar el lote completo; no se asignan movimientos por coincidencia de importes. Baja confianza (<85), imagen incompleta, identidad/CLABE ambigua, citas monetarias ausentes o duplicadas, rendimiento bruto ausente/ambiguo y cualquier diferencia de conciliación bloquean todas las cuentas. La tasa bruta ausente/ambigua se conserva desconocida y solo genera aviso; la importación puede confirmarse si el resto de los controles concilia exactamente. La confirmación es atómica, idempotente y reintentable tras rollback; el original y la evidencia OCR quedan auditables.

Al abrir el original desde el archivo, la vista de inversiones muestra una tabla por producto/cuenta. Expande cada fila para revisar su resumen y sus movimientos correspondientes; el total agregado aparece separado como control y nunca sustituye la evidencia individual.

La aceptación sintética revisa tres cuentas desde un solo original, evidencia individual y el plan en escritorio y móvil. Para reproducirla, inicia la aplicación local con el entorno gratuito del proyecto, carga un documento sintético completo de varias cuentas, compara cada cuenta con su detalle y el agregado, y revisa evidencia y cobertura en ambos tamaños de pantalla.

Para OCR real, el entorno de referencia usó Tesseract 5.4.0/Leptonica 1.84.1, Pillow 13.0.0, pypdf 6.10.0 y el modelo español oficial `tessdata_fast` con SHA-256 `6f2e04d02774a18f01bed44b1111f2cd7f3ba7ac9dc4373cd3f898a40ea6b464`. La suite de OCR requiere los idiomas `eng`, `spa`, `osd` y la configuración TSV de Tesseract, instalados localmente. El motor, sus idiomas y las dependencias gratuitas permanecen en el equipo; no se requieren servicios externos.

La validación incluye lectura PDF e imagen, revisión/confirmación HTTP, regresiones de citas individuales/agregadas, baja confianza, rollback/reintento/idempotencia, y aceptación Chrome escritorio/móvil para varias cuentas. Los documentos usados para reproducir son ficticios. Para repetir el smoke local: `$env:FINANZAS_TEST_PYTHON = (Resolve-Path '.venv\Scripts\python.exe').Path; node --check tests/browser_plata_image_smoke.js; node tests/browser_plata_image_smoke.js`.



## Cifras reportadas mientras la revisión está pendiente

La tasa bruta es informativa para este importador. Si falta o aparece contradictoria, se conserva `null`, se muestra **No publicada o ambigua** con un aviso y no se calcula utilidad estimada desde esa tasa. Esto no bloquea movimientos cuyas cuentas, filas, importes, rendimiento bruto publicado, retenciones, citas y controles de saldo se concilian exactamente. La revisión y confirmación incorporan solo las filas acreditadas; la tasa permanece desconocida en el plan y el resumen. Rendimiento bruto ausente/ambiguo, OCR dudoso, evidencia monetaria faltante, fecha fuera de período o diferencia sí mantiene bloqueado el lote.
