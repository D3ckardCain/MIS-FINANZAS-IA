# Fondeadora: cuenta operativa y evidencia de inversión

El lector PDF optativo reconoce estados de cuenta y reportes de movimientos de los formatos observados. Conserva el emisor impreso Fondea Technologies o Apoyo Múltiple y la identidad de la cuenta, sin inferir relaciones jurídicas por el nombre comercial.

```bash
python -m finanzas.readers estado.pdf --institution fondeadora --lane debit --reconcile
python -m finanzas.readers estado.pdf --institution fondeadora --lane investments --reconcile
```

## Dos alcances

La vista débito revisa efectivo operativo. La vista inversiones conserva candidatos de traspasos internos y Apartados, con `scope=investment_transfer_evidence` e `investment_balance=None`. No representa un lector completo de estados de Bóveda ni usa el saldo operativo como capital invertido.

El origen de la evidencia es la cuenta operativa identificada. El destino de un traspaso sigue pendiente hasta identificar la inversión correspondiente; no se crean productos ni cuentas nuevas por una descripción.

La bandeja muestra el producto de Apartados únicamente cuando aparece en el documento y lo agrupa junto con su período. Una etiqueta observada no acredita por sí sola un saldo, un contrato ni rendimiento.

## Revisión manual de Bóveda/Apartados

En la vista **Inversiones**, el flujo admite PDF con texto e imágenes leídas por OCR local. El OCR solo propone evidencia. El titular revisa el original y transcribe el nombre y referencia de producto/cuenta, período, saldos inicial/final, totales de rendimiento bruto/ISR y cada fila de movimiento. Cada importe necesita una cita literal y un localizador `pagina N, linea M` que coincida con el texto extraído; producto, referencia, moneda MXN y rango de fechas también deben constar en el original. Se solicita una declaración explícita de titularidad y que se hayan revisado todas las filas.

La preparación bloquea fechas fuera del período, identidad o moneda desconocidas, citas/etiquetas ambiguas, filas repetidas, importes que no estén impresos, totales de rendimiento/retención distintos de sus filas y cualquier ecuación que no reconstruya exactamente el cierre. Las citas para rendimiento bruto total e ISR total deben identificar el agregado publicado (`total`, acumulado o período/mes); el rendimiento y cada fila clasificada como interés deben decir expresamente bruto. Texto neto, mezcla neto/bruto o una etiqueta sin base clara se bloquea aunque el cierre cuadre por omisiones compensadas. Una fila individual tampoco sirve como evidencia del total. No se rellenan campos ausentes con cero.

La identidad de cuenta/producto permanece estable entre períodos; la clave de idempotencia del documento usa además el período, para aceptar meses sucesivos sin duplicar cuenta o movimientos. La evolución conserva una fila por período.

Si un mismo original contiene varios productos, transcribe, prepara y confirma cada producto por separado desde la misma vista del documento. También puedes preparar la cuenta operativa y Bóveda/Apartados en cualquier orden. Cada componente mantiene su clave de idempotencia; se agrega al lote/auditoría del original sin descartar lo pendiente, y reintentar un componente confirmado no impide confirmar los demás ni lo duplica. Períodos de producto diferentes conservan su cuenta y evidencia propias. Cada confirmación de componente es atómica; un error al añadir otro revierte ese intento y conserva las importaciones anteriores.

El usuario confirma un plan versionado; los fallos de escritura revierten el lote del producto.

Capital se registra separado, con origen pendiente; no se contabiliza como aportación externa ni se afirma una transferencia propia sin seleccionar y acreditar su contrapartida. El rendimiento y el ISR se importan como movimientos separados solo con filas y totales expresos. Una línea neta, comisión u otro movimiento no modelado permanece pendiente. El cierre de inversión es el que cubre el período documentado, no un saldo actual.

Los fixtures de esta integración son sintéticos. El repositorio no contiene muestras personales ni una plantilla pública completa de estados de Bóveda; la [ayuda oficial de Apartado a plazo](https://ayuda.fondeadora.com/es/articles/7893797-apartado-a-plazo) indica dónde consultar saldo y movimientos en la aplicación, pero no define un formato descargable que este lector pueda asumir. Un layout distinto o evidencia insuficiente se conserva pendiente.

## Formatos y campos no informados

- Estado de cuenta: saldo inicial/final, compras, depósitos, retiros, comisiones, interés y retención de la cuenta operativa. Puede incluir una tabla de cargos, abonos y saldo.
- Reporte de movimientos: depósitos/gastos y, cuando consta, una tabla de cantidades firmadas. No informa necesariamente saldos, interés, retención o tasas; esos campos se mantienen como `None`.
- Un campo porcentual vacío se conserva desconocido. Un porcentaje explícito de cero se conserva como cero, sin aplicarlo a una Bóveda.
- Un documento con solo resumen no demuestra ausencia de traspasos internos o inversiones. Una tabla presente y vacía se distingue de una tabla no incluida.

## Conciliación

Se verifican las fechas internas, la CLABE, las columnas monetarias, los saldos corrientes y los conceptos publicados del resumen. Los reportes permiten contrastar depósitos/gastos identificables, pero no cerrar un saldo que no publican.

Una comisión operativa solo se importa cuando aparece como cargo separado en el detalle y la suma Decimal de esas filas coincide exactamente con el total de comisiones publicado. Se conserva como `comision`, aparte de retiros/principal, con la fila original como evidencia; la validación del resumen y la idempotencia impiden omitir o duplicar el cargo. Una comisión sin detalle, con monto contradictorio o sin total publicado bloquea la importación. Penalizaciones y otros conceptos siguen pendientes; no se deducen por diferencias de saldo.

Los traspasos internos reducen/aumentan la cuenta operativa. Los conceptos de Apartado pueden ser abonos o cargos; no se trata un abono completo como interés ni una cancelación como aportación externa. No se deduce rendimiento ni reinversión por la diferencia entre dos importes aislados.

Una secuencia de detalle puede conciliar aunque el resumen omita un concepto. Se conservan ambas representaciones y la diferencia exacta, sin ajuste ficticio. La vista inversiones nunca queda conciliada como posición de inversión con estos documentos operativos. Ningún resultado habilita importación automática.

La cobertura deduplica archivos SHA-256 y comprueba fechas. Solo compara continuidad de saldo cuando cierre y apertura están informados; dos valores desconocidos no se cuentan como coincidencia. Un mismo mes puede estar cubierto por un reporte limitado sin disponer del estado detallado de la inversión.

## Extracción y límites

Algunos PDF presentan espacios de fuente dentro de palabras, números y porcentajes. Se normalizan solo campos reconocidos, preservando el original y página/línea. Las fechas de extracción estándar se contrastan con las de disposición visual cuando ambas son legibles. No se aplica una eliminación global de espacios a las descripciones económicas.

No hay ID económico único por operación. No se deduplican filas por importe/fecha ni se enlazan cuentas por coincidencia de titular. La revisión manual de Bóveda/Apartados admite el período y componentes exactos que el titular transcriba y cite; contratos, vigencias/vencimientos, tasas históricas, reinversión y formatos incompletos siguen pendientes.

El OCR local sigue disponible para ambas vistas y no hereda conciliación PDF. Los originales y los informes privados no se publican. Sin APIs nuevas, costos obligatorios, importación de Excel ni cálculo fiscal anual.

## Confirmación en la aplicación

Los estados operativos completos y conciliados se conectan al ledger mediante un plan. Bóveda/Apartados requiere transcripción manual y citas verificadas del PDF/OCR, MXN inequívoco, conciliación Decimal y confirmación versionada; los reportes operativos sin saldos y los conceptos aún sin mapeo permanecen pendientes. Ver [manual de importación y revisión Fondeadora](IMPORTACION-FONDEADORA.md).
