# Fondeadora: cuenta operativa y moneda revisada

La confirmación financiera admite estados operativos completos, conciliados y del formato conocido. Los reportes de movimientos sin apertura/cierre se conservan como evidencia y permanecen bloqueados para esta importación. Un saldo operativo cero no acredita una Bóveda o cartera de inversión de valor cero.

## Flujo

1. Subir o abrir el PDF Fondeadora. La aplicación prepara el plan operativo.
2. Si el documento no publica moneda, seleccionar **Pesos mexicanos (MXN)** únicamente después de comprobarla, y pulsar **Aplicar revisión de moneda**. Si no se puede acreditar, elegir la opción pendiente y no confirmar.
3. Revisar los movimientos y advertencias. Confirmar el plan solo cuando esté listo; el libro mostrará una cuenta operativa, sin crear una cuenta adicional de inversión.

La revisión de moneda forma parte del plan aceptado, con su revisión documental y huella. No es una suposición derivada del símbolo `$`, no se aplica a otros archivos y no permite sobrescribir una moneda extranjera o contradictoria publicada. Se guarda al confirmar el lote; si se cierra el plan sin confirmar, no queda una decisión financiera registrada.

## Tratamiento

| Evidencia | Registro |
| --- | --- |
| Depósito/transferencia entrante | Aportación operativa con origen pendiente |
| Transferencia saliente | Reducción con contrapartida pendiente |
| Traspaso FONDEA/Apartado | Entrada/salida operativa y evidencia de destino pendiente; no crea saldo o contrato de Bóveda |
| Apertura/cierre | Anclas del período, sin nueva aportación |
| ISR cero publicado | Evidencia de retención cero, sin cargo adicional |
| Tasa/GAT vacío | Desconocido, distinto de cero publicado |
| Reporte sin saldos/interés/ISR | Evidencia parcial; campos ausentes permanecen desconocidos |

Un traspaso entre cuentas FONDEA no demuestra por sí solo que el destino pertenezca al titular. No se enlazan transferencias por coincidencia de importe ni se presupone capital externo, reinversión o beneficio por devolución de un Apartado. Las dos pestañas no generan una transferencia ficticia entre ellas.

## Controles y alcance

- Identidad/CLABE y período deben estar acreditados. El original se relee al confirmar; no se acepta la extracción genérica u OCR como aprobación financiera.
- El estado debe publicar apertura/cierre y una tabla de movimientos explícita. Una tabla vacía y conciliada es distinta de una tabla ausente.
- Se exige conciliación del lector y de la normalización: apertura más movimientos debe dar cierre, y depósitos/retiros coincidir con sus filas.
- Las fechas conservan su orden y período publicados. Una secuencia invertida se bloquea, sin reordenarla para cuadrar.
- Esta integración admite interés, ISR, comisiones y compras solo si el resumen publica cero; importes no nulos requieren mapeo específico de sus filas.
- Operaciones iguales legítimas conservan evidencia distinta. Solapamientos o diferencias de continuidad se bloquean; meses fuera de orden y huecos usan los controles del libro existente.
- Confirmar exige el mismo plan, moneda revisada y versión que se preparó. Fallos revierten documento/aprobación/movimientos/cobertura; reintentos no duplican.

Todavía faltan estados/contratos de inversión y su normalización de principal, rendimiento, retención y reinversión; el cierre operativo no los reemplaza. Imágenes, correcciones, formatos no conciliados y conciliación entre instituciones siguen pendientes de confirmación financiera.

### Bóveda/Apartados

La vista **Inversiones** permite preparar una revisión separada del producto. En el original PDF o imagen, identifica y captura el nombre y referencia publicados, moneda, período, saldo inicial/final, totales brutos de rendimiento e ISR y todas las filas individualmente clasificables. Cada campo requiere cita y `pagina N, linea M` que se valide contra el texto PDF o el OCR guardado localmente. Marca titularidad y revisión completa solo tras cotejar el original. Para este primer formato, MXN debe ser el único marcador monetario reconocido en el documento; cualquier mezcla con USD u otra moneda queda pendiente. Una devolución/retiro o retención con signo negativo puede transcribirse como magnitud positiva si la fila identifica explícitamente el débito; signos negativos en aportaciones o rendimiento se bloquean.

La suma Decimal de capital aportado + rendimiento bruto - capital retirado - ISR debe coincidir exactamente con el cierre. Las filas de rendimiento e ISR deben igualar sus totales expresos, y las citas de ambos totales deben señalar el agregado publicado, no una fila individual. Rendimiento total y cada fila clasificada como interés deben identificar expresamente el bruto; neto, bruto/neto mezclado o descripción ambigua permanecen pendientes. Así se bloquean omisiones compensadas que dejan el cierre aparentemente conciliado; no se atribuye un componente por diferencia. El principal entra con origen pendiente y no incrementa aportaciones externas. Sin referencia común y contrapartida seleccionada, no se genera enlace con la cuenta operativa. La identidad de producto se basa en la referencia publicada y una etiqueta acreditada normalizada desde el original, para evitar duplicar cuenta por abreviar el texto. La identidad de cuenta/producto permanece estable entre períodos; el período se usa además para idempotencia y para crear una fila de evolución nueva. El plan versionado conserva las transcripciones, citas, localizadores y declaraciones que se confirmaron; cualquier edición produce otro hash. Se puede quitar una fila añadida por error; añadir/quitar invalida el plan. Reabrir el documento y editar el formulario invalida el plan; solo el hash vigente puede confirmar. Los endpoints de plan/confirmación aceptan hasta 2 MiB de JSON para meses con detalle completo; el resto de solicitudes conserva su límite menor.

Si el original contiene Bóveda y uno o más Apartados, confirma cada producto por separado y repite desde el mismo documento. La cuenta operativa también puede confirmarse antes o después desde ese original. El libro acumula los componentes dentro de su registro, guardando citas, filas, plan hash, identidad y período de cada uno. La idempotencia distingue componente: reintentar uno confirmado devuelve duplicado sin impedir confirmar otro. Cada componente se confirma atómicamente; si un intento falla, las confirmaciones anteriores y sus evidencias permanecen intactas.

No se permite completar un estado sin evidencia con esta revisión. Falta de balance, retención, rendimiento, moneda, período, identidad, fila de movimiento o cita: pendiente, no cero. Interés neto, comisiones, penalizaciones, contratos, tasas históricas y reinversión no se desglosan si el documento no los separa. Las imágenes usan OCR local como propuesta y requieren confirmación visual exacta.

Ejecución local/offline sin dependencias, APIs o pagos nuevos. Pruebas con documentos ficticios y revisión de comportamiento del reporte real, sin confirmar contabilidad personal. La interfaz de moneda se inspeccionó con una muestra ficticia; los envíos y la confirmación se probaron contra el servidor HTTP real.
