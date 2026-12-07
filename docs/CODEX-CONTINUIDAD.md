# 2026-12-07 — Plata Crédito: pagos parciales agrupados (en progreso)

- main local y remoto están en c56a280341e70cd073b283ebde063a5a33834da4. La rama remota codex/plata-credit-split-payments-20261207 se creó desde ese SHA mediante GitHub API. El checkout principal sigue en main; Git denegó git switch -c codex/plata-credit-split-payments-20261207 al crear .git/worktrees/.../HEAD.lock (Permission denied). La edición se realiza en una copia aislada _codex-plata-split-work; sus cambios no alteran el checkout principal.
- Extensión de #86: una tarjeta MXN puede vincularse manualmente con hasta diez retiros de cuenta de débito si su suma Decimal es exacta y las citas, titularidad y relación se revisan. El pago y cada retiro se bloquean contra reutilización; el grupo se confirma en una transacción y conserva plan/hash y evidencia por pata. Corregir un retiro vuelve pendiente todo el grupo. No cambia efectivo, pasivo ni principal.
- Pruebas sintéticas cubren importe exacto/inexacto, patas repetidas/reutilizadas, orden de selección, incompatibilidad USD, límite de diez, idempotencia, rollback atómico y revisión de un retiro corregido. tests.test_plata_credit tests.test_plata_intake tests.test_book_plata: 52/52. Chrome real Plata Crédito verificó la selección de dos retiros, respuesta obsoleta, confirmación y vista escritorio/móvil. node --check, py_compile y git diff --check pasan.
- Suite local completa: 938 pruebas; 936 pasaron. Fallan dos pruebas OCR de Hey en Tesseract Windows 5.4.0: baja confianza de una imagen y `plan_hash` ausente derivado del rechazo; el reset HTTP concurrente de Fondeadora no se reprodujo. Tesseract/Leptonica 5.4.0/1.84.1, eng/spa/osd; Python 3.11.9, pypdf 6.10.0 y Pillow 13.0.0. La descarga de spa.traineddata se fijó al commit oficial tessdata_fast 87416418657359cb625c412a48b6e1d6d41c29bd; SHA Git del blob verificado 72e901f13ca52cfe34cf239a368b9ed3c0ddaf26.
- Actions, revisión remota y PR para el HEAD final pendientes. Pendientes del módulo: varias tarjetas, moneda extranjera/conversión, más de diez retiros, varios pagos de tarjeta por grupo, MSI/diferimientos, disputas/cancelaciones y layouts no reconocidos. No se usaron ni publicaron documentos personales. No repetir la suite completa por cambios solo documentales.

## 2026-12-06 — Plata integrada: vacíos explícitos y conceptos con origen pendiente

- PR #84 se integró por squash en `main` como `06105a4b80d1d3d8ce1f8b9185fa5c8d2b468e6a`, tras validar HEAD `ede832b5dc35157a5c4a70028fcff81b79cd34fd`. Actions #422 aprobó la suite completa, JavaScript y todos los smokes Chrome; Codex Review del mismo SHA no encontró hallazgos ni hilos abiertos.
- Si falta la sección de movimientos, solo se admite un producto cuando cada flujo está publicado explícitamente como cero, apertura=cierre y el agregado concilia. Los conceptos no clasificados conservan importe firmado, fechas y evidencia con origen `pendiente`; no se cuentan como capital externo y solo se confirman con conciliación exacta.
- La fecha de cargo determina el período efectivo. Operación previa con cargo dentro se conserva y advierte; cargos fuera u operaciones posteriores siguen pendientes. Rollback e idempotencia preexistentes permanecen cubiertos.
- Pruebas Plata lector/libro/imagen: 72/72; Chrome Plata con fixtures ficticios aprobó escritorio/móvil. La suite local de 914 pruebas tuvo dos fallos OCR ajenos de Hey con Tesseract 5.4.0; no se movieron umbrales. Actions remoto completo aprobado.
- El fetch de Git falló por DNS; la integración se hizo mediante la API de GitHub. El checkout divergente original no se tocó. Issue #70 sigue abierto para variantes, evidencia incompleta/ambigua y casos que no concilian. Solo se publicaron fixtures ficticios.
 
## 2026-12-06 — Límites de tamaño TIFF verificados (PR #80)

- PR #80 integrado por squash como `555c762e26783e2e3f534fe4c7ebd1b02e590182`, desde HEAD validado `72fb976474304f05026a995486acba9794337ebe`.
- Se cubren los límites documentados: máximo 30M píxeles por página y 60M por TIFF. El test usa un doble compatible con Pillow sobre frames reales de 2×2 para evitar asignaciones grandes; verifica que OCR no procese la página que rebasa el total. La prueba de 20/21 páginas sigue separada y aprobada.
- Actions #393 aprobó **902 pruebas**, JavaScript y Chrome completos. Codex Review final sin hallazgos; el hilo P1 del doble Pillow se respondió y resolvió. Un intento anterior falló por métodos faltantes en ese doble y no alteró producción; el HEAD corregido pasó.
- Issue #70 continúa abierto para imágenes parciales, OCR/evidencia ambigua, layouts nuevos y TIFF multipágina en otras instituciones. Checkout local divergente conservado.
## 2026-12-06 — Límite de páginas TIFF (PR #79)

- PR #79 integrado por squash como `3587f15a9f0c1630d4006273ec8f305db535ba67`, HEAD validado `f515471216e4cc6691c6fb7f59b3648f30f85ee3`.
- Se prueba con cuadros TIFF pequeños: 20 páginas recorren OCR; 21 se rechazan antes de invocarlo.
- Actions #386, intento 2: **901 pruebas aprobadas**, JavaScript y suite Chrome completa. El primer intento tuvo un fixture TSV mal escapado; corregido y confirmado por el rerun del mismo SHA. El hilo P1 fue respondido y resuelto; Codex Review del HEAD final sin hallazgos.
- Issue #70 sigue abierto para imágenes parciales/ambiguas, otros layouts y TIFF multipágina en instituciones no cubiertas. Checkout local divergente preservado.
## 2026-12-06 — Página TIFF vacía durante OCR Plata (PR #78)

- PR #78 se integró por squash como `44b79e7041ee96449582214c16d55427d2db6390`, desde HEAD validado `40da78be972e837deac46501e8f292bed622841f`.
- La fixture hace físicamente blanca la página 2 y devuelve OCR sin líneas para ella. La regresión comprueba que el lote se bloquea en la ingesta, preserva SHA-256/original y evidencia de páginas 1 y 3, sin registrar movimientos ni documentos.
- Actions #380: **900 pruebas aprobadas**, JavaScript, suite Chrome completa y capturas sintéticas. Codex Review del SHA exacto sin hallazgos importantes y cero hilos abiertos.
- Issue #70 sigue abierto para otros layouts, archivos parciales, OCR/evidencia ambiguos y multipágina en otras instituciones. No se modificó el checkout local divergente.
## 2026-12-06 — Regresión de OCR débil en TIFF Plata (PR #77)

- PR #77 se integró por squash como `37d621f1a6fb53683ef11be1fdf4d2f6c1096dc1`, desde HEAD validado `b32969afca8f3d34d4863b294af6372342c30bce`.
- Actions #374, segundo intento: **899 pruebas aprobadas**, JavaScript y Chrome completo; los flujos Plata de imagen OCR, períodos y varias cuentas por CLABE pasaron en escritorio/móvil. El primer intento falló en el smoke general de cobertura institucional; el segundo completó aprobado.
- Codex Review del HEAD exacto sin hallazgos y sin hilos abiertos.
- Nueva regresión sintética: confianza OCR 72 en una página del TIFF de tres páginas bloquea el lote completo, preserva evidencia/hash de todas las páginas y no registra documentos ni movimientos.
- Issue #70 sigue abierto: imágenes parciales, páginas sin texto, OCR/evidencia ambigua, layouts no compatibles y multipágina de otras instituciones quedan pendientes. Checkout local divergente conservado sin cambios.

## Continuidad vigente — 2026-12-06

- GitHub `main` integró PR #76 como `7372c3b2ec5dab2d62ebe834dbe513d9ba336e2c`. Su HEAD `4931a5a316868b2cf4c1756c8546159422942a1b` obtuvo Actions #369 intento 2: 898 pruebas, JavaScript y Chrome completos aprobados. Review Codex de ese SHA sin hallazgos; 2 hilos resueltos. Issue #70 sigue abierto.
- Plata admite TIFF multipágina hasta 20 páginas, 30M píxeles por página, 60M total y 45 segundos OCR total. Requiere texto verificable en cada página; conserva el original/hash y las citas por página/línea. La interfaz abre PNG por página y descarga el TIFF inalterado.
- Pendientes: TIFF multipágina de otras instituciones, archivos separados, páginas mudas/parciales, evidencia OCR ambigua y layouts no conciliados. Sin extensión a documentos incompletos.
- El checkout `codex/plata-identical-rate-20261205`, HEAD `b670c159c644ef44c77fd0f3bce08ebf798bf3f5`, conserva intactos sus cambios y archivos locales; no se sincronizó.

## Continuidad vigente — 2026-12-05

- GitHub `main` verificado en `a13e7583f45e71b7008db03607fac1819df1fbcb`; PR #72 Plata multi-CLABE y PR #73 BanCoppel imagen ya están integrados. Issue #70 permanece abierto para formatos y evidencias fuera de cobertura.
- Nuevo ajuste Plata sobre saldos reportados: el lector conserva saldos de resumen con tasa/rendimiento ausente o ambiguo como observación documental con localizador; el panel los marca no confirmados y mantiene el bloqueo de cualquier diferencia. 48 pruebas financieras Plata/intake y Chrome desktop/móvil aprobaron con fixtures ficticios; suite completa, Tesseract local de este worktree y Actions del nuevo SHA aún pendientes.
- El worktree `codex/plata-identical-rate-20261205` se conserva con sus cambios rastreados previos; no se sincroniza ni se usa como base de publicación. El incremento limpio se publica desde `main`.

## Estado vigente — 2026-12-06

- Base remota verificada: `main` `1096b9827cbdddc01146a6cbce2d6e14d5552b4b` (PR #71 integrado). Rama remota de trabajo: `codex/plata-multi-clabe-image-20261206`, creada exactamente desde esa base. Issue #70 sigue abierto.
- El incremento amplía Plata imagen para varias CLABE: el despacho OCR usa el lector financiero Plata, conserva resumen y filas por cuenta, exige citas OCR de cada total por CLABE y del bloque agregado, y concilia todas las cuentas en un plan único atómico. La prueba Chrome usa un original sintético con Plata Cuenta y dos cuentas de ahorro; el archivo, las cuentas y las evidencias se muestran separadas.
- Validación local (Windows, procesamiento ficticio): 12/12 pruebas Plata imagen/intake; Chrome headless de Plata multi-CLABE aprobó escritorio/móvil, evidencia original, citas por cuenta, agregado, confirmación y auditoría; node --check y py_compile aprobados. Suite completa: 880 ejecutadas, 877 OK, con 2 fallos/errores dependientes de OCR Hey por confianza baja y 1 reset de conexión HTTP Fondeadora; el caso HTTP Fondeadora pasó aislado, mientras que los 2 casos Hey se reprodujeron aislados. Tesseract 5.4.0/Leptonica 1.84.1, modelos locales eng/spa/osd; Python 3.11.9, Pillow 13.0.0 y pypdf 6.10.0. Actions para el SHA final aún pendiente.
- Límites: solo la imagen completa de un layout reconocido. OCR con confianza menor a 85, CLABE/identidad ambigua, resumen o detalle faltante, cita repetida, conflicto de tasa/rendimiento o diferencia contra el agregado permanecen pendientes. No hay inferencia de agrupaciones, tasa histórica externa, fiscalidad anual ni conversión. No se usaron ni publicaron documentos personales.
- El worktree Windows continúa en el snapshot local `b670c159c644ef44c77fd0f3bce08ebf798bf3f5` con cambios rastreados preexistentes; se conserva intacto y no se ha sincronizado. El código aislado se publica por la rama arriba indicada.
- Siguiente: esperar Actions/revisión del HEAD final, corregir hallazgos y registrar resolución/límites del issue #70. No fusionar hasta obtener validación remota del SHA exacto.

# Continuidad MIS FINANZAS-IA — 2026-12-04

## Estado vigente al 2026-12-04

- Base GitHub verificada: `main` `37a0e1a5f7406a9fe9812153c5d798fca1d326cc`. PR #62 de Openbank imagen quedó integrado; el issue #61 se mantiene abierto por variantes y documentos parciales fuera de cobertura. Rama activa `codex/didi-image-import-20261204`, issue #63 y PR #64; creada desde ese SHA. Desarrollo aislado en `_codex-didi-image-work`, sin modificar el checkout principal ni las copias `_codex-*` previas.
- El incremento DiDi imagen conecta un original completo al plan financiero existente, usa una sola cuenta compartida por ambas vistas y conserva evidencia OCR bruta, resumen, citas por movimiento, revisión/hash e idempotencia. La suite completa pasó 864/864; Chrome imagen, cobertura DiDi y traspaso manual pasaron en escritorio/móvil. Actions y revisión del SHA final están pendientes; no se ha integrado.
- La rama local `codex/recovery-checkout-mifel-20261204` conserva las cuatro notas previas como commit `555171e`; también se preservaron las referencias anteriores y el respaldo externo verificado. No se publicó ningún documento personal.
- PR #60, HEAD `b138c7c8ce65ad643e94770a43836f10ddf14d19`, se integró en `main` como `3af693c8f711a4e4e473cc55b7277f22865dfa39`. Actions aprobó 847 pruebas y Chrome escritorio/móvil para ese HEAD; la revisión no dejó hallazgos abiertos. El issue #59 sigue abierto: documentos Mifel parciales/múltiples, movimientos ambiguos, otros productos y diseños no probados permanecen pendientes.
- Smoke de `iniciar.bat` en la carpeta principal con `LOCALAPPDATA` y SQLite temporales: `GET /api/state` respondió HTTP 200; la base aislada midió 24 KiB y `finally` restauró variables y eliminó el directorio. Ese resultado corresponde al checkout anterior `67284b5`; no se modificó ni se probó el arranque de `main` `37a0e1a` en este incremento.
- Mifel imagen está integrado y el issue #59 queda abierto por límites reales. Openbank imagen está integrado y el issue #61 permanece abierto por límites reales; el incremento activo es DiDi imagen, seguimiento en issue #63.
- Tesseract y `eng`/`spa` siguen locales; el smoke no usó documentos ni saldos personales.

## Snapshot previo a PR #55 (histórico)

- GitHub `main` está en `3ce737093925b5c796187ff8ee69e0766468ceac`, integración por squash del PR #54. Actions #282 y Codex Review aprobaron el HEAD exacto `6dcf648d7546fccaf64997816a84030c02d1f7cd`; los dos hallazgos de clasificación por subcadena y omisión de IVA del resumen quedaron corregidos y resueltos. Issue #53 cerrado; issue #24 sigue abierto para excepciones cripto.
- La suite local Windows tuvo 827/828 por un reset de conexión en un test HTTP grande de Fondeadora; ese test y sus 33 pruebas de módulo pasan aislados. Actions aprobó la suite remota completa. Plata+libro: 47/47; Chrome Plata escritorio/móvil aprobado. El smoke de `iniciar.bat` en un clon aislado y con datos temporales devolvió HTTP 200; los datos se eliminaron. No se sincronizó ni se modificó el checkout principal divergente y con cambios locales.
- Auditoría del inventario contra los 15 perfiles de `PROFILES`, el despacho contable, adaptadores y pruebas de `main`: todas las instituciones tienen extracción/OCR documental de imagen; solo Fondeadora conecta imagen a confirmación financiera. Los otros adaptadores financieros se despachan solo para PDF. Plata ya tiene `PlataReader.read_image`, por lo que es el siguiente incremento de imagen financiera compatible y acotado: admitir un original sintético completo con ambos productos y resumen agregado, conservando revisión OCR por fila y toda la conciliación actual.
- Pendientes: formatos fuera de cobertura; documentos/imágenes parciales, OCR ambiguo o identidad incompleta; cargos no desglosados; casos cripto del issue #24 que carecen de evidencia compatible. Sin servicios/costos, datos personales ni uso del checkout divergente.

## Estado vigente — 2026-12-06

- `main` verificado en `7b8cbe0bb0726c377bcb20eca193ae46dcca31f4`; PR #75 integrado, Actions del HEAD exacto aprobado y revisión sin hallazgos. Issue #70 permanece abierto.
- En curso: `codex/plata-multipage-tiff-ocr-20261206`, desde ese SHA. TIFF multipágina se habilita solo para Plata, con OCR local por página, hash de un solo original, citas numeradas y límites de 20 páginas/30M px por página/60M total/45 s por archivo. Página sin texto o evidencia incompleta queda pendiente. Se añadieron pruebas de aceptación y bloqueo por página ausente.
- Validación local no ejecutada: el checkout divergente/sucio queda intacto. Suite/Chrome/Actions/revisión del SHA final aún por comprobar. Ningún documento o dato personal se publica.

## Estado remoto verificado

- GitHub `main` estaba en `7f9ad39332a2d50223de632ce80dfa7e110ea35e` antes del PR #54. El checkout principal conserva cambios preexistentes y no se sincronizó; el incremento Plata se trabajó desde un clon aislado. Este resumen histórico se conserva; ver el estado vigente al inicio del documento.
- PR #37 integró aceptación SPEI Mifel↔Openbank en Chrome; Actions #230 y revisión del HEAD exacto aprobaron escritorio/móvil, selección/evidencia y persistencia.
- PR #38 integró la cobertura Openbank real en Chrome como `3b7151b2d146a38046ca099a774f7fbd11dabf53`. Actions #233 aprobó la suite, JS y todos los flujos Chrome, incluido el smoke de dos períodos importados fuera de orden, dos cuentas/productos, cuatro evidencias, original abierto y móvil. Codex revisó HEAD `71405c4e44a6080ab5c07ebef81a91c85ba6ceee` sin hallazgos; se corrigió y resolvió el P1 que exigía invocar explícitamente ese modo en Actions.
- PR #39 integró cobertura real Doopla en `main` como `5924701781d8fe50125d30869febc1c5021db77d`. Actions #236 aprobó la suite, JavaScript y Chrome; el smoke confirmó una cuenta de efectivo, dos períodos fuera de orden, dos evidencias abribles, escritorio/móvil y préstamos conservados como observaciones. Codex revisó HEAD `2bcc223fed689cad89ff442b1ba24fffc70f6e8b` sin hallazgos.
- Openbank, Doopla y Fintual tienen aceptación Chrome de cobertura real por cuenta/producto y períodos. PR #40 integró Fintual en `main` como `341d5a05a4b20fde3035cf70aa41ec1d5a15a4d4`; Actions #240 aprobó suite, JavaScript y todos los flujos Chrome, incluido efectivo en una cuenta, dos períodos, dos evidencias y posiciones sin cuentas duplicadas. Codex revisó el HEAD `270d95286e1a5a8a078183886d29e31be1dc91ce` sin hallazgos.
- PR #41 integró CETESdirecto en `main` como `36675d7b99b2644151d7fc089db535e5722245e1`. Actions #243 aprobó suite, JavaScript y Chrome; el smoke confirmó una cuenta de efectivo, dos períodos fuera de orden, dos evidencias abribles, escritorio/móvil y posiciones sin cuentas duplicadas. Codex revisó el HEAD `c80deaba6f1b34f3a1caa9878aa7d233ef6155f7` sin hallazgos.
- PR #42 integró cobertura real YoTePresto en `main` como `6b70a7da762277b8cefe55bbb1c9737876354fc7`. Actions #246 aprobó suite, JavaScript y Chrome; verificó apertura explícitamente revisada, una cuenta de efectivo, dos períodos fuera de orden, originales abribles en escritorio/móvil y préstamos como observaciones. Codex revisó HEAD `16270409c7d2fff6a5642251ab55662366850cb9` sin hallazgos.
- PR #43 integró cobertura real Kapital en `main` como `e22049a8f97071a0a48b194fd5294a0c032d7874`. Actions #249 aprobó suite, JavaScript y Chrome; el smoke confirmó una cuenta operativa, dos períodos fuera de orden, originales abribles y contratos como observaciones. Codex revisó HEAD `5753ab6c3d4182ff4e2a7d90438107ea0c410cf9` sin hallazgos.
- PR #44 integró cobertura Fintual USD como `1a80353520cdb4d5a98d93dcb0897742a666f15a`. HEAD `41f958849d6262c4b0e4b2ebee0c98a1c153d037`; Actions #253 aprobó suite completa, JavaScript y Chrome de todos los flujos desktop/móvil, incluido Fintual USD. Codex review del mismo SHA sin hallazgos. Se corrigió el P1 limitando la exclusión de Alpaca al encabezado institucional; hilo respondido y resuelto.
- PR #45 integró aceptación de cobertura Nu en `main` como `e0447617e192e725331752c572e495e51dd29797`. HEAD `4924f96c22cb6665e25b9d9da4969ff9654caa18`; Actions #256 aprobó suite (825 pruebas), JavaScript y Chrome desktop/móvil de todos los flujos, incluyendo dos cuentas Nu, dos períodos fuera de orden y cuatro evidencias abribles. Codex revisó el mismo SHA sin hallazgos.
- El issue #24 permanece abierto para pendientes cripto: puentes/conversiones, diferencias contradictorias o sin evidencia, redes/activos no modelados y fees cruzadas incompletas. Mantener primero la prioridad de carga y organización institucional.
- Tras PR #46, también Hey tiene cobertura Chrome sintética de dos períodos fuera de orden, una cuenta operativa, dos evidencias abribles, pagarés como observaciones y vistas escritorio/móvil. La cobertura de períodos confirmados incluye Openbank, Doopla, Fintual MXN/USD, CETESdirecto, YoTePresto, Kapital, Nu, Hey y Mifel; no certifica formatos no probados.
- No se probó `iniciar.bat` ni se sincronizó el checkout divergente en esta actualización; la validación de este incremento fue remota. No afirmar estado de arranque local.
- PR #46 HEAD `e8c27aeffa02635d4c1001800df09e4e68961d26`, integrado como `04a94b3f13c815b04e9df6d328332ce0b8c192e2`; Actions #261 aprobó 825 pruebas, JS y todos los Chrome desktop/móvil; review sin hallazgos. Push #262 se canceló por concurrencia de commits documentales; no invalida Actions del HEAD del PR.
- PR #47 Mifel HEAD final `e740b7c00879d78d2e40f06fa4b3e43f07d8ad48`, integrado como `30f084814e2de3b5a2ed1bfbfbf377fece5424b2`. Actions #267 aprobó 825 pruebas, JavaScript y todos los Chrome desktop/móvil; Mifel mostró una cuenta compartida, julio/agosto fuera de orden, dos originales abribles y móvil. Review Codex del mismo SHA sin hallazgos. El primer run #266 detectó que el modo no se enviaba al fixture; corregido, respondido y resuelto.
- PR #48 Fondeadora integrado en `main` como `36fe9998f02378e2a6b510137f42bb2ac1fcbeb8`; HEAD `2f867f13032b4c4d5bd32ac7f17595825a90a926`. Actions #270 aprobó 825 pruebas, JavaScript y todos los Chrome desktop/móvil. El smoke verificó un Apartado en dos períodos sintéticos fuera de orden, los dos originales abribles y vista móvil; review Codex del mismo SHA sin hallazgos ni hilos.
- PR #49 DiDi: HEAD `4c06debb1ad57ed15730ece0ea57a660d786a86a`, integrado en `main` como `dcdcbad9ceaac7324247fa7849b9b4a01acd173c`. Actions #273 aprobó 825 pruebas, JavaScript y todos los flujos Chrome escritorio/móvil; dos períodos fuera de orden, una cuenta y originales abribles. Codex Review sin hallazgos ni hilos.
- PR #50 BanCoppel: HEAD `2bfb52d2a8dd7385dac1278d7e229dee30d9ec10`, integrado en `main` como `085ccb6e9e29be8f227191582f0ab0efc8d44567`. Actions #275 aprobó 825 pruebas, JavaScript y Chrome completo; el smoke comprobó dos períodos internos consecutivos fuera de orden, una cuenta estable, dos originales y vistas escritorio/móvil. Codex Review del mismo SHA sin hallazgos ni hilos.
- PR #51 SuperTasas: HEAD `e03c8d6d29168e29fe110adde64ae2b1b8fc5686`, integrado como `a92c6cd73e2e564f9bb74658f4ece0d31e84c91a`. Actions #277 aprobó 825 pruebas, JavaScript y todos los flujos Chrome escritorio/móvil; el smoke confirmó enero/febrero fuera de orden, una cuenta de efectivo, observaciones a plazo separadas y originales abribles. Codex Review del mismo SHA sin hallazgos ni hilos.
- La auditoría del issue #24 confirmó que las fees en otro activo pagadas por plataforma/tercero con referencia y evidencia explícitas ya están implementadas y probadas; no producen cargo a activos/cuentas propios. Se corrigió la descripción del issue. Puentes/conversiones, diferencias contradictorias o no explicadas y fees con datos faltantes permanecen pendientes.
- Checkout local y recuperación continúan intactos, sin sincronizar ni probar `iniciar.bat`. No queda implementación cripto compatible identificada sin ampliar a casos fuera de alcance; conservar esos casos como pendientes.


## Histórico conservado

Los apartados siguientes son snapshots anteriores a los merges descritos arriba; se mantienen como registro, no como estado actual.

---

## Verificación posterior a PR #27 — 2026-12-03

- GitHub `main` está integrado en `f09d676457e4b94d014c52a3ca451ee2b0699bfc`. PR #27, HEAD `8cbfedfa23decf487519a3edb800494c5d6fde8b`, eliminó el enlace automático de parejas Plata por coincidencia de fecha/importe: ambas patas quedan pendientes hasta selección manual, evidencia de las dos y declaración de propiedad en el conciliador común. Parejas ambiguas o sin contraparte identificable bloquean el lote.
- Actions #182 aprobó el HEAD del PR; revisión Codex de ese mismo SHA terminó sin hallazgos ni hilos abiertos. Actions #183 aprobó el commit integrado, con suite completa, JavaScript, Chrome y capturas sintéticas.
- Pruebas locales del cambio: Plata + conciliador, 28/28; `node --check finanzas/web/app.js`; humo de navegador escritorio/móvil. La suite local tuvo un reset transitorio de loopback (818/819); la prueba afectada pasó aislada y Actions aprobó el SHA del PR y el commit integrado.
- Checkout principal preservado en `867533a5cc7959da86119884c7c11fde3cc4d47c`, con modificaciones documentales locales y copias/ZIPs `_codex-*` sin rastrear; la referencia local `origin/main` también está desactualizada. No se sincronizó ni se tocaron ramas/cambios personales. Se conserva `codex/recovery-checkout-20261202`.
- El PR #2 es el PR cerrado de reinversión SuperTasas, no el pendiente cripto. El seguimiento cripto vigente es el issue #24, abierto. Dos anotaciones colocadas por error en PR #2 fueron editadas para corregir su destino; el resultado de Plata quedó registrado en PR #27.
- Estado al corte de PR #27: Plata admitía solo conceptos normalizados. La rama de comisiones/IVA descrita al inicio amplía ese mapeo con filas explícitas y conciliadas; el registro histórico del PR #27 no se reescribe.

## Plata-imagen integrada — issue #56

PR #57 se fusionó con squash el 2026-12-04 como `f5dec70c095f725dddd1305417459f22d3367061`; su HEAD `91712a33f953076a8145622bc4a01e4b21d60c35` tuvo Actions #289 aprobado (suite de 836 pruebas, JavaScript y flujos Chrome completos) y revisión Codex sin problemas importantes ni hilos abiertos. Issue #56 quedó resuelto por el PR. La rama `codex/plata-image-import-20261204` partió del `main` `e602e662f96a895a20c235610617e350812f8b59`. Plata admite imagen completa con OCR local, dos productos, agregado, evidencia por línea/original, importación atómica, idempotencia y auditoría de plan/hash. La suite completa local aprobó 836/836; 42 pruebas Plata afectadas y Chrome escritorio/móvil aprobaron. El checkout principal permanece intacto; la copia aislada está sincronizada en `main` `f5dec70c095f725dddd1305417459f22d3367061`, y se conserva la rama de trabajo.

Límites vigentes: se admite un solo archivo de imagen completa de Plata. OCR incompleto, confianza menor a 85, identidad dudosa o conciliación contradictoria queda pendiente; se conserva evidencia y la confirmación HTTP no persiste movimientos aunque falte hash confirmable. No se importa financieramente imagen para otras instituciones ni PDF escaneado multipágina. La prueba ficticia mostró variación entre Tesseract 5.3/Ubuntu y 5.5/Windows; las regresiones aceptan lectura conciliada o pendiente segura. El smoke Windows necesita `FINANZAS_TEST_PYTHON` apuntando al `.venv` porque el alias Windows Store `python3` da `EACCES`.

Siguiente paso sugerido: auditar el inventario de lectores existentes y escoger la siguiente institución con evidencia y formato sintético disponibles para completar carga/organización antes de ampliar excepciones cripto. Issue #2 y seguimiento cripto permanecen abiertos para sus pendientes reales.

Repositorio: https://github.com/D3ckardCain/MIS-FINANZAS-IA

## Estado local y remoto

- GitHub `main` está en `f77ff8fc775e7c52aae1740007c9598c0d10eb3c` tras integrar PR #22. Las refs locales `main`/`origin/main` siguen en `867533a5cc7959da86119884c7c11fde3cc4d47c`, sin cambios rastreados; el checkout está un commit detrás. Se conservan las copias indicadas abajo y `_codex-didi-transfer-work/` con su ZIP.
- PR #22 integró aceptación manual de traspasos DiDi↔Openbank por squash como `f77ff8fc775e7c52aae1740007c9598c0d10eb3c`. Actions #166 y revisión Codex aprobaron el HEAD exacto `627693d1100113dc61a542ab3ac101c766cf6eb4` sin hallazgos.
- El checkout local y las refs `main`/`origin/main` están sincronizados en `867533a5cc7959da86119884c7c11fde3cc4d47c`, sin cambios rastreados. PR #21 integró la identidad económica y vínculos manuales de BanCoppel; Actions #164 y revisión Codex aprobaron el HEAD exacto `8477c2bb2a33f8406a3b8ef7c6467110a9131329`. Se conservan `_codex-institution-coverage-summary/`, `_codex-institutional-batch-upload/`, `._codex-fondeadora-vault-apartados/` y `_codex-bancoppel-work/`.
- PR #18 quedó integrado con squash en `922a0c3c92fde9f61c375f240d5be5d6527bbb52`. Actions #154 aprobó su HEAD exacto `b0cec6d0281ef1c5338c13f6d4672de6d36142ec` con 796 pruebas y Chrome escritorio/móvil; revisión Codex sin problemas importantes. Actions #157 verificó después el commit documental `040f5ffefa0980293f9a6a4387d70eecbde2284c` con 796 pruebas y Chrome escritorio/móvil.
- Issue #2 sigue abierto. Parejas y tramos cripto básicos, TXID EVM con/sin `0x`, revisión de patas obsoletas, fees en otro activo y pagadores externos tienen decisiones/pruebas integradas; puentes, conversiones y casos no explicados continúan pendientes.
- PR #19 integró el inventario reconciliado en `38324b9674a66f6b97e50c78cf7fa4fd3b0979ed`. Su HEAD exacto `9c8f68ee6097137d8c7ba37e36491b8d9a16803a` obtuvo Actions #158 exitoso (suite, JavaScript y Chrome) y revisión Codex sin hallazgos ni hilos pendientes. PR #16 (`aaa4593f7a0d7f168a595a06aa96726f4ec23438`) se cerró como sustituido: partía de `2f801187b32ec5b0ca2f82e4df1d77e296040bf1` y tenía conflictos contra main. Sus notas válidas de Hey/Nu se reconciliaron en el mapeo.
- PR #20 actualizó esta continuidad/registro y se integró como `ba755dca88aa64dcfdc08ff427f63484c7fc3cd6`; Actions #160 y revisión Codex aprobaron su HEAD exacto `160e49c42f90bd9e59ec7c20c31794f6459515fd` sin hallazgos. PR #16 quedó sustituido/cerrado. PR #21 se fusionó mediante squash como `867533a5cc7959da86119884c7c11fde3cc4d47c`; Actions #164 y revisión Codex del HEAD `8477c2bb2a33f8406a3b8ef7c6467110a9131329` aprobaron suite completa, Chrome y diff sin hallazgos. El intento previo local `git pull --ff-only origin main` falló al abrir `.git/FETCH_HEAD`; tras ejecutarlo el titular desde PowerShell, main quedó sincronizado en `867533a`.
- La sesión no puede crear refs locales: `git switch -c codex/didi-transfer-acceptance` devolvió `fatal: cannot lock ref 'refs/heads/codex/didi-transfer-acceptance': Unable to create 'C:/Users/sando/source/repos/MIS-FINANZAS-IA/.git/refs/heads/codex/didi-transfer-acceptance.lock': Permission denied`. No se cambiaron ACL. La rama de trabajo se creó por API desde `867533a5cc7959da86119884c7c11fde3cc4d47c`; cambios limitados a pruebas/documentación/workflow en una copia aislada.

## Inventario institucional revisado

`docs/MAPEO-PENDIENTE.md` cruza `PROFILES`, `FinancialBook._plan`, adaptadores de importación y suites correspondientes. Corrige los estados de Hey y Nu que PR #16 tenía identificados, agrega YoTePresto omitido y distingue el ledger cripto del libro institucional. Las pruebas citadas son sintéticas y no certifican todos los documentos reales.

Alpaca permanece como perfil técnico de Fintual USD, no como institución independiente. Las diferencias, cuentas o productos no acreditados siguen pendientes; no se usan documentos personales.

## Entorno y reglas

Python 3.11.9; Tesseract local 5.5.5/Leptonica 1.87.0, idiomas `eng`/`spa` dentro de `.venv`. Procedimiento reproducible en `docs/ENTORNO-TESSERACT-WINDOWS.md`. Objetivo de costo USD 0, persistencia local/offline. No importar el Excel personal, publicar originales/saldos ni modificar otros proyectos. Importes Decimal, desconocido distinto de cero; no crear ajustes para cuadrar.

## Estado y siguiente incremento

`main` está en `97cfd645316916112e3c53084f3537976e7a227d`. PR #35 integró aceptación Chrome de SPEI operativo Fondeadora↔Openbank y PR #36 cobertura Plata con dos productos, dos períodos y evidencia accesible. Actions #224 y #228 aprobaron suite, JavaScript, Chrome y capturas en sus HEAD exactos; sus hilos quedaron resueltos.

La rama `codex/mifel-spei-browser-acceptance` añade aceptación Chrome de SPEI Mifel↔Openbank con selección/evidencia/propiedad, confirmación neutral, reapertura y vista móvil. Layouts adicionales y contrapartes ambiguas siguen pendientes. El issue #24 permanece abierto para puentes/conversiones y diferencias cripto sin evidencia. Checkout y ramas de recuperación local quedan intactos.



## Hey desde imagen OCR — issue #65 (en desarrollo)

Rama remota `codex/hey-image-import-20261205`, creada desde el `main` verificado `ba13dc8ab1c1454be88c3ddd396fb760310882a1`. Se trabaja en la copia aislada `_codex-hey-image-work`; el checkout principal y las carpetas/ZIP `_codex-*` no se modificaron.

El incremento habilita el camino financiero Hey desde una imagen completa del layout soportado: reconstrucción de columnas mediante coordenadas OCR, confianza mínima 85, identidad y evidencia del original/hash preservadas, evidencia por fila, plan auditable, confirmación atómica, idempotencia y reintento tras rollback. Pruebas nuevas cubren OCR real Tesseract con fixture sintético, baja confianza segura y rollback/reintento. El smoke Chrome confirma vista, original, evidencia, auditoría y dimensiones escritorio/móvil.

Validación local en copia aislada: suite completa 867/867; pruebas `tests.test_book_hey_image` 3/3 con Tesseract real; `node --check` aprobado; Chrome Hey imagen, reinversión y cobertura por períodos aprobados en escritorio/móvil. Tesseract local 5.5.5/Leptonica 1.87.0, modelos `eng`/`spa`; procedimiento en `docs/ENTORNO-TESSERACT-WINDOWS.md`. El código está publicado en PR #65 desde `codex/hey-image-import-20261205`. HEAD funcional `9059bd156867e0eb61b327da3a1d0988ff9145ba`: Actions #321 aprobó suite y flujos Chrome; revisión Codex del mismo SHA sin hallazgos importantes. El hallazgo de conciliación OCR se corrigió y su hilo quedó resuelto. Esta nota actualiza continuidad; PR abierto y sin fusionar.

Límites: una imagen completa del formato reconocido; parcial/multipágina, OCR <85, discrepancias, comisiones no mapeadas y evidencias ambiguas quedan pendientes. Sin documentos personales ni cambios al checkout principal.
# Incremento Plata Crédito — 2026-12-06

Worktree: `plata-credit`, rama local `codex/plata-credit-import-20261206`, basada en el `main` verificado `9935d535011b3bcb4b2e203a7651a324546e2bdc`. Los cambios quedan en este worktree, separados de la rama de controles de transferencias. La guía está en `docs/IMPORTACION-PLATA-CREDITO.md`.

El libro de deuda y el resumen permanecen separados de efectivo/inversiones. Cada movimiento y total requiere cita literal, período y revisión; desconocidos inician sin categoría y bloquean hasta una selección explícita. El enlace a retiro bancario es manual uno-a-uno, exige MXN e importe exactos, evidencia y declaraciones de titularidad/relación; se persiste como auditoría sin cambiar saldos ni principal. Pagos en partes, varias tarjetas, moneda extranjera/conversión, MSI y cambios entre cortes siguen pendientes.

Validación local: 43 pruebas Plata/Crédito/intake y Chrome escritorio/móvil aprobados, incluida imagen sintética con Tesseract real. Suite 929: 927 aprobadas; dos fallos reproducibles ajenos en Hey con Tesseract 5.4.0 (confianza baja y `plan_hash` ausente como consecuencia). Los resets HTTP vistos antes pasan aislados y en la suite final. Entorno TLS/Python/Tesseract: `docs/ENTORNO-TESSERACT-WINDOWS.md`. Muestras locales usadas solo para compatibilidad, sin importarlas al ledger ni publicar contenido. Seguimiento en issue #86. Pendiente commit, PR, Actions y revisión del mismo SHA.

## Plata Crédito — correcciones a revisión automática del PR #87

La revisión encontró cuatro riesgos en el primer HEAD: importe/fechas/descripción no ligados a la fila citada; filas compensadas omitibles; reutilización de patas reportada como duplicado; y vínculos que no se invalidaban cuando cambiaba el retiro. En la rama `codex/plata-credit-import-20261206` se corrigió la comprobación contra cada fila original, se exige cobertura sin repetir de todas las filas reconocidas y se concilian también los totales adicionales. Idempotencia ahora requiere las dos patas y el hash original. Un retiro corregido vuelve el vínculo pendiente, deja de contarse como conciliado y la UI mantiene visibles el motivo y las evidencias para abrir.

Regresiones nuevas incluyen importe/fechas alteradas, cita duplicada, interés/devolución omitidos que se compensan, pata reutilizada, hash idempotente y retiro corregido. `tests.test_plata_credit tests.test_plata_intake tests.test_book_plata`: 47/47; Chrome Plata Crédito real: escritorio/móvil, importación, respuesta obsoleta, vínculo y visualización de vínculo pendiente aprobados. Suite local: 933 ejecutadas, 930 aprobadas; 1 fallo de confianza OCR Hey con Tesseract Windows 5.4.0 y 2 errores de conexión HTTP durante ejecución concurrente; `tests.test_intake` y el caso HTTP Fondeadora >8 KiB aprobaron aislados. El Actions previo (SHA `a98017c09b70c6c4af7fcdebf578b40b67e718d6`) pasó suite, pero falló el Chrome de Fondeadora Bóveda/Apartados, ajeno a este cambio. Nuevo commit, Actions y revisión siguen pendientes.

El lector solo puede probar cobertura de filas que reconoce en el layout; filas no parseadas, escaneos distintos, varias tarjetas, moneda extranjera/conversión, pagos fraccionados, MSI y disputas/cancelaciones no modeladas continúan sin confirmar. No se importaron/publicaron documentos personales. Issue #86 continúa abierto.

Actions #427 quedó rojo en el smoke Fondeadora porque, tras reabrir el original confirmado, la prueba intentaba preparar el segundo producto sin volver a seleccionar la pestaña Inversiones. Se añadió la selección explícita de la vista; `node tests/browser_fondeadora_smoke.js` pasó en Chrome local, con ambos productos, cuenta operativa, conciliación de principal y escritorio/móvil. Este cambio solo corrige la secuencia de la prueba; no modifica la lógica de Fondeadora. Suite remota sí pasó en #427. Nuevo commit y Actions del SHA final pendientes.
