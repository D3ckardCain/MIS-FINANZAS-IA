# Decisiones y alternativas

## D001 — Base local sin dependencias externas obligatorias

**Decisión:** núcleo Python con biblioteca estándar y persistencia SQLite local implementada en el segundo incremento.

**Ventajas:** ejecución offline, portabilidad, sin API ni suscripción obligatoria; pruebas reproducibles.
**Costo y límites:** requiere equipo propio y Python; no ofrece por sí solo acceso remoto, sincronización ni cifrado; las copias de la base se gestionan mediante Store.
**Alternativas:** servicios alojados pueden simplificar despliegue pero sus cuotas, tarjeta y continuidad deben verificarse antes de seleccionarlos.
**Revisión:** escoger interfaz y distribución cuando el flujo documental esté definido. No se eligió un proveedor de nube.

## D002 — Dos niveles de aportación

**Decisión:** aportación a una inversión y capital externo global son conceptos separados. Un traslado propio conserva retiro y aportación enlazados.
**Ventaja:** permite explicar el saldo de cada cuenta sin inflar el patrimonio.
**Límite:** los vínculos pendientes o importes distintos exigen conciliación, no emparejamiento por coincidencia casual.
**Primera implementación:** pares del mismo importe/unidad y origen, entre dos cuentas distintas; fechas efectivas pueden diferir.
**Pendiente:** asignaciones múltiples, comisiones de red, conversiones y dinero en tránsito. No sumar cuentas en distintas unidades como si fueran MXN.

## D003 — Evidencia antes de automatización

**Decisión:** comenzar con estados reales revisados, adaptador por formato y vista previa antes de confirmar. Excel solo como referencia posterior.
**Ventaja:** evita trasladar errores de fórmulas o suposiciones a la base.
**Límite:** necesita revisión inicial por institución y seguimiento de faltantes.

## D004 — Separar cobro, reinversión y fiscalidad

**Decisión:** rendimiento cobrado, retención y traslado a nuevo contrato son movimientos distintos.
**Ventaja:** renovación no duplica ingreso ni nueva aportación externa.
**Límite:** el primer núcleo no calcula tasas, intereses futuros, costo fiscal ni declaración; tampoco atribuye automáticamente capital/interés a un traslado.

## D005 — Repositorio público con datos sintéticos

**Decisión:** registrar requisitos, código, problemas y soluciones generales; mantener estados y datos privados fuera de Git.
**Ventaja:** documentación revisable sin publicar información financiera.
**Límite:** el historial público no sustituye el archivo privado ni la futura auditoría local de movimientos.
**Prevención:** exclusiones de Git para formatos documentales y bases locales; no sustituyen revisar cada cambio antes de publicarlo.

## D006 — Entregas pequeñas verificables

**Decisión:** cerrar un incremento funcional por vez con pruebas que comprueben reglas financieras.
**Ventaja:** discutir problemas concretos y preservar decisiones.
**Límite:** una prueba del núcleo no valida un importador, una tasa contractual o una obligación fiscal.

## D007 — Persistencia con revisión y versiones

**Decisión:** SQLite local, importes Decimal como texto y lotes transaccionales. Las correcciones crean versiones con motivo y control de versión esperada.
**Ventajas:** conservación de evidencia e historial, recuperación local y ausencia de suscripción.
**Límites:** un escritor a la vez; validación del ledger completo en memoria. No guardar archivos originales dentro de la base en este incremento.
**Alternativa:** otro motor relacional si el volumen o la concurrencia lo justifican; el modelo de IDs/evidencia y los valores decimales son portables.

## D008 — Pruebas de disco en GitHub, aplicación independiente

**Decisión:** CI con Ubuntu estándar solo en repositorio público; sin artifacts ni cachés. Ejecución local de pruebas sigue siendo suficiente para desarrollar.
**Costo verificado:** los runners estándar en repositorios públicos no generan cargos de cómputo según [GitHub](https://docs.github.com/en/billing/concepts/product-billing/github-actions), consultado el 2026-11-03.
**Límites:** conexión, disponibilidad y políticas de GitHub; el workflow se omite si el repositorio pasa a privado. No se usan runners de mayor capacidad ni servicios de pago.

## D009 — Dos lectores y dos vistas por institución

**Decisión del titular:** categorías separadas, instituciones dentro de ellas y dos vistas por institución: Cuenta de débito e Inversiones. Resumen global aparte.
**Implementación inicial:** OpenbankDebitReader y OpenbankInvestmentReader procesan secciones independientes del mismo documento.
**Ventaja:** trazabilidad del dinero sin mezclar gasto operativo con rendimiento ni duplicar transferencias.
**Límites:** no todas las plataformas tienen débito; mostrar No aplica. La navegación aprobada está especificada, todavía no construida.

## D010 — Vista previa antes de importar

**Decisión:** los lectores de Openbank devuelven datos y controles, sin guardar ni aprobar.
**Ventaja:** la revisión de evidencia e identidad ocurre antes del registro.
**Límite:** ausencia de referencias estables o formato desconocido debe resolverse; un saldo que cuadra no basta para autorizar una importación automática.

## D011 — Imágenes como evidencia con OCR local

**Decisión del titular:** todos los lectores admitirán foto/captura cuando no haya PDF; BingX/Pionex usarán capturas de operaciones.
**Implementación:** Tesseract local y Pillow. El OCR conserva texto, coordenadas, confianza y huella original; no crea movimientos.
**Ventajas:** funcionamiento offline después de instalar dependencias, sin tarjeta, API de pago ni envío a proveedor OCR. Modelos y formatos portables.
**Límites:** instalación del ejecutable/modelos, consumo del equipo propio, calidad de imagen y revisión necesaria. No hay carga visual ni archivo de originales implementados.
**Cripto:** unidades explícitas, Decimal, órdenes/fills distintos, PnL por tipo y bot separado de sus operaciones. No se supone que la captura sea el historial completo.

## D012 — La aplicación procesa; el chat desarrolla y verifica

**Aclaración del titular:** los PDF compartidos sirven para programar/probar. La prioridad es que el usuario suba los documentos a la aplicación y esta organice y procese sus datos. La ausencia temporal de estados no bloquea el desarrollo.
**Implementación:** interfaz web local con biblioteca estándar, JavaScript/CSS locales y SQLite documental separado del ledger. Conserva originales, salidas por vista y revisión versionada. Sin dependencias nuevas, nube o pagos obligatorios.
**Límites:** esta entrega archiva y consulta extracciones; falta normalizar y confirmar operaciones financieras en el ledger. No confundir revisión documental con importación contable. Procesamiento secuencial, PDF escaneado multipágina y constancias visuales pendientes.

## D013 — Plan financiero y anclas documentales por período

**Decisión:** primera normalización confirmable para Openbank PDF. Plan recalculado desde el original, revisión y estado del ledger; confirmación en una única transacción con aprobación/evidencia/cobertura.
**Ventaja:** reintentos no duplican, fallos no dejan importaciones parciales, y traspasos internos mantienen reducción/aportación enlazadas.
**Historia:** apertura y cierre se conservan como anclas por período; no se generan aportaciones ni aperturas mensuales acumulables. Esto admite meses fuera de orden. El libro muestra el último cierre documental por cuenta y fecha; el neto de movimientos del ledger sin apertura no se presenta como saldo total.
**Límites:** sin deduplicación económica inferida entre documentos: solapamientos bloqueados, huecos visibles y diferencias de continuidad pendientes. Orígenes de débito desconocidos no se cuentan como capital externo acreditado. Las demás instituciones conservan sus lectores, sin confirmar automáticamente sus salidas.

## D014 — Mifel comparte cuenta entre las dos vistas

**Decisión:** las pestañas operativa e inversión representan la misma cuenta remunerada. Se confirma un solo período y un lote único, con origen SPEI pendiente y sin transferencia ficticia entre pestañas.
**Cobros:** interés bruto e ISR de filas se conservan separados; los grupos netos y el resumen no originan movimientos adicionales. Fecha de cobro y rango remunerado permanecen independientes. Tasas/GAT se guardan como datos históricos.
**Control:** cuenta/período/folio identifica cada fila del formato; solapamientos se bloquean. Se reutilizan transacción atómica, versión del plan, anclas y continuidad. El libro distingue institución y cuenta, con interés menos ISR explícito para consulta.
**Límites:** falta enlace entre instituciones, correcciones, otros productos y confirmación desde imágenes. La retención no determina por sí misma el impuesto anual.

## D015 — BanCoppel como cuenta de paso

**Decisión:** confirmar débito como aportaciones/reducciones operativas con origen pendiente, sin inferir rendimiento, capital externo o transferencia propia. Comisiones e IVA son cargos de filas, separados del ISR. Solo un interés explícito es ingreso por interés.
**Identidad y moneda:** cuenta única y leyenda de moneda nacional requeridas; símbolo dólar, ausencia o contradicción no acreditan MXN. Fechas se resuelven por el período interior, incluido cambio de año.
**Control:** anclas y continuidad de períodos, evidencia por fila, bloqueo de solapamientos, confirmación atómica y reintentos idempotentes. Depósitos iguales legítimos se conservan; no se enlazan por coincidencia de importe/fecha.
**Límites:** falta conciliación entre instituciones/origen de efectivo y devoluciones, otros productos, imágenes y formatos con retención no nula. No se abre una inversión desde la pestaña adicional.

## D016 — DiDi: interés incluido en depósitos y cuenta compartida

**Decisión:** confirmar una cuenta y un período compartidos por las dos vistas. Los depósitos del resumen incluyen interés, pero el ledger registra capital e interés por sus filas, sin sumarlos dos veces.
**Identidad:** referencia de operación acotada a cuenta/período; se conservan continuaciones, fechas y evidencia. Operaciones iguales con folios distintos permanecen separadas; estados solapados se bloquean.
**Condiciones:** tasas y texto de escalones/topes se guardan como información histórica del estado; fecha de cálculo no se interpreta como inicio contractual ni se aplica una tasa única.
**Límites:** transferencias con origen pendiente, retención no nula sin formato admitido bloqueada, sin reinversión inferida o cálculo SAT. Reutiliza controles de normalización, continuidad, versiones y transacción atómica.

## D017 — Fondeadora operativa y moneda acreditada o revisada

**Decisión:** confirmar únicamente estados operativos completos y conciliados. Reportes sin apertura/cierre permanecen evidencia parcial; saldo operativo cero no acredita saldo cero de Bóveda. Traspasos/Apartados registran flujo operativo con origen/destino pendientes, sin cuenta o propiedad inventada.
**Moneda:** la extracción conserva moneda desconocida si no aparece. La aplicación permite revisión explícita MXN para ese documento, vinculada al plan/revisión y conservada al confirmar. No puede sobrescribir moneda extranjera/contradictoria ni habilitar otros conceptos faltantes.
**Control:** apertura/cierre y totales normalizados, fechas sin reordenar, conceptos no mapeados bloqueados, tasas vacías distintas de cero y transacción/idempotencia existentes. Sin nuevas dependencias, servicios, tablas de preferencias globales o cambios al original.


## D018 — Plata: dos productos y un lote indivisible

**Decisión:** confirmar débito y ahorro como cuentas distintas, con agregado solo de control. Cashback es aportación con origen propio de cashback; su transferencia explícita y única reduce origen y aporta a destino sin capital externo adicional. SPEI conserva origen pendiente.
**Interés e ISR:** registrar filas una sola vez; no duplicar depósitos/rendimientos combinados, retención informativa global o anexo fiscal. El cero publicado se conserva por producto; no equivale a impuesto anual definitivo.
**Fechas y límites:** fecha efectiva de cargo, con fecha de operación separada. Cualquier fila fuera del corte bloquea ambos productos, sin cambiar fechas o importar parcialmente. No se infiere reinversión. Comisiones/IVA no nulos, otros productos e imágenes requieren adaptación.
**Control:** identidad, moneda, pares únicos, totales normalizados, continuidad, versiones, atomicidad e idempotencia. Referencias ausentes no se inventan; operaciones iguales mantienen evidencia distinta. Sin servicios o dependencias nuevos.


## D019 — SuperTasas: efectivo confirmado y contratos observados

**Decisión:** confirmar una sola cuenta de efectivo a la vista; guardar posiciones fechadas en el plan como observaciones, sin cuentas/contratos económicos inventados ni sumar proyecciones al saldo. Aperturas reducen efectivo; retornos de principal son aportaciones, sin ganancia, origen externo o reinversión supuestos.
**Cobros:** interés a la vista desde la fila, sin duplicar abonos. ISR cero solo acredita el producto publicado. Pagos de interés a plazo sin desglose acreditado de bruto/retención, impuestos/comisiones no nulos y posiciones inconsistentes bloquean el lote.
**Moneda y contraseña:** unidad desconocida si no está acreditada; revisión MXN por documento, sin sobrescribir moneda extranjera. Para PDF protegido, contraseña transitoria enviada en el cuerpo de las solicitudes locales para releer el original; no se guarda, no forma parte de la huella del plan y se elimina de memoria al abandonar/confirmar.
**Límites:** cartera histórica de contratos, fiscalidad de cobros a plazo, reinversión y enlaces entre instituciones pendientes. Se reutilizan continuidad, versiones, atomicidad y reintentos; sin dependencias o servicios nuevos.


## D020 — Hey: efectivo pagado y renovación pendiente

**Decisión:** confirmar pagos de una cuenta operativa; guardar pagarés, resumen de inversiones y renovación como evidencia fechada del plan, sin otra cuenta, capital externo supuesto o cartera contractual inventada. Principal devuelto aporta a efectivo y la nueva apertura lo reduce.
**Rendimiento e ISR:** interés bruto y retención de filas, una vez. Neto del resumen, devengo incluido en saldo y proyecciones contractuales son conceptos distintos. Las cuatro evidencias de renovación se conservan como propuesta sin aprobar reinversión ni duplicar el interés.
**Control:** exigir conciliación de ambas vistas; diferencias contractuales bloquean todo el lote aunque efectivo cuadre. Referencias iguales admiten categorías diferentes; fechas, columnas, continuidad, versiones, transacción e idempotencia preservadas.
**Moneda y acceso:** unidad desconocida si no se acredita; revisión MXN por documento sin sobrescribir moneda extranjera. Contraseña temporal para lectura y confirmación de PDF cifrado, sin persistirla. Sin nuevas dependencias ni servicios.
**Límites:** no se reconstruye composición del saldo anterior de pagarés, cartera histórica, reinversión o patrimonio total; imágenes, pagos parciales, comisiones operativas y conceptos nuevos requieren adaptación.


## D021 — Kapital y devolución de comisión sin capital artificial

**Decisión:** confirmar efectivo de ambos formatos, con pagarés/saldos de inversiones como observaciones fechadas. Principal devuelto aporta y apertura reduce efectivo; sin contrapartida, capital externo, equivalencia contractual o reinversión supuestos.
**Timbrado:** añadir tipo `devolucion_comision` al núcleo, positivo y sin origen de capital. Conservar cargo/descuento como movimientos distintos incluso con folio común. Saldo incluye ambos; interés y capital externo los excluyen. Cargos del resumen financiero muestran comisiones menos devoluciones.
**Cobros:** interés/ISR pagados desde sus filas sin sumar componentes otra vez al resumen. Campos futuros desconocidos del formato anterior siguen nulos. Las proyecciones no generan impuesto o ingreso efectivo.
**Control:** ambas vistas conciliadas, identidad, moneda explícita/revisada, categorías por folio, saldos, continuidad, versiones, atomicidad e idempotencia. PDF protegido con contraseña temporal, sin persistirla; sin nueva migración SQL, dependencia o servicio.
**Límites:** cartera contable de contratos, equivalencias/vencimientos entre documentos, reinversión, imágenes y conceptos nuevos pendientes. Interés/ISR no nulo de cheques y comisiones anteriores requieren mapeo específico.


## D022 — Doopla: principal, interés, IVA y retención desconocida

**Decisión:** confirmar una cuenta de efectivo con componentes de cada pago; préstamos, valor de plataforma y atrasos son observaciones fechadas. Devolución de principal/cancelación aportan y la inversión reduce efectivo, sin contrapartida, capital externo o reinversión supuestos.
**Núcleo:** IVA recibido, IVA pagado y recompensa como tipos distintos; no afectan capital externo, interés o ISR. Comisión agrupada se registra con IVA una vez; desglose publicado conserva evidencia sin cargos duplicados.
**Retención:** ausencia no equivale a cero. El total y neto quedan desconocidos si cualquier período tiene retención desconocida; retención documentada se expone como subtotal de cobertura parcial. Cero explícito conserva su evidencia.
**Control:** exigir ambas vistas, componentes y cartera conciliados; conservar signo del IVA, fechas y pagos iguales legítimos. Continuidad de efectivo/plataforma y bloqueo de anexo idéntico con actividad de capital, en ambos órdenes de meses.
**Acceso y límites:** moneda acreditada/revisada por documento y contraseña transitoria para PDF cifrado. Sin nuevas tablas SQL, dependencias o servicios. Cartera contable por préstamo, reinversión, fiscalidad anual, enlaces y confirmación desde imágenes pendientes.


## D023 — Fintual: efectivo del portafolio sin valuación como ingreso

**Decisión:** confirmar una cuenta de efectivo del portafolio, con compras/ventas como reducción/aportación de origen pendiente y gastos por columnas. Posiciones, costo promedio, variación, porcentaje, pendientes y total se conservan como observaciones; no se crea otra cuenta o un patrimonio confirmado.
**ISR:** cifra informativa conservada íntegra, sin cargo adicional de efectivo ni retención cero ficticia. Retención/neto de efectivo desconocidos hasta acreditar asignación; no se deriva impuesto anual o ganancia realizada.
**Control:** lectura específica y conciliación completa, signos, moneda documentada, evidencia por fila/componente, continuidad de efectivo, versiones, atomicidad y reintentos. PDF protegido con contraseña transitoria; sin nuevas tablas, dependencias o servicios.
**Límites:** unidades, costo por lote, continuidad de posiciones/pendientes, atribución fiscal, reinversiones y confirmación desde imágenes pendientes. El cierre del libro está rotulado como efectivo del portafolio.


## D024 — Alpaca: dividendos USD e impuesto extranjero separados

**Decisión:** confirmar una cuenta de efectivo USD; operaciones, posiciones, costo y resultados quedan como observaciones sin cartera contable de lotes. Compra reduce y venta aporta efectivo con origen pendiente, sin ganancia realizada o capital externo supuestos.
**Núcleo:** tipos separados para dividendo cobrado y retención extranjera; esta última admite cero explícito y reduce efectivo, sin afectar interés o ISR mexicano. La consulta separa ingresos y retención extranjera, sin conversión a MXN ni acreditamiento fiscal automático.
**Control:** conciliar ambas vistas, Holdings frente a Ending Value, ingresos/cargos, operaciones y comisiones. Memopost excluido del efectivo solo con importe/comisión cero; otros efectos, instrumentos no admitidos o guiones monetarios quedan bloqueados. Acumulados anuales no generan cobros otra vez.
**Acceso y límites:** contraseña transitoria para PDF protegido; continuidad, versiones, atomicidad y reintentos existentes. Sin nuevas tablas/dependencias/servicios. Lotes, fiscalidad mexicana, conversión documentada, contrapartidas e imágenes pendientes.


## D025 — Fintual como institución; Alpaca solo custodio/formato

**Corrección explícita del titular:** no registrar la institución como Alpaca. Confirmado Fintual como institución para el portafolio USD; Alpaca conserva únicamente el rol de custodio/proveedor y lector técnico.
**Implementación:** detección y selección manual asignan Fintual con perfil de origen Alpaca, custodio y unidad USD separados. Catálogo/panel sin institución Alpaca. Fintual fondos MXN y acciones USD mantienen cuentas, monedas y planes distintos; nuevos documentos financieros se registran con institución Fintual.
**Compatibilidad:** presentación de documentos/lotes antiguos corregida sin reescribir originales, revisiones o planes auditados. Identificadores técnicos existentes se conservan para continuidad, solapamientos e idempotencia; reabrir no duplica operaciones. La categoría explícita elegida para Fintual prevalece sobre una agrupación antigua del alias.
**Verificación:** pruebas de detección, selección, catálogo, registro financiero, dos monedas, compatibilidad y HTTP. Sin cambios de importes, fiscalidad, dependencias o servicios.


## D026 — YoTePresto: apertura de efectivo acreditada y pago único

**Decisión:** no confundir saldo global con efectivo ni aceptar automáticamente una apertura derivada de la primera fila. Revisión expresa del candidato por documento/versión/huella, o enlace al cierre contiguo confirmado compatible. La declaración del usuario no acredita que el importe estuviera publicado en el estado.
**Desglose:** exigir un pago único enlazado a préstamo preexistente, principal cotejado con variación de su saldo y total del pago cotejado con interés/IVA mensuales. Retención única desglosada en IVA/ISR por su fecha; comisión con IVA una vez. Rechazar repartos entre múltiples operaciones, cancelaciones y referencias ambiguas.
**Control:** ambas vistas y todas las demás conciliaciones permanecen exigidas. Apertura como ancla, sin aportación ficticia; revisiones de moneda y apertura independientes y ligadas al plan. Reutilizar versiones, continuidad, transacción y reintentos.
**Límites:** cartera y acumulados observados, sin reinversión, fiscalidad anual o pérdidas automáticas. PDF protegido con contraseña temporal. Sin nuevas tablas, dependencias o servicios; Fintual conserva la identidad corregida del titular.


## D027 — CETESdirecto: efectivo y cobros sin principal supuesto

**Decisión:** confirmar efectivo por fecha de liquidación; conservar registro y liquidación publicados. Registro previo al mes admitido con liquidación dentro; liquidación fuera bloquea. Posiciones/resultados son observaciones, no otro saldo contable.
**Núcleo:** categoría positiva de cobro de valores sin desglose para amortización/venta, sin atribuir capital externo o interés. Valuación inicial no acredita capital/costo. Interés del período queda informado por separado y no genera otro cobro.
**Consulta:** interés clasificado y neto desconocidos si algún período tiene asignación pendiente; importe informado y cobro completo se muestran separados. ISR de filas una vez; acumulados anuales no se reimportan. Cero explícito se conserva cuando corresponde.
**Control:** conciliación completa, columnas por código, orden/fecha de liquidación, normalización, continuidad, versiones, atomicidad e idempotencia. Moneda publicada y contraseña temporal. Fintual MXN/USD conserva su identidad.
**Límites:** desglose de cobros, títulos/costo por lote, continuidad de posiciones, reinversión, contrapartidas, impuestos anuales e imágenes pendientes. Sin nuevas tablas, dependencias o servicios.


## D028 — YoTePresto: desgloses revisados y cancelaciones con original

**Decisión:** cerrar el límite de pago/retención únicos con revisión por fila cuando el PDF no publica componentes. Cinco componentes por pago y dos por retención, préstamo acreditado, suma exacta por fila y por mes y cotejo de principal por préstamo; sin prorratear agregados. El camino automático único se conserva cuando la evidencia lo acredita.
**Cancelación:** selección explícita de original compatible, de este documento o de uno confirmado anterior, sin consumirlo dos veces. Reverso de sus componentes exactos, documento/evento/movimientos originales en el plan; no se reescribe el original. Historial corregido incompatible bloquea el reverso obsoleto. Cancelación histórica de préstamo exige ID acreditado.
**Núcleo/consulta:** tipos para reverso de interés/IVA recibido y devolución de ISR/IVA retenido; netos coherentes en ledger y libro, sin tratar devoluciones como ganancia o capital externo. Comisiones usan devolución existente. Cambios de acumulados y saldos se cotejan entre meses contiguos, en ambos órdenes.
**Interfaz:** campos por operación, selección de préstamo y original, declaración de revisión y plan final confirmable; decisiones ligadas a versión/hash y conservadas entre revisiones de apertura/moneda. Tabla vacía explícita distinguida de ausente. Eventos/enlaces forman parte de la transacción y reintentos existentes.
**Alcance:** flujo de PDF textual conocido, sin suponer evidencia ausente, fiscalidad anual, titularidad externa o reinversión. Sin nuevas tablas, dependencias, servicios o pagos. Fintual mantiene la identidad corregida.


## D029 — Nu: agregados separados con distribución revisada

**Decisión:** confirmar Cuenta Nu y Cajitas agregadas como cuentas distintas, y garantía publicada con saldo/actividad/historia por separado. No certificar cada Cajita desde un agregado.
**Evidencia:** aperturas y asignación del bruto/ISR por producto requieren fuentes adicionales revisadas, salvo apertura contigua y globales cero acreditados. La revisión identifica documento/versión y queda ligada al hash del plan.
**Controles:** suma de aperturas/bruto/ISR frente al resumen, cierre por producto, depósitos/gastos por separado, tablas, fechas, signos, parejas únicas, moneda, continuidad, solapamientos, transacción e idempotencia.
**Tiempo y alcance:** los conceptos globales se reconocen al cierre por resumen, sin fechas diarias inventadas. Congelar/liberar es observación neutral de liquidez; no rendimiento, otro activo o reinversión. Emisor y tasas históricos conservados. Contratos y cierres individuales por Cajita, cashback, fiscalidad anual e imágenes financieras pendientes. Sin nuevas tablas, dependencias o pagos.


## D030 — Nu: Cajitas individuales acreditadas sin duplicar el agregado

**Decisión:** el desglose individual opcional sustituye la cuenta agregada dentro del lote. Apertura/cierre/bruto/ISR de cada Cajita se acreditan con fuentes adicionales; nombres publicados y totales globales no se prorratean.
**Controles:** identidad por nombre normalizado y cuenta padre, duplicados, todas las Cajitas con movimientos e históricas, total de cierres, cierre por Cajita, continuidad en ambos órdenes, traspasos con la cuenta operativa, hash/versión, transacción y reintentos. No se mezclan modos en historiales confirmados sin transición acreditada.
**Cashback:** solo concepto explícito positivo en cuenta se reconoce como aportación de cashback; no se identifica por importe ni se confunde con interés o reembolso genérico.
**Validación visual:** prueba Chrome/CDP con Node nativo en el ejecutor público existente; sin paquetes o APIs obligatorias para ejecutar la app. Datos y capturas solo ficticios, artefactos por un día.


## D031 — Traspasos entre cuentas con dos evidencias y revisión atómica

**Decisión:** seleccionar una reducción y una aportación elegibles, de igual importe/unidad y cuentas distintas; exigir propiedad acreditada, sin deducirla por fecha o cantidad. Mantener ambas fechas y ambos movimientos.
**Persistencia:** acta en book_transfer_links y dos revisiones de origen dentro de la misma transacción, ligadas al plan/estado del libro. Reintentos idempotentes y cada pata usada una sola vez. Lotes originales sin reescritura.
**Evolución:** un acta válida y solo cambios de origen/vínculo no rompen la conciliación de efectivo. Cambios financieros o de evidencia posteriores requieren revisión.
**Límites:** una pareja completa, sin prorrateos, comisiones absorbidas, conversión de moneda, reinversión inferida o reclasificación de compra/venta/principal de préstamo. Sin nuevas dependencias o pagos.


## D032 — Registro cripto por ejecución con evidencia revisada

**Decisión:** SQLite local de operaciones/evidencias separado del ledger bancario. Spot y rendimientos pagados registran variaciones nativas; derivados/bots conservan observaciones sin efecto patrimonial automático.
**Identidad:** cuenta/plataforma y orden+fill (no solo orden), ID de pago o bot+instante según tipo. Segunda imagen compatible añade evidencia, no otra operación. Conflictos bloqueados sin sobrescritura.
**Datos:** revisión explícita, unidades y fecha con desplazamiento; no inferir moneda/zona, comisiones cero, importes desde precio o beneficio desde PnL genérico. Comisión en tercer activo admitida, desconocido preservado.
**Control:** documento/versión, hash, transacción, rollback, reintento y reapertura; consulta de captura original y registro por plataforma/cuenta/tipo/activo. Sin nuevos paquetes/APIs/pagos. Capturas de prueba ficticias; los saldos, costo fiscal, wallets e integración automática son otro alcance.


## D033 — Depósitos/retiros cripto y traspaso propio de pareja completa

**Captura:** depósitos/retiros requieren cuenta, evento e ID de fila distintos del TXID, red, activo, fecha con desplazamiento, estado completado, principal positivo, declaración neto/bruto y tratamiento de comisión. Solo una comisión acreditada como separada del principal se registra como efecto adicional; una comisión incluida/deducida o de tratamiento desconocido permanece pendiente, sin calcular netos. Wallet solo se identifica desde imagen no reconocida mediante elección expresa del usuario; no ingresa al catálogo de instituciones ni consulta blockchain.
**Identidad/evidencia:** plataforma+cuenta+tipo+red+ID de operación+ID específico de evento. TXID conserva caso y solo propone parejas; no identifica por sí solo un evento. Imágenes compatibles agregan evidencia a la misma identidad.
**Traspaso admitido:** pareja completa y única con activo, red, principal y base neto/bruto literalmente iguales, TXID compatible, cuentas distintas y confirmación expresa de propiedad. Se admite una comisión declarada como cargo separado; no se deriva el neto restando fees ni se infiere quién absorbió la comisión. Una fee que altere el principal queda pendiente. Las comisiones se conservan separadas en la cuenta/pata que las acredita; no deben coincidir ni duplicarse sin evidencia. El enlace no crea operaciones: las variaciones por cuenta conservan sus movimientos y la vista de cambios externos excluye solo los principales enlazados. Plan ligado al hash/estado, transacción atómica, patas no reutilizables, rollback probado tras insertar y reintento idempotente.
**Ambigüedad y límites:** si un retiro o depósito tiene más de una contraparte compatible por TXID/principal, no se sugiere ni confirma ninguna hasta contar con evidencia diferenciadora. Sin TXID, puentes, conversiones, tramos, varias patas, redes/activos/bases diferentes, principal distinto, o comisión incluida/deducida/de tratamiento desconocido quedan pendientes explícitamente. Sin API, lectura de cadena, saldo o costo fiscal.
**Representación TXID (hallazgo PR #3):** EVM explícitas aceptan hash hexadecimal de 32 bytes con o sin `0x`. La representación exacta permanece como evidencia; únicamente al conciliar se normalizan prefijo y caja hexadecimal dentro de esas redes. Otras redes mantienen comparación literal y rechazan el prefijo `0x`; no se deduce EVM por la forma del hash.


## D034 — Traspasos cripto propios por tramos explícitos

**Selección:** permitir una operación de retiro contra varias operaciones de depósito o varias de retiro contra una de depósito. Cada ID se marca explícitamente por el usuario; no hay agrupación automática basada en importes ni en coincidencias parciales.
**Compatibilidad:** todas las patas tienen TXID publicado, mismo activo/red/base neto-bruto, lados con cuentas distintas y propiedad de todas las cuentas confirmada. Totales calculados con el sumador Decimal exacto; solo igualdad exacta admite confirmación. Las patas conservan fechas, evidencia, TXID y fees independientes.
**Control/persistencia:** grupo y miembros se confirman dentro de una transacción SQLite. Hash del libro invalida planes stale; ID de grupo determinista y operación única entre grupo/enlaces simples bloquean duplicación/reuso. El principal de todas las patas enlazadas se excluye del cambio externo; fees permanecen.
**Límites:** diferencias no explicadas, TXID ausente, tratamiento de fee no confirmado, puentes, cambios de red, conversiones, varias monedas y cadenas sin modelo quedan pendientes. No consulta blockchain ni prueba propiedad fuera de la declaración explícita. El selector se ofrece en escritorio y móvil; la validación local del navegador no equivale a aprobación remota de CI.


## D035 — Versión de selección para confirmar tramos cripto

**Problema:** una respuesta demorada de `group-plan` podía restaurar en la interfaz un plan calculado para patas anteriores a la selección visible. El plan podía confirmar A+B aunque el usuario ya había cambiado a A+C.
**Control:** cambios en patas o propiedad avanzan un contador de versión. Cada petición guarda versión y snapshot de IDs/propiedad; su respuesta solo se muestra si ambos siguen iguales. El estado preparado guarda ese snapshot y versión, y el handler de confirmación los compara de nuevo antes de enviar IDs y hash. La petición de confirmación usa los IDs del snapshot verificado.
**Prueba:** Chrome retiene la respuesta HTTP de `group-plan`, cambia selección de retiro+A+B a retiro+A+C, libera la respuesta y comprueba que no aparece botón de confirmar. Luego prepara y confirma A+C; el payload observado y grupo final no contienen B. No es agrupación automática.


## D036 — Cantidades cripto enviadas/recibidas y fee explicativa

Conservar por evento principal reportado, cantidad enviada, cantidad recibida, fee/activo, tratamiento y pagador como datos independientes; nulos permanecen desconocidos. No deducir fees a partir de diferencias. Solo admitir fee incluida del remitente en mismo activo cuya cantidad coincida exactamente con la diferencia acreditada; contradicción u otro activo permanece pendiente. Neutralizar la porción transferida y retener la fee en el cambio externo.

## D037 — Traspasos internos sin TXID

El usuario debe seleccionar explícitamente ambas patas, acreditar cuentas propias y revisar evidencia. Se requiere una referencia interna común en ambas; no se sugiere automáticamente por fecha o importe. Persisten hash/versiones, atomicidad, idempotencia y bloqueo de reuso. Sin referencia o evidencia coincidente, pendiente.


## D038 — Procedencia histórica de términos y estimaciones

Hey y SuperTasas etiquetan sus posiciones como observaciones documentales con documento, página/línea, corte y fechas contractuales publicadas. Fechas reportadas se preservan si se contradicen, pero no se afirman como período efectivo. Tasas son declaradas, nunca se aplican retrospectivamente para recalcular intereses. Importes proyectados son estimaciones; rendimiento realizado/reinversión confirmada permanecen desconocidos sin evidencia conciliada. No se completan condiciones no visibles; un catálogo futuro requiere fuentes oficiales fechadas por ejercicio y producto.


## D039 — Condiciones históricas fechadas y segmentadas

Una condición pública se identifica por producto, segmento legal, vigencia, fecha de cálculo/publicación, moneda, importe mínimo, saldo máximo por cliente, plazo, frecuencia de pago, tasa, GAT, comisiones y fuente/página oficial. No se resuelve la condición sin fecha, producto/segmento, plazo/frecuencia, importe y saldo total de cliente confirmados. Fecha fuera de la vigencia, otro segmento, dato ausente o ambigüedad deja el resultado sin coincidencia y sin fallback. La tasa y GAT publicados son referencia; no generan interés realizado ni sustituyen evidencia de cobro. Frecuencia de pago omitida por la fuente queda desconocida; no se infiere pago al vencimiento. Solo se registra una periodicidad cuando se publica explícitamente. El catálogo local no depende de red.


## D040 — Fichas SuperTasas separadas por segmento

La oferta de abril 2026 para persona física (p.15, tope MXN 5,000,000) y persona moral (p.16, tope MXN 8,000,000) se modela con IDs de producto, segmento, fuente y tope independientes, aunque las tasas coincidan. La ficha personal menciona que operaciones vía corresponsal pueden generar comisión adicional; se muestra como posibilidad condicional, sin valor ni cargo inferido. No aplicar reglas de un segmento al otro.


## D041 — Confirmación revisada de reinversión Hey

Una propuesta automática de renovación no confirma reinversión. El usuario selecciona la candidata y revisa sus cuatro filas de la misma fecha. Solo se habilita el vínculo si principal devuelto + interés pagado - ISR retenido coincide exactamente con la nueva apertura, en Decimal, con contratos y evidencia fuente compatibles. El vínculo abarca solo devolución de principal y nueva apertura; el interés cobrado y el ISR permanecen movimientos independientes. La decisión y ambos IDs quedan en el plan con hash; cambios de selección invalidan la confirmación. Sin selección, fuente única, igualdad exacta o evidencia compatible, permanece pendiente. No se infiere equivalencia de inversiones fuera de este formato.


## D042 — Comisión cripto en activo distinto

Una fee distinta del activo transferido requiere activo, tratamiento separado y referencia explícitos. Si la paga el titular, exige además pagador compatible y cuenta propia de cargo; se registra una sola salida en esa cuenta y una referencia ya usada bloquea otra operación. Si la paga explícitamente la plataforma o un tercero, se conserva el importe, activo, pagador, referencia y evidencia, `fee_account` queda vacío y no se produce efecto en cuentas propias. En ambos casos la comisión no se convierte ni se descuenta del principal, ni explica diferencias entre enviado/recibido. Datos contradictorios, pagador no acreditado, referencia ausente o intento de asignar un cargo externo a cuenta propia permanecen pendientes.


## D043 — Revisión de Bóveda/Apartados Fondeadora

El formato de inversiones no tiene fixture público completo en el repositorio. La carga PDF/imagen conserva original, producto y período visibles; una etiqueta de Apartado en un reporte operativo es solo evidencia de una transferencia, no un saldo o contrato del producto. Para importar inversión, el usuario transcribe saldos, totales y movimientos con citas/localizadores verificables contra el PDF o el OCR local; declara titularidad y revisión completa. MXN debe ser la única moneda explícita reconocida en el documento; marcadores de otras monedas o conflicto quedan pendientes. Se conserva la revisión completa (referencia, importes, citas, localizadores, filas y declaraciones) dentro del plan versionado y guardado. La identidad de cartera se deriva de la referencia publicada y de la etiqueta de producto acreditada en la fuente, no del texto libre que el usuario teclea. En débitos, un signo negativo impreso se normaliza a magnitud positiva solo para conceptos explícitos de retiro/retención; un signo contrario al concepto se bloquea. Capital + rendimiento bruto - retiro - ISR debe reconstruir exactamente el cierre; las filas de rendimiento/retención deben igualar sus totales. Capital tiene origen pendiente y no cuenta como aportación externa ni se enlaza a débito sin selección explícita. Las filas agregadas por error se pueden quitar y la edición invalida el plan. Los envíos JSON de planes/confirmación aceptan hasta 2 MiB; el resto de solicitudes conserva su límite menor. Todo faltante, neto sin desglose, comisión, penalización, conflicto o layout no coincidente queda bloqueado. El OCR nunca confirma por sí mismo.

## D044 — Totales publicados y varios productos Fondeadora por original

Las evidencias de rendimiento bruto total e ISR total deben citar un total/agregado explícito del período; una fila individual no acredita el total aunque el saldo final cuadre por omisiones compensadas. Un original con varios productos se revisa y confirma producto por producto. Cada clave idempotente combina producto y período; el lote único del documento agrega la evidencia/filas de cada producto y los períodos se identifican sin colisión. Reintentar un producto confirmado no bloquea otro pendiente ni lo duplica. Cada confirmación es atómica: el fallo al agregar otro producto revierte solo ese intento y conserva las confirmaciones previas. Sin evidencia suficiente, propiedad declarada o conciliación exacta, el producto queda pendiente.

## D045 — Identidad estable, rendimiento bruto y componentes Fondeadora

La cuenta de inversión se identifica por referencia y producto acreditados y mantiene su carril a través de períodos; la clave idempotente del original agrega el período. Meses no superpuestos del mismo producto actualizan una sola cuenta y cada cierre/interés se cuenta una sola vez en resumen y evolución. Solo evidencia rotulada explícitamente como rendimiento bruto acredita bruto; texto neto, contradictorio o sin naturaleza clara se bloquea, aunque importes omitidos compensen el cierre. Cada fila de interés también debe decir bruto. Un mismo original puede importar sus componentes operativos y de Bóveda/Apartados en cualquier orden; la clave idempotente es por componente (producto/período para inversión y cuenta operativa para débito), con plan/evidencia persistidos por separado en el lote. Cada segundo componente es atómico y su fallo/reintento no altera ni duplica el anterior.

## D046 — Cobertura institucional basada en cierres confirmados

La vista de cobertura se deriva del libro financiero confirmado y la bandeja local. Agrupa por categoría, institución y cuenta/producto; los períodos y sus documentos fuente provienen de la historia confirmada. Solo marca huecos estrictamente interiores entre cierres de una misma cuenta; no supone períodos esperados fuera del intervalo observado. Los documentos sin períodos confirmados y los productos Fondeadora aún no importados desde un original se muestran en una sección separada y no cambian el resumen. La revisión documental no equivale a confirmar movimientos. El resumen no expone saldos.

## D047 — Identidad económica BanCoppel y referencias SPEI

El formato conocido debe aportar juntos el número de cuenta y la CLABE completa de 18 dígitos. Para no separar historiales ya guardados, la clave de ledger basada en cuenta se conserva; una huella de CLABE completa se guarda aparte. Al extender un historial legado sin esa huella, se vuelve a comprobar el original local preservado. Falta de fuente, CLABE incompleta o conflicto dejan el plan pendiente. Las filas SPEI/Folio conservan la referencia solo si un campo etiquetado único la acredita. La referencia, descripción y localizadores de ambas patas quedan dentro del hash/registro del plan manual. Ninguna igualdad de fecha, importe o referencia crea un enlace; el usuario elige ambos movimientos, revisa sus evidencias y confirma titularidad. Referencia ausente o distinta no se fuerza como coincidencia; si las evidencias no justifican el traspaso, sigue pendiente.

## D048 — Conciliación manual de transferencias DiDi

Una transferencia DiDi conserva su referencia y origen pendiente al importar el estado. Si la otra institución presenta una pata compatible, el usuario selecciona ambos movimientos en el conciliador común y declara revisadas las cuentas propias. El plan vincula registros y evidencias exactas; exige dirección, cuenta distinta, moneda e importe Decimal iguales. La confirmación atómica cambia el origen a traspaso propio sin modificar importes/fechas, conserva la referencia por cada pata, neutraliza el principal global y es idempotente al reintentar o reabrir. No se enlaza por coincidencia, ni se exige que folios distintos sean iguales: la explicación debe provenir de evidencias revisadas. Comisiones, diferencias, conversiones, retenciones no desglosadas y variantes no soportadas permanecen pendientes.

## D049 — Reinversión de principal SuperTasas revisada

Una propuesta solo se prepara si existe un estado SuperTasas previo confirmado con contrato de vencimiento de principal solo; fecha y capital del vencimiento coinciden con una única devolución de principal y una única apertura del mismo importe/moneda el mismo día, y el nuevo contrato está publicado como principal solo. La propuesta conserva IDs de ambos documentos, contratos, referencias, páginas/líneas y queda dentro del hash del plan. Solo una selección expresa cambia las dos patas a `reinversion`; el nuevo snapshot registra el principal reinvertido confirmado. Interés e ISR no se imputan a la reinversión y continúan separados o desconocidos. Falta de coincidencia, ambigüedad, principal más rendimiento o selección obsoleta no crea vínculo; las patas se pueden importar con origen pendiente. La confirmación permanece atómica, idempotente y reabrible.

**Límites:** no cubre renovación con interés/ISR, parcialidades, plazos con capital más neto, contratos sin vencimiento probado ni documentos corregidos incompatibles. No se infieren rendimientos, cuentas separadas de inversión o capital externo.

## D050 — Varias cuentas Ahorro Flexible Plata por CLABE

Cada CLABE de Ahorro Flexible identificada en el mismo PDF es una cuenta y un historial independiente; el período confirmado conserva la identidad del producto y la huella de esa CLABE. El resumen debe tener una sección de movimientos explícita para esa misma CLABE y conciliar individualmente. Solo se confirma el documento cuando todas las cuentas conciliadas también coinciden con el total agregado publicado. El agregado no sustituye detalle ni genera movimientos. Resúmenes duplicados de una CLABE deben coincidir; tasas/rendimientos repetidos deben ser inequívocos e iguales. Cuenta sin movimientos, identidad/conflicto o desacuerdo con el total queda pendiente. La importación de imagen OCR con varias CLABE sigue pendiente porque la evidencia debe mapearse por cuenta antes de confirmar.

## D051 — Evidencia OCR por CLABE en estados Plata

La confirmación financiera desde imagen requiere un bloque de resumen inequívoco vinculado a cada CLABE y un bloque único del total publicado. Cada campo del resumen se cita por línea OCR, hash/ID y confianza; cada fila se asocia al movimiento correspondiente. Se valida por separado cada cuenta y el agregado exacto antes de crear el plan confirmable. Ninguna coincidencia de importes sustituye identidad o evidencia. Imagen parcial, confianza menor a 85, cita ausente/repetida, identidad contradictoria, tasa/rendimiento ambiguo o diferencia deja todo el documento pendiente. Confirmación conjunta conserva atomicidad, rollback, reintento e idempotencia; el total solo controla, no crea cuenta ni movimiento.

## D052 — Tasa bruta informativa en importación Plata

La tasa bruta publicada no es un movimiento ni es necesaria para conciliar saldos. Si está ausente o contradictoria dentro de un resumen, se conserva desconocida, se muestra un aviso y no se calcula rendimiento estimado. La importación puede confirmarse únicamente cuando identidad, todas las filas y totales monetarios, rendimiento bruto publicado, retenciones, evidencia y cierres concilian exactamente. Un rendimiento bruto ausente/contradictorio, conflicto entre resúmenes monetarios, OCR o evidencia insuficientes sigue bloqueando el lote. La misma regla aplica a PDF e imagen; en OCR puede omitirse la cita numérica de tasa desconocida, pero se preserva el original/OCR completo y las citas monetarias siguen siendo obligatorias.


## D053 — TIFF multipágina de Plata con evidencia por página

Un TIFF multipágina puede alimentar un solo plan Plata, tratando cada cuadro como una página numerada del mismo original. El OCR se ejecuta localmente por página; se conservan hash del original, orden, página, línea, texto, confianza y coordenadas. Los movimientos, resúmenes y agregado se analizan por página y mantienen la conciliación indivisible existente. Solo se confirma el estado completo del formato reconocido; una página no legible, identidad/resumen/movimientos ausentes, baja confianza o diferencia bloquea el lote. Se limita a 20 páginas, 30 millones de píxeles por página y 60 millones totales. No se juntan imágenes separadas y otras instituciones siguen pendientes para TIFF multipágina.
# D054 — Pasivo Plata Crédito y conciliación manual de pagos

La tarjeta es una cuenta de pasivo MXN separada de cuentas de efectivo e inversión. El estado solo se confirma con revisión completa del original, fechas de operación/aplicación, saldo inicial/final, importe y totales publicados por concepto exactos, evidencia literal y ecuación Decimal. Desconocido, moneda ausente/ambigua, fila sin clasificar, contradicción o solapamiento permanecen pendientes. El lector y OCR son propuestas, no autoridad para confirmar.

Un pago de tarjeta puede asociarse a un retiro operativo solo mediante selección expresa de ambas patas y revisión de las evidencias originales. Se exige importe y unidad exactos, que cada pata conserve su documento/localizador, declaración de titularidad y declaración de que el retiro pagó el movimiento seleccionado. Las fechas pueden diferir. Una pata no se reutiliza. El enlace es evidencia/auditoría separada: no convierte el retiro en traspaso, no cambia el ledger bancario ni el pasivo, y no afecta principal global. Al emitirse D054, varias tarjetas, otras monedas, conversión y MSI quedaban pendientes; D056 habilita ahora tarjetas distintas mediante alias local explícito.


## D055 — Pago de tarjeta cubierto por retiros parciales seleccionados

Un pago MXN de Plata Crédito puede asociarse manualmente con entre uno y diez retiros de débito ya confirmados, todos en MXN y con evidencia original preservada. La suma Decimal de las patas debe igualar exactamente el pago; selección, titularidad y relación con el pago requieren declaración revisada. No hay sugerencias ni agrupación automática por fecha, importe o descripción. El plan versionado/hacheado conserva la selección canónica, las citas y el snapshot de cada retiro. La confirmación inserta el grupo y todas sus patas en una única transacción; un fallo revierte el grupo entero. El pago y cada retiro quedan bloqueados contra reuso. Un reintento con la misma selección/hash es idempotente; otra selección se bloquea. Si cambia cualquier retiro confirmado, el grupo completo pasa a pendiente. Es un vínculo de auditoría: no cambia el ledger bancario, pasivo de tarjeta ni principal global. Vínculos históricos uno-a-uno siguen siendo legibles e idempotentes.

**Límites al emitirse D055:** no agrupaba varios pagos de tarjeta, admitía hasta diez retiros, y dejaba pendientes otras monedas/conversión, tarjetas múltiples, MSI/diferimientos, disputas/cancelaciones y evidencia ambigua. PR #89 añadió varios pagos/retiros por grupo y D056 separó varias tarjetas; más de diez patas y los demás casos siguen pendientes.

## D056 — Identidad local de varias tarjetas Plata Crédito

Cada estado requiere que el usuario asigne un alias local estable a la cuenta de tarjeta. El alias forma parte del plan versionado/hash y de la llave de períodos; las cuentas distintas mantienen pasivo, evolución y movimientos separados aunque sus fechas coincidan. El vínculo de pago solo admite pagos del mismo estado y por ello no puede agrupar pagos de tarjetas distintas. Los aliases son declaraciones locales, no una verificación de titularidad o identidad documental; el usuario debe reutilizar el mismo alias y no introducir el número completo de tarjeta. Una migración SQLite versionada y atómica mueve una vez la llave histórica de la única tarjeta a `principal`; los aliases nuevos `primary` permanecen estables en aperturas posteriores.

**Límites:** aliases duplicados o mal asignados pueden mezclar historiales; deben corregirse reabriendo/revisando el origen según el flujo soportado. Otras monedas, conversión, MSI, diferimientos, disputas y cancelaciones continúan pendientes.
