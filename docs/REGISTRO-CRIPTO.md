# Registro revisado de BingX, Pionex y depósitos/retiros

## Cargar y registrar una captura

1. Sube la foto/captura y abre su detalle. El OCR propone campos; no registra automáticamente operaciones ni corrige letras confundidas con números. Para una wallet no reconocida, identifícala expresamente como wallet propia; capturas reconocidas como BingX/Pionex no se reclasifican.
2. En **Registro revisado de operación cripto**, identifica la cuenta/subcuenta con un alias estable y selecciona el tipo. Usa siempre el mismo alias para la misma cuenta, y otro para una subcuenta diferente. La plataforma procede de la captura identificada.
3. Abre **Ver captura original**, contrasta los campos y corrige/completa los que falten con tus fuentes. La fecha/hora debe incluir desplazamiento, por ejemplo `2026-01-05T12:00:00+00:00`. No se supone la zona horaria de la plataforma ni la del titular.
4. Acredita el estado y los datos, prepara el registro, revisa sus efectos y confirma. Cambiar un campo exige preparar de nuevo. La marca de revisión documental general no sustituye esta confirmación.
5. Abre **Registro cripto** para consultar operaciones, variaciones registradas por activo y todas las capturas que acreditan cada una.

La nueva entrada del panel permanece separada del libro de efectivo bancario. Las capturas no son estados de cuenta y no publican aperturas o cierres completos.

## Tipos separados

| Tipo | Datos mínimos | Efecto admitido |
| --- | --- | --- |
| Spot compra/venta | Cuenta, fecha con desplazamiento, orden, ejecución, activos base/cotizado, cantidad e importe ejecutado sin comisión, estado ejecutado | Variación de ambos activos y comisión documentada en su propio activo |
| Rendimiento pagado | Cuenta, fecha, identificador de pago, activo, importe y estado pagado | Abono del activo y comisión documentada |
| Depósito/retiro | Cuenta, fecha con desplazamiento, ID de operación y de evento, red, activo, principal positivo con base neto/bruto explícita, tratamiento de fee y estado completado | Variación de activo; fee acreditada como cargo separado a esa cuenta o desconocida. Fee incluida/deducida o tratamiento desconocido bloquea la operación. Wallet requiere TXID visible. |
| Derivado | Orden/ejecución, contratos/unidad, par, fecha y ejecución acreditada; PnL/funding opcionales con activo de liquidación | Observación, sin alterar efectivo o posiciones spot automáticamente |
| Resumen de bot | Bot, fecha y estado resumen; beneficio/activo opcionales | Observación, sin sumar beneficio a los fills o al rendimiento pagado |

El importe spot es el ejecutado **sin comisión** y debe acreditarse; no se obtiene multiplicando precio por cantidad. Una compra reduce el activo cotizado y aumenta el base; una venta hace lo contrario. La comisión puede estar en cualquiera de ellos o en un tercer activo. No se convierte USD en USDT, ni entre activos/monedas.

Comisión ausente queda desconocida: importe y activo deben estar ambos acreditados o ambos ausentes. Cero exige importe cero y activo explícitos. Comisiones negativas/rebajas requieren otro tipo acreditado y no se absorben como una comisión positiva. El precio publicado permanece en la evidencia OCR; no se deduce costo fiscal ni ganancia realizada de la variación registrada.

## Duplicados e identidad

- Spot/derivado: plataforma + cuenta/subcuenta + familia + orden + **ejecución**. Una orden puede tener varios fills. Una orden sin ejecución no identifica una operación completa.
- Pago de rendimiento: plataforma + cuenta + identificador de pago.
- Bot: plataforma + cuenta + bot + instante del resumen. Otro instante es otra observación, no otro ingreso.
- Depósito/retiro: plataforma + cuenta + tipo + red + ID de operación + ID específico de evento. TXID no identifica por sí solo un evento.

IDs conservan mayúsculas/minúsculas. Alias de cuenta se normalizan en espacios y mayúsculas para evitar variantes accidentales. Las fechas con desplazamientos distintos que representan el mismo instante se normalizan a UTC. No se trunca precisión superior a microsegundos.

Dos fotos de la misma identidad y los mismos datos añaden evidencia a una sola operación. Una segunda foto con datos incompatibles queda pendiente: no sobrescribe ni duplica lo confirmado. Completar una comisión desconocida previamente confirmada requiere resolver ese conflicto; no se actualiza silenciosamente.

## Qué significan las variaciones

**Variación registrada no es saldo actual.** No se acredita todo el historial ni saldos iniciales. En cada captura se declara si el principal es `net` o `gross` y si una comisión está `separate` (cargo adicional independiente), `included` (incluida/deducida del principal) o `unknown`. Solo se registra el efecto cuando el tratamiento es separado; la fee se suma como cargo de la cuenta en una variación propia. Una fee incluida/deducida o con tratamiento desconocido deja la captura pendiente: el flujo no calcula el otro extremo ni adivina quién pagó. Para proponer un traspaso ambas patas deben tener importe/base exactamente iguales; el enlace nunca resta fees para cuadrarlas. Una comisión ausente sigue desconocida y no equivale a cero. No registres la misma comisión de red en ambas capturas como dos cargos sin evidencia de dos cargos. No se calculan tenencias globales, costo por lote, resultado fiscal, conversión a MXN o ISR.

Una propuesta se muestra solo cuando existe un único par compatible de ida y vuelta. Si hay varias patas con el mismo TXID/principal, no se sugiere ni permite confirmar un enlace ambiguo; Registro cripto muestra el motivo pendiente. Sin TXID, activo/red/principal/base idénticos o con distinta red, activo, importe, fee que cambia el principal, tratamiento de comisión no separado, puentes, tramos o conversiones, se requiere más evidencia y no se crea una pareja.

Para redes EVM reconocidas (Ethereum/ERC-20, Polygon, Arbitrum, Optimism, Base, BNB Smart Chain y otras indicadas explícitamente por el validador), se acepta TXID hexadecimal de 32 bytes con o sin `0x`. El valor escrito se conserva literalmente en la operación/evidencia. Solo la comparación de conciliación quita prefijo y normaliza mayúsculas en esas redes, de modo que formatos equivalentes producen un candidato único. No se aplica esa equivalencia a otras redes; el prefijo `0x` allí se rechaza y TXID con distinta representación permanece sin conciliar.

## Traspasos propios por tramos

La conciliación por tramos requiere que el usuario marque cada operación confirmada en el selector: exactamente un retiro frente a dos o más depósitos, o dos o más retiros frente a exactamente un depósito. No se generan grupos sugeridos por importes coincidentes. El plan versionado muestra la selección y exige confirmar la propiedad de todas las cuentas.

Todas las patas requieren TXID y comparten activo, red y base neto/bruto. Los principales de cada lado se suman con `Decimal` exacto y ambas sumas deben coincidir; no hay tolerancia, prorrateo ni ajuste automático. Cada operación mantiene su ID de evento, TXID publicado, fecha, fee y documentos de evidencia. El registro de grupo conserva las referencias a cada pata; la neutralización global excluye únicamente su componente principal y mantiene los cargos de comisión.

La confirmación de grupo y sus patas se guarda en una transacción SQLite. El plan incorpora hash de estado; una edición concurrente lo invalida. En la interfaz, cada cambio de patas o propiedad incrementa una versión de selección: respuestas de plan con versión antigua se descartan, y la confirmación comprueba que selección/propiedad aún coinciden con el plan. Las patas son únicas entre enlaces simples y grupos, reintentos/reapertura no duplican el grupo y fallos intermedios revierten todo. Diferencias, base/activo/red distintos, cuentas que se cruzan, comisión incluida/desconocida, patas sin TXID, puentes y conversiones quedan sin conciliar. No hay consulta blockchain.

El PnL realizado/no realizado, funding y beneficio de bot son observaciones de esas capturas; no se suman al registro spot ni se presentan como efectivo conciliado. Un resumen no se duplica con operaciones subyacentes. Futuros/contratos, bots y pagos requieren sus identificadores y campos específicos.

## Persistencia y alcance

SQLite local separado (`.crypto.sqlite3`) conserva operaciones y relación de evidencias con revisión original. El archivo de bandeja conserva la imagen. Confirmación atómica, documento/versión y hash del plan/libro impiden confirmar un plan desactualizado; cualquier fallo revierte operación y evidencia. Reintentar/reabrir no duplica registros. No se escribe al ledger bancario para inventar saldo o interés en pesos.

PDF no se trata como captura cripto. Campos ausentes o de baja confianza requieren revisión, no cero automático. Sin conexión blockchain/API. No cubre puentes, conversiones, diferencias no explicadas, conciliación de patas con bases o tratamiento de fee distintos, posiciones/futuros ni correcciones económicas posteriores.

Funciona localmente sin Internet con los extras OCR ya existentes. No incorpora paquetes, APIs ni servicios de pago nuevos. GitHub solo se necesita para actualizar el código y sus pruebas, no para registrar capturas.

## Pruebas

Pruebas exclusivamente ficticias: OCR revisable, compra/venta, activo de comisión, desconocido/cero, fotos y fills repetidos, cuentas/plataformas/USD/USDT, identidad en conflicto, estados/IDs/unidades/importes/horas, precisión decimal, pagos, futuros/bots observados, atomicidad/reapertura, depósitos/retiros, bases bruto/neto, diferencia de principal por comisión, candidato ambiguo, rollback después de insertar el enlace, idempotencia antes y después de reabrir, revisión/hash, PDF rechazado y HTTP con OCR real y sintético.

Chrome automatizado prueba apertura de la captura original, edición/revisión spot, plan antes de confirmar, registro por activo separado del banco y ancho móvil. También valida la selección explícita de tramos, plan y confirmación en escritorio y móvil. Los flujos Nu y traspasos permanecen en la suite. Las capturas de prueba son ficticias y se conservan un día.


## Validación publicada

[707 pruebas y flujos Chrome de Nu, traspasos y cripto aprobados](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42381269241). Capturas de revisión de la imagen, registro en escritorio y móvil inspeccionadas con datos ficticios. El flujo de navegador confirma una ejecución spot y comprueba sus variaciones nativas sin crear movimientos bancarios.

Entorno Tesseract 5.5.5/Leptonica 1.87.0 y modelos `eng`/`spa`: procedimiento reproducible local en [ENTORNO-TESSERACT-WINDOWS.md](ENTORNO-TESSERACT-WINDOWS.md). Las capturas/operaciones de esta rama son ficticias; la lectura OCR no equivale a conciliar un saldo completo.


## Fees que explican importe recibido y traslados internos

Los eventos de depósito/retiro conservan `principal_amount`, importes enviados/recibidos, comisión, activo, pagador y tratamiento por separado. Desconocido permanece `null`; no se calcula una comisión por diferencia. Una fee incluida en la cantidad transferida solo se concilia en el mismo activo, con pagador remitente y diferencia Decimal exacta acreditada.

Si se confirma la pareja/tramo, el principal propio se neutraliza globalmente y las variaciones por cuenta permanecen visibles. Una fee en activo distinto solo se admite como cargo separado con activo, cuenta de cargo y referencia única explícitos, pagador titular compatible y evidencia de la operación. Se registra una sola salida negativa en esa cuenta/activo; no modifica ni reconcilia el principal y no se convierte. Una fee acreditada explícitamente a cargo de la plataforma o un tercero se conserva con activo, importe, referencia, pagador y evidencia, exige tratamiento separado y no admite cuenta de cargo propia ni produce efecto patrimonial del usuario. Si no hay evidencia/referencia o hay contradicción, permanece pendiente. La referencia de cargo repetida en otra operación bloquea la segunda confirmación para impedir duplicados. Si la paga el titular, faltan su cuenta/referencia o el pagador es incompatible; si la paga plataforma/tercero, falta la referencia, o si existen datos contradictorios o importe desconocido, la comisión queda pendiente. Puentes, conversiones y valoraciones quedan fuera.

Para traslados internos sin TXID, cada pata requiere una referencia interna explícita idéntica y selección manual. El selector no propone parejas basadas en esa referencia ni en fecha/importe; el usuario selecciona, declara propiedad, consulta evidencia, revisa origen/destino, principal, fees y hash del plan antes de confirmar. Plan versionado, transacción, idempotencia, rollback y bloqueo de patas reutilizadas se mantienen. Falta una referencia/evidencia común o una cuenta propia no acreditada: queda pendiente.

Validación local del incremento (2 de diciembre de 2026): suite completa **736 aprobadas** con Tesseract local; 41 pruebas de libro cripto y prueba HTTP de fee explicativa/traslado interno sin TXID aprobadas. Chrome real prueba selección y confirmación interna sin TXID con referencia ficticia, además de registros y tramos, escritorio/móvil sin desbordamiento. La aprobación remota aún depende de Actions para el commit del PR.
