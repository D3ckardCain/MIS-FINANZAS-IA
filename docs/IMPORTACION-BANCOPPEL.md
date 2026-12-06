# BanCoppel: cuenta de paso al libro financiero

La integración confirma el débito del formato PDF conocido y un estado completo de imagen del mismo layout, mediante OCR local. Consulta también [BanCoppel desde imagen](IMPORTACION-BANCOPPEL-IMAGEN.md). BanCoppel se muestra como **Cuenta de paso**: sus depósitos y transferencias no se convierten en inversiones o rendimientos.

## Uso

1. Subir o abrir un PDF o imagen BanCoppel del formato admitido. La aplicación prepara el plan financiero automáticamente.
2. Revisar movimientos, período, apertura/cierre y advertencias. El detalle impreso en orden inverso se interpreta con sus saldos, conservando página/línea o línea OCR y fechas del período interior.
3. Confirmar el plan si está listo. El libro muestra una cuenta operativa con su cierre y fecha, cargos, interés/retención documentados y orígenes pendientes.

La pestaña de inversiones conserva el lector documental y no genera saldo, producto ni transferencia adicional desde la cuenta de paso. Imágenes parciales/multipágina y otros productos o layouts siguen pendientes; la confianza OCR y cada diferencia deben revisarse antes de confirmar.

## Enlace manual de SPEI con otra cuenta

1. En el Libro, elige la reducción BanCoppel y la aportación de la otra cuenta. La lista solo propone patas elegibles con misma unidad e importe; varias opciones iguales permanecen separadas.
2. Revisa descripción, referencia publicada (si existe), fecha y evidencia abierta de ambos documentos. La referencia de origen puede no aparecer en el destino.
3. Declara la propiedad de ambas cuentas y del dinero, prepara el plan y confirma solo si las dos evidencias justifican el vínculo.

El plan liga ambas patas, referencias y localizadores a una versión y un hash. Confirmar no borra ni duplica movimientos: neutraliza principal propio y conserva el efecto por cuenta. Fecha/importe o una referencia aislada nunca crean el enlace. Si falta identidad, la evidencia no basta o hay conflicto, deja las patas pendientes.

## Tratamiento

| Evidencia | Movimiento |
| --- | --- |
| Depósito en efectivo o corresponsal | Aportación a la cuenta con origen pendiente |
| SPEI/traspaso recibido o enviado | Aportación/reducción con contrapartida pendiente |
| Devolución SPEI | Entrada/salida según el detalle; no es rendimiento ni capital externo acreditado |
| Comisión | Cargo operativo separado |
| IVA de comisión | Cargo operativo separado del ISR; no se repite por el resumen |
| Pago de interés explícito | Interés cobrado; si no existe, no se inventa rendimiento |
| Retención cero publicada | Evidencia de ISR cero, sin cargo monetario adicional |
| Saldo inicial/final | Ancla del período, no nueva aportación |

El uso habitual como banco de paso no autoriza a ignorar un interés que sí aparezca en otro estado histórico. Las tasas publicadas se conservan como metadatos, sin estimar intereses. La consulta **Comisiones e IVA** suma esos cargos operativos, mientras que **Interés menos ISR retenido** conserva su alcance específico; no representa una rentabilidad completa después de gastos.

## Controles

- Lectura específica y conciliada de débito, identidad de cuenta única y moneda nacional explícita. El símbolo dólar no identifica por sí solo la moneda; moneda ausente/contradictoria bloquea la confirmación.
- La identidad económica requiere número de cuenta y CLABE completa de 18 dígitos. El libro conserva como clave estable el identificador histórico de cuenta y guarda una huella separada de la CLABE completa para detectar contradicciones entre períodos; no persiste ni muestra el número/CLABE en claro.
- Cada movimiento debe tener sentido de entrada/salida determinado por el saldo y coincidir con el resumen. Se vuelven a cotejar apertura/cierre, aportaciones, retiros, interés, comisiones, IVA e ISR después de normalizar.
- Las fechas MM/DD se resuelven por el período interior, incluso cuando cambia el año. No se usa el nombre del archivo.
- Operaciones iguales en fecha/importe se conservan como evidencias distintas. Identificación por cuenta/documento/página/línea no prueba duplicidad económica entre archivos; períodos superpuestos se bloquean.
- Meses fuera de orden están admitidos. Meses consecutivos deben enlazar apertura/cierre sin ajustes; huecos permanecen visibles.
- Identidad ambigua, diferencias, dirección no reconocida o retención no nula sin detalle admitido bloquean la importación.
- La transacción y versión del plan son las mismas del libro existente: un fallo revierte documento, aprobación, movimientos y cobertura; repetir la confirmación no duplica cantidades.

## Alcance pendiente

Las aportaciones/reducciones quedan registradas, pero su origen no se supone externo ni propio. Las filas SPEI conservan la referencia explícita cuando el formato la etiqueta sin ambigüedad. El panel puede sugerir importes/unidades compatibles; la persona selecciona ambas patas, consulta sus dos originales y confirma propiedad antes del vínculo atómico. La referencia no se usa para enlazar automáticamente ni tiene que coincidir entre estados: si la evidencia no permite reconocer las dos cuentas/patas, se deja pendiente. No se deduplican operaciones por coincidencia casual ni se infiere reinversión.

Se conserva ejecución local/offline sin nuevas dependencias, APIs o servicios obligatorios. Las pruebas usan documentos ficticios; el estado compartido se utiliza para validar generación del plan, sin confirmar contabilidad personal.
