# Mifel: de la lectura al libro financiero

La cuenta a la vista remunerada tiene dos vistas de consulta y una sola identidad financiera. La aplicación no suma el saldo dos veces ni crea una transferencia entre sus pestañas.

## Uso

1. Subir o abrir un PDF Mifel del formato admitido. El plan financiero se prepara automáticamente.
2. Revisar el período, la apertura/cierre, los movimientos, los pares de interés/ISR y las advertencias.
3. Pulsar **Confirmar importación** si el plan está listo. **Libro financiero** mostrará una sola fila de cuenta remunerada Mifel, con su fecha de cierre, interés, ISR y diferencia entre ambos.

La revisión documental y la confirmación financiera siguen siendo acciones distintas. Esta implementación admite un único original de imagen solo cuando contiene el estado completo y legible: resumen y detalle de cuenta, con la sección publicada «Rendimientos y valuación de productos». Las vistas de débito e inversiones siguen describiendo una sola cuenta remunerada.

## Qué se registra

| Dato del estado | Tratamiento |
| --- | --- |
| Cuenta remunerada en ambas vistas | Una cuenta, un período y un solo lote de movimientos |
| Pago de intereses | Interés bruto en la fecha de cobro publicada |
| ISR retenido | Cargo separado, una sola vez por fila; no se repite por el resumen o grupo de rendimiento |
| Interés menos retención | Dato calculado para consulta; no crea un tercer movimiento |
| Transferencia SPEI recibida/enviada | Aportación/reducción con origen pendiente, sin atribuir capital externo o traspaso propio sin evidencia |
| Saldo inicial y final | Anclas documentales, sin convertir apertura en aportación |
| Rango remunerado | Se conserva aparte de la fecha del cobro, aunque alcance el mes siguiente o un fin de semana |
| Tasa, GAT y saldo promedio | Metadatos históricos publicados, sin reconstruir condiciones ausentes |

Los grupos de cobro conservan referencias del interés/retención, importe bruto, ISR, neto y días remunerados en el plan aceptado. El ledger conserva cada movimiento y su evidencia. Los folios se acotan a cuenta/período: no se presupone que sean únicos para todos los años.

El ISR explícito cero se conserva como cero documentado. Un pago de interés explícito de importe cero se conserva como observación, sin crear un movimiento de efectivo inválido. Un campo ausente no se transforma en cero.

## Controles

- El original se vuelve a leer al confirmar. Ambas vistas deben tener extracción específica y el lector debe conciliar resumen, columnas, saldos y referencias.
- La normalización vuelve a comprobar cierre, interés bruto y retenciones.
- Períodos superpuestos se bloquean. Meses fuera de orden están admitidos, pero las aperturas y cierres de meses consecutivos deben coincidir.
- Comisiones/IVA no nulos, otros productos con saldo, conceptos desconocidos o diferencias documentales requieren mapeo adicional; no se ajustan importes para cuadrarlos.
- El mismo mecanismo de Openbank garantiza versión del plan, reintentos idempotentes y transacción completa: un fallo no deja aprobación o movimientos parciales.

El libro distingue instituciones y cuentas por su identidad. Mifel puede coexistir con Openbank en la misma base sin fusionar cuentas, ingresos o retenciones. Las cantidades consultadas corresponden a los períodos importados, no a toda la historia ni al saldo de mercado actual.

## SPEI y revisión manual

El retiro SPEI de Mifel conserva su origen pendiente al importarse. Puede enlazarse manualmente con una aportación compatible de otra cuenta si se seleccionan ambas patas, se revisan las evidencias de los dos estados y se declara la propiedad. El plan conserva la referencia publicada por Mifel, es versionado e idempotente; al confirmar no crea capital externo ni cambia las fechas.

La aceptación Chrome escritorio/móvil usa un estado Mifel y una contraparte Openbank ficticios, confirma el enlace, reabre el libro y abre ambas evidencias. En Windows PowerShell: `$env:FINANZAS_TEST_PYTHON = ".venv\\Scripts\\python.exe"; node tests/browser_transfers_smoke.js mifel`. En Linux/macOS: `FINANZAS_TEST_PYTHON=.venv/bin/python node tests/browser_transfers_smoke.js mifel`.

## Pendiente

La imagen genera líneas OCR ligadas al hash del original, con texto, confianza y coordenadas; todas las líneas deben alcanzar confianza 85, ambas vistas deben conciliar y cada movimiento, grupo de rendimiento y total debe conservar su evidencia. El usuario revisa el plan antes de confirmar. La operación vuelve a comprobar hash y versión, guarda movimientos, plan y auditoría en una transacción idempotente; rollback y reintento están probados.

No se combinan fotos ni páginas múltiples; recortes, OCR ambiguo o de baja confianza, monedas no reconocidas, otros productos con saldo, movimientos sin dirección inequívoca, cargos no desglosados, contrapartes no seleccionadas o ambiguas y correcciones/solapamientos quedan pendientes. No se deduce una comisión, reinversión o capital por coincidencia de fecha/importes, ni se calcula el ISR definitivo del SAT.

La prueba de aceptación Chrome usa únicamente estados ficticios y revisa escritorio/móvil, consulta del original y auditoría. El OCR real local está cubierto por las pruebas de imagen y el ensayo sintético documentado; eso no certifica todos los formatos fotográficos reales.

No hay nuevas dependencias ni llamadas externas: se conserva operación local/offline y sin pagos obligatorios. Pruebas con documentos ficticios; el PDF compartido sirve para validar la generación del plan, sin confirmar movimientos personales.
