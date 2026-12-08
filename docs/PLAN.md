## Estado vigente — 2026-12-06 — Topes TIFF probados

PR #80 integrado como `555c762e26783e2e3f534fe4c7ebd1b02e590182`. Actions #393 aprobó 902 pruebas, JavaScript y Chrome para HEAD `72fb976474304f05026a995486acba9794337ebe`; Codex Review limpio, hilo del doble Pillow respondido y resuelto. Pruebas sintéticas verifican 20/21 páginas y topes de 30M píxeles por página/60M total sin asignar imágenes grandes. Issue #70 permanece abierto para layouts/imagenes parciales o ambiguos y TIFF multipágina fuera de Plata.

## Estado vigente — 2026-12-06 — Límite TIFF verificado

PR #79 integrado como `3587f15a9f0c1630d4006273ec8f305db535ba67`. Actions #386 intento 2 aprobó 901 pruebas, JavaScript y Chrome completo sobre HEAD `f515471216e4cc6691c6fb7f59b3648f30f85ee3`; Codex Review limpio, hilo del fixture corregido y resuelto. Regresión sintética acepta 20 páginas TIFF y rechaza 21 antes de OCR. Issue #70 sigue abierto para imágenes incompletas/ambiguas, otros layouts y multipágina fuera de Plata.

## Estado vigente — 2026-12-06 — TIFF Plata: página OCR vacía

PR #78 integrado por squash como `44b79e7041ee96449582214c16d55427d2db6390`. Actions #380 aprobó 900 pruebas, JavaScript y Chrome; Codex Review del HEAD exacto `40da78be972e837deac46501e8f292bed622841f` sin hallazgos y cero hilos abiertos. La regresión usa un cuadro blanco real de la fixture TIFF y OCR sin líneas en página 2; comprueba bloqueo de lote durante ingesta, hash/original y evidencia de páginas 1/3 preservados, y ningún movimiento/documento guardado. Issue #70 sigue abierto para parciales, OCR ambiguo, otros layouts y TIFF multipágina de otras instituciones.

## Estado vigente — 2026-12-06 — Regresión de OCR Plata

PR #77 integrado por squash como `37d621f1a6fb53683ef11be1fdf4d2f6c1096dc1`, HEAD validado `b32969afca8f3d34d4863b294af6372342c30bce`. Actions #374 intento 2 aprobó 899 pruebas, JavaScript y Chrome completo, incluidos los flujos Plata escritorio/móvil; Codex Review limpio y cero hilos abiertos. La regresión verifica que una página con OCR 72 bloquee atómicamente un TIFF de tres páginas y conserve evidencia sin confirmar documentos/movimientos. Issue #70 continúa abierto por imágenes parciales, páginas mudas, OCR ambiguo y layouts/multipágina no soportados. Checkout local divergente intacto.


# Plan y pendientes

## Estado vigente — 2026-12-06 — Plata TIFF multipágina

PR #75 quedó integrado en `main` como `7b8cbe0bb0726c377bcb20eca193ae46dcca31f4`; tasa bruta anual ausente/contradictoria permanece desconocida y no bloquea solo si todos los importes y evidencia concilian. Issue #70 sigue abierto. Incremento actual: admitir TIFF multipágina para imágenes Plata mediante páginas OCR separadas, con identificador/hash del original, citas por página y fila, confirmación atómica e idempotente. PNG/JPEG y otras imágenes de una página conservan el flujo existente; otras instituciones siguen pendientes para TIFF multipágina. PDF escaneados y páginas/cuentas incompletas no se interpretan como completas.

PR #76 se integró por squash como `7372c3b2ec5dab2d62ebe834dbe513d9ba336e2c`; HEAD `4931a5a316868b2cf4c1756c8546159422942a1b` validado por Actions #369 intento 2 y revisión Codex sin hallazgos. Issue #70 continúa abierto. Checkout local divergente preservado sin modificaciones.

## Prioridad vigente — aclaración del titular, 5 de noviembre de 2026

Los estados compartidos son muestras para construir y probar el software. No se condiciona el desarrollo a completar estados faltantes ni a elaborar contabilidad personal en el chat. El orden anterior queda como histórico y se antepone el flujo de la aplicación.

### Incremento activo: DiDi desde imagen (issue #63)

PR #60 ya integró la confirmación de un estado Mifel completo desde una imagen mediante Tesseract local; HEAD `b138c7c8ce65ad643e94770a43836f10ddf14d19`, Actions aprobó 847 pruebas y Chrome escritorio/móvil, y la revisión no dejó hallazgos abiertos. El issue #59 permanece abierto para fotos parciales/múltiples, diseños no probados y movimientos ambiguos.

Openbank imagen quedó integrado en PR #62 sobre `main` `37a0e1a5f7406a9fe9812153c5d798fca1d326cc`. El siguiente incremento conecta el OCR local de DiDi al libro: un original completo contiene ambas vistas documentales de la misma cuenta, se confirma una sola cuenta compartida, y cada movimiento/resumen conserva línea OCR revisable, hash, revisión e idempotencia. Layout incompleto, baja confianza, discrepancias o evidencia no reconocida bloquean. No se crean dos cuentas por las pestañas ni se infieren traspasos. Pruebas con fixtures ficticios, Tesseract local, HTTP y Chrome escritorio/móvil.

1. **Carga y consulta local:** implementada la bandeja PDF/imagen, identificación, dos vistas, originales, duplicados y revisión documental.
2. **Importación financiera:** Openbank PDF/imagen, Mifel, BanCoppel, DiDi y Plata PDF conectados al ledger con plan y confirmación atómica; Mifel y Plata además admiten sus alcances documentados de imagen/OCR. El soporte DiDi imagen está en curso en issue #63. Fondeadora tiene revisión de inversión por imagen, con semántica separada de la importación operativa. BanCoppel exige cuenta+CLABE completa, conserva identidad histórica, detecta contradicciones económicas y expone referencias SPEI/Folio dentro del plan manual de traspasos; no enlaza automáticamente por coincidencia. DiDi puede conciliarse manualmente con otra institución mediante el plan común, con pruebas de evidencia, propiedad, neutralidad, reapertura e idempotencia. Extender la carga a cada institución con pruebas de cada alcance; solo parejas completas, importe/unidad exactos y evidencia revisada son compatibles. Tramos, conversiones y reinversiones complejas pendientes.
3. **Panel financiero:** resumen por cuenta, evolución por período y cobertura por institución/producto implementados; Chrome verifica cuentas Plata reales desde dos períodos sintéticos confirmados, Openbank desde dos estados importados fuera de orden, agrupados por sus dos cuentas/productos, períodos y evidencias, Doopla con efectivo confirmado en dos períodos mientras préstamos siguen como observaciones, Fintual con una cuenta de efectivo del portafolio y posiciones no contabilizadas como cuentas, CETESdirecto con efectivo y posiciones observadas sin cuentas duplicadas, YoTePresto con saldo inicial revisado, una cuenta y préstamos observados, Kapital con una cuenta operativa y contratos como observaciones, Fintual USD bajo perfil técnico Alpaca como Fintual con efectivo USD y posiciones documentales, y Nu con cuenta de débito y agregado de Cajitas estables en dos períodos fuera de orden; Hey ya tiene aceptación Chrome de dos períodos fuera de orden, una cuenta operativa y pagarés observados (PR #46, Actions #261; 825 pruebas); Mifel ya tiene smoke Chrome integrado por PR #47. DiDi incorpora cobertura Chrome por períodos fuera de orden; PR #49 integrado como `dcdcbad9ceaac7324247fa7849b9b4a01acd173c`, Actions #273 aprobó 825 pruebas, JavaScript y todos los flujos Chrome escritorio/móvil, con dos períodos internos fuera de orden, una cuenta y originales abribles. BanCoppel quedó cubierto por PR #50, HEAD `2bfb52d2a8dd7385dac1278d7e229dee30d9ec10`, integrado como `085ccb6e9e29be8f227191582f0ab0efc8d44567`; Actions #275 aprobó suite de 825 pruebas, JavaScript y Chrome completo, con dos períodos internos consecutivos cargados fuera de orden, cuenta estable, originales y escritorio/móvil. SuperTasas ya tiene cobertura Chrome integrada por PR #51: Actions #277 aprobó 825 pruebas, JavaScript y dos estados sintéticos fuera de orden, cuenta de efectivo estable, dos originales y escritorio/móvil; posiciones a plazo siguen como observaciones. Fondeadora queda cubierta por PR #48: Actions #270 aprobó 825 pruebas y Chrome desktop/móvil, con un Apartado en dos períodos fuera de orden; la prueba de un original con Bóveda/Apartados sigue vigente. Agrupa solo períodos confirmados, enlaza documentos fuente y separa archivos sin confirmar y productos Fondeadora pendientes; los huecos se limitan al interior de una misma cuenta. Valuación patrimonial y rentabilidad porcentual pendientes.
4. **Cripto, constancias y datos complementarios:** registro spot/pagos, depósitos/retiros y pareja completa integrados en main por PR #3. La rama `codex-crypto-transfer-tranches` implementa selección y confirmación explícita por tramos (una pata contra varias), suma exacta, preservación por pata de TXID/fecha/evidencia/fee y atomicidad. La conciliación explícita por tramos y la diferencia neto/bruto explicada exactamente por fee remitente acreditada están implementadas en ramas de incremento. Traslados sin TXID requieren referencia compartida y selección manual. Pendientes: puentes y conversiones; diferencias no explicadas o contradictorias; varias cadenas o activos que requieran conversión. Las fees en otro activo pagadas por plataforma/tercero están soportadas con activo distinto, tratamiento separado, pagador y referencia explícitos y delta enviado/recibido nulo; se conservan como evidencia externa sin cargo en activos/cuentas propios. Cargos cruzados propios requieren cuenta y referencia únicas; fee desconocida, duplicada o contradictoria sigue pendiente. Histórico/tenencias completos, blockchain/API y análisis fiscal permanecen fuera de alcance.
5. **Fiscalidad anual y comparación de inversiones:** implementar después sobre información validada y fuentes oficiales históricas.

La aplicación guarda resultados documentales; Openbank, Mifel, BanCoppel, DiDi y Plata PDF permiten confirmar sus movimientos financieros. Plata registra comisiones e IVA solo con filas negativas explícitas separadas, concepto inequívoco y totales exactos por producto y agregado; cargos combinados o no explicados permanecen pendientes. Fondeadora confirma estados operativos completos con revisión de moneda y ahora admite revisión manual de Bóveda/Apartados cuando referencias, período, saldos, moneda, totales y filas se citan en el original y concilian exactamente; principal queda con origen pendiente, rendimiento bruto e ISR se registran separados. Otros layouts, componentes no desglosados y faltantes siguen pendientes. SuperTasas confirma efectivo conciliado y conserva posiciones a plazo como observaciones fechadas; pagos a plazo sin desglose bruto/retención permanecen bloqueados. Hey confirma pagos desde PDF o imagen completa con OCR local; conserva pagarés/propuestas de renovación como observaciones, una diferencia contractual bloquea el lote completo. Kapital confirma pagos de ambos formatos, timbrado/devolución y pagarés observados; cartera contractual y equivalencias entre identificadores pendientes. Doopla confirma efectivo por componentes y conserva cartera/atrasos observados, con vigencia del anexo y retención desconocida/parcial controladas. Fintual confirma efectivo del portafolio y conserva valuación e ISR informativo como observaciones; contabilidad de unidades/costo y atribución fiscal pendientes. Fintual USD confirma efectivo USD, dividendos e impuesto extranjero, con acciones/resultados observados y fiscalidad mexicana pendiente. YoTePresto confirma efectivo con apertura acreditada, pagos múltiples revisados, cancelaciones enlazadas y continuidad de saldos/acumulados por préstamo; no reparte agregados ni duplica originales. CETESdirecto confirma efectivo liquidado e ISR desde filas, conservando cobros sin asignación de capital/interés y resultados observados; desglose por operación y títulos/costo pendientes. Nu confirma Cuenta/Cajitas agregadas/garantía con aperturas y distribución de interés/ISR acreditadas, fecha de reconocimiento al cierre y traspasos enlazados; admite también Cajitas individuales con datos acreditados sin duplicar el agregado. Actions #256 valida cobertura Chrome con dos estados sintéticos fuera de orden, dos cuentas (débito y agregado), cuatro vínculos de evidencia y escritorio/móvil. Los contratos congelados conservan su evidencia documental. Las demás salidas todavía no se transforman en movimientos financieros confirmados. Los PDF reales solo se utilizan para validar formatos.

## Orden anterior — conservado como historial

Este orden fue sustituido por la aclaración anterior.

| Prioridad | Trabajo | Estado | Resultado esperado |
| --- | --- | --- | --- |
| 1 | Plata: lector específico de débito y ahorro | Implementado para formato conocido; revisión pendiente | Separar agregado y detalle, cashback, transferencias propias, rendimientos, retenciones y registros posteriores al corte; pruebas y manual |
| 2 | Conciliación y cobertura por institución | Pendiente después de Plata | Revisar diferencias y completar estados faltantes, preservando evidencia y sin ajustes ficticios |
| 3 | Criptomonedas y wallets | Pendiente después de conciliación | Validar capturas reales BingX/Pionex e incorporar fuentes identificadas de wallets, desde la primera operación |
| 4 | Aplicación e importación revisada | Pendiente después de cripto | Panel estilo GitHub, categorías e instituciones separadas y confirmación transaccional para incorporar datos a la base |
| 5 | Fiscalidad anual y comparación de inversiones | Etapa posterior | Reglas oficiales históricas, retenciones conciliadas y ofertas verificadas, respetando operación sin pagos obligatorios |

No se han importado movimientos reales. La existencia de lectores, revisión documental o pruebas aprobadas no equivale a importación, conciliación completa ni aplicación visual terminada.

## Base implementada y etapas generales

Cada etapa se entrega con manual y criterios verificables. Las cifras de pruebas de los incrementos antiguos son hitos históricos, no el total actual.

| Orden | Incremento | Estado | Criterio de aceptación |
| --- | --- | --- | --- |
| 1 | Reglas y núcleo de movimientos | Implementado, pruebas sintéticas | Transferencias y reinversiones no duplican capital externo ni ingreso; pendientes visibles |
| 2 | Persistencia local y evidencia | Implementado; 37 pruebas aprobadas en CI | SQLite, transacciones atómicas, identidad documental, revisión, correcciones trazables, copia y restauración verificadas |
| 3 | Openbank: lectores débito e inversiones, vista previa | Vista previa implementada; 52 pruebas aprobadas en CI | Estado leído por sus fechas internas, operación separada de ahorro, vista previa y conciliación documental; confirmar antes de incorporar |
| 4 | Tasas históricas y contratos | Pendiente | Vigencias, topes, condiciones, plazos y redondeo; cobro real separado de estimación |
| 5 | Más instituciones y conciliación | 30 entradas documentales PDF/imagen, más dos lectores cripto (15 perfiles de formato, 32 entradas); conciliación PDF optativa de BanCoppel, CETESdirecto, DiDi, Doopla, Fintual, Alpaca, Hey, Kapital, Mifel y SuperTasas implementada; Fondeadora con revisión operativa y revisión manual citada de Bóveda/Apartados; Nu con resumen/cambios por Cajita y cierres individuales acreditados sin duplicar el agregado; YoTePresto con controles de resumen, efectivo y cartera; Plata con dos productos, resumen agregado y control temporal | Manual por formato, contrapartidas parciales/múltiples, faltantes, retenciones documentadas |
| 6 | Interfaz local profesional | Bandeja y libro financiero Openbank/Mifel/BanCoppel/DiDi/Plata, Fondeadora operativa y revisión Bóveda/Apartados por producto/período implementados; SuperTasas con efectivo y observaciones a plazo, Hey/Kapital con pagos y pagarés observados, Doopla con efectivo por componentes y cartera observada, Fintual con efectivo y fondos observados, Fintual con portafolio USD y posiciones observadas. Dashboard ejecutivo por institución/moneda en revisión en la rama del issue #68; demás instituciones y posiciones sin valuación siguen pendientes | Institución/producto y resumen separados, evidencia accesible, pendientes claros, estilo GitHub y estado offline |
| 7 | Cripto y acciones | Capturas BingX/Pionex y PDF/imagen Alpaca disponibles; contabilidad e interfaz pendientes | Historial desde primera operación, archivos, transferencias propias, bots y derivados sin duplicación |
| 8 | SAT y constancias | Constancias documentales Nu/Openbank disponibles; motor de declaración pendiente | Reglas oficiales versionadas por ejercicio, retenciones conciliadas y alcance fiscal revisado |
| 9 | Comparador de inversiones | Pendiente | Ofertas verificadas, fuentes y fechas, riesgo/liquidez/fiscalidad, disponibilidad gratuita comprobada |

## Problemas abiertos

1. **Persistencia:** almacenamiento SQLite y reapertura/copia en disco verificados; bandeja y revisión documental visual implementadas; confirmación financiera Openbank/Mifel/BanCoppel/DiDi/Plata, Fondeadora operativa y revisión manual de Bóveda/Apartados conectadas; SuperTasas con efectivo y observaciones a plazo, Hey/Kapital con pagos y pagarés observados, Doopla con efectivo por componentes y cartera observada, Fintual con efectivo y fondos observados, Fintual con portafolio USD y posiciones observadas; faltan las demás instituciones.
2. **Identidad de importación:** huella documental y referencia estable implementadas; cada adaptador debe obtener referencias fiables y dejar pendiente cualquier identidad ambigua.
3. **Historia incompleta:** registrar períodos realmente cubiertos y documentos faltantes; no inferir faltantes solo por nombre de archivo o fecha del correo.
4. **Vínculos complejos:** separar conciliación por tramos, tránsito, comisiones y conversión de monedas.
5. **Semántica institucional:** algunos resúmenes mezclan capital/interés, presentan neto con ISR aparte o agrupan días. Requieren adaptadores y revisión, no fórmula universal.
6. **Tasas:** hacen falta condiciones históricas y reglas contractuales; no sustituirlas por promociones actuales.
7. **Fiscalidad:** clasificar cada retención según producto y ejercicio; las constancias anuales concilian, no añaden retenciones duplicadas.

Las discrepancias particulares y el inventario de documentos del titular se conservarán en almacenamiento privado; aquí se registran únicamente problemas generales.

Identidad corregida por el titular: Fintual MXN y Fintual USD pertenecen a Fintual. El perfil Alpaca queda como custodio/formato técnico, fuera del catálogo de instituciones. Cada portafolio conserva unidad, cuenta y movimientos separados.

YoTePresto: candidato de apertura no publicado permanece bloqueado hasta revisión expresa del usuario o enlace a un cierre contiguo confirmado compatible. No se requiere completar archivos personales para desarrollar los casos admitidos con pruebas ficticias.

YoTePresto: pagos múltiples y cancelaciones de préstamo, pago, comisión y retención implementados, con selección de originales, revisiones por operación y controles históricos. Las ausencias/contradicciones de evidencia bloquean el documento y no se resuelven inventando datos.


Nu: integración financiera de agregados implementada con revisión explícita por producto; no asigna globales automáticamente ni deduce pagos diarios. Cajitas individuales con apertura/cierre/bruto/ISR acreditados y cashback explícito implementados. Datos no publicados, contratos/devengo e imágenes financieras conservan el alcance documental; no se inventan ni bloquean el desarrollo.


## Tasas históricas y reinversión

Hey y SuperTasas conservan tasas y contratos publicados por fecha; propuestas de renovación no confirman reinversión. El ledger ya separa reinversión explícita vinculada del capital externo. Este incremento uniforma origen/localizador, observación de tasa, estimación proyectada y valores desconocidos para realizado/reinversión. No calcula rendimientos ni incorpora catálogo externo. La ficha SuperTasas tiene validación Chrome de lectura por segmento, vigencia y enlace a fuente en escritorio/móvil. Siguen pendientes vigencias comerciales, escalones, topes, plazos y elegibilidad de otros productos desde fuentes oficiales fechadas.


## Tasas por producto

Referencia inicial local para Crediclub SuperTasas.com Empresarial, dirigida a persona moral y válida solo del 1 al 30 de abril de 2026, con seis combinaciones de plazo/frecuencia y datos de la fuente oficial. No se asocia automáticamente a productos/personas ni calcula interés; se exige saldo total confirmado para evaluar máximo por cliente. Falta validar más productos/segmentos con fuentes oficiales fechadas, vigencias anteriores, topes/condiciones restantes y evidencia de resultado/reinversión. Fuera de vigencia no se extrapola.


## SuperTasas segmentado por producto

El catálogo local contiene dos fichas oficiales para abril de 2026: persona moral (p.16) y persona física (p.15). Se separan producto, segmento, topes y fuente/página. Los porcentajes coinciden en la publicación y no generan cálculos de rendimiento. Sigue pendiente incorporar otras vigencias y productos desde fuentes oficiales, así como conciliar rendimiento realmente cobrado y reinversiones con evidencia.


## Renovación Hey revisada explícitamente

Una propuesta de renovación no crea vínculo automáticamente. Hey permite seleccionar la candidata si sus cuatro filas con misma fecha, contratos y evidencia confirman principal devuelto + interés pagado - ISR retenido = nueva apertura en Decimal. Solo principal devuelto/apertura se enlazan; interés/ISR permanecen separados. La revisión queda ligada al plan hash y se invalida con cambios de selección. Otras fuentes/productos y reinversiones entre instituciones siguen pendientes.


## Fees de traspaso cripto en otro activo

La comisión se registra separada del principal. Para cargarla a una cuenta propia en otro activo se exige activo, pagador compatible, cuenta de cargo y referencia única explícitos; el importe se aplica una sola vez, sin conversión ni descuento del principal. Una fee en activo distinto pagada por plataforma/tercero se conserva si hay pagador y referencia acreditados, tratamiento separado y no hay diferencia entre enviado y recibido; no crea cargo propio. Referencia reutilizada, datos desconocidos o contradicciones quedan pendientes. Puentes/conversiones y balances completos siguen fuera de alcance.

Fondeadora: la cuenta de cada producto conserva identidad entre períodos y el período solo diferencia documentos/evolución. El rendimiento requiere evidencia explícita de bruto en el total y cada fila; evidencia neta o ambigua queda pendiente incluso si omisiones compensan el saldo. Un mismo original admite componentes de cuenta operativa y Bóveda/Apartados en cualquier orden, con idempotencia y atomicidad por componente.
# Estado del módulo Plata Crédito — 2026-12-06

Implementado localmente en la rama `codex/plata-credit-import-20261206` desde `main` `9935d535011b3bcb4b2e203a7651a324546e2bdc`: carga PDF/imagen, vista de pasivo separada, revisión de filas, fechas, MXN, totales y saldo Decimal, evidencia literal, versión/hash, confirmación atómica/idempotente, bloqueo de solapes, resumen y vínculo manual de pago con retiro bancario. Una categoría desconocida inicia vacía y no se confirma hasta seleccionar explícitamente. Guía: [IMPORTACION-PLATA-CREDITO.md](IMPORTACION-PLATA-CREDITO.md).

Validación local: 43 pruebas Plata/Crédito/intake y Chrome escritorio/móvil aprobados, incluida imagen sintética con Tesseract real. Suite completa: 929; 927 aprobadas. Dos fallos locales ajenos en Hey se reproducen con Tesseract 5.4.0: baja confianza y un `plan_hash` ausente derivado. Los resets HTTP vistos en ejecución anterior pasan aislados y en la suite final. Versiones/reproducción: [ENTORNO-TESSERACT-WINDOWS.md](ENTORNO-TESSERACT-WINDOWS.md). Issue #86 abierto. Actions y revisión remotas del SHA del PR pendientes.

Límites base: MXN; moneda extranjera/conversión, MSI/diferimientos, cambios retroactivos y escaneos reales/otros layouts de tarjeta quedan pendientes; Tesseract real pasó con una imagen sintética del formato. Varias tarjetas se separan mediante alias local estable y revisión manual; no hay verificación automática de identidad. Las muestras locales solo se usaron para revisar formatos; no se importaron ni publicaron.
# Estado vigente — 2026-12-07

Plata Crédito básico está integrado en main (#87, commit c56a280341e70cd073b283ebde063a5a33834da4). Se implementó en rama separada la conciliación manual de un pago de tarjeta contra varios retiros MXN cuya suma exacta coincide, con auditoría, atomicidad e idempotencia. La validación focal 52/52 y Chrome escritorio/móvil pasó; suite completa 936/938. Quedan dos fallos OCR Hey bajo Tesseract Windows 5.4.0: baja confianza y error derivado de `plan_hash`; el reset HTTP de Fondeadora no se reprodujo. Actions/revisión remotas pendientes.

Límites abiertos en #86: alias de tarjeta mal asignados requieren revisión/corrección manual; moneda extranjera/conversión, MSI/diferimientos, disputas/cancelaciones, más de diez patas y filas/layouts no reconocidos siguen pendientes. Los casos incompletos permanecen pendientes.

## Estado — 2026-12-08 — Varias tarjetas Plata Crédito

En rama `codex/plata-credit-multiple-cards-20261208` desde `main` `9bc355dbab2819b74968359a0f87a2e0c01442be`. Cada estado ahora requiere alias local estable, ligado al plan/hash; cada alias lleva saldo, períodos y pagos separados. Los aliases antiguos se migran a `principal`. No se aceptan pagos de tarjetas/estados diferentes dentro de un grupo. Manual, UI y regresiones sintéticas añadidos.

Validación local: Plata/Crédito/intake 61/61; Chrome real escritorio/móvil importó y separó dos tarjetas y mantuvo las conciliaciones de pagos dentro de una tarjeta; suite completa 947 con 944 aprobadas. Fallan dos casos ambientales Hey con Tesseract Windows 5.4.0 (OCR bajo umbral y error derivado de `plan_hash`). Un reset HTTP concurrente Fondeadora es intermitente; el caso pasó aislado 1/1. Actions/revisión y PR pendientes; issue #86 continúa abierto.
