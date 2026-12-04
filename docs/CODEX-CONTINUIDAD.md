# Continuidad MIS FINANZAS-IA — 2026-12-04

## Incremento Plata — comisiones e IVA explícitos

- Rama `codex/plata-explicit-commissions`, creada desde GitHub `main` `7f9ad39332a2d50223de632ce80dfa7e110ea35e` en un checkout aislado para conservar los cambios existentes de la carpeta principal.
- Plata admite ahora cargos de comisión e IVA solo desde filas negativas separadas con descripción inequívoca. Se concilian importes por producto y total; no se deducen cargos de diferencias, ni se divide una fila combinada. Los cargos duplicados que no coinciden con los totales, conceptos ambiguos y diferencias quedan bloqueados. Cashback y principal no cambian por registrar los gastos.
- Añadidas regresiones de aceptación, HTTP, componente ausente/positivo/ambiguo, suma duplicada o contradictoria, rollback después de escribir e idempotencia. Manual e inventario actualizados.
- Validación local: suite completa **828/828** con Python 3.11 y Tesseract 5.5.5/Leptonica 1.87.0 más modelos `eng`/`spa`; pruebas afectadas Plata **34/34**; `py_compile`, `node --check` y Chrome Plata escritorio/móvil aprobados. Las rutas OCR se configuraron solo en el proceso de prueba y se restauraron.
- Pendiente: Actions/revisión remotos del PR de este incremento. No se certifican conceptos compuestos, positivos, fuera del corte ni formatos Plata distintos; permanecen pendientes. Sin costos de servicio, datos personales ni cambios en la rama principal.

## Estado remoto verificado

- GitHub `main` está en `7f9ad39332a2d50223de632ce80dfa7e110ea35e` tras integrar PR #52 (aclaración de límites cripto). PR #51 SuperTasas está integrado como `a92c6cd73e2e564f9bb74658f4ece0d31e84c91a`; PR #50 BanCoppel como `085ccb6e9e29be8f227191582f0ab0efc8d44567`; PR #49 DiDi como `dcdcbad9ceaac7324247fa7849b9b4a01acd173c`. PR #48 Fondeadora, #47 Mifel, #46 Hey y #45 Nu también están integrados. El checkout principal conserva cambios preexistentes y no se sincronizó; este incremento se trabajó desde un clon aislado. `iniciar.bat` local no verificado.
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

## Siguiente paso

Auditar el inventario institucional contra el código y las pruebas actuales de `main`, corregir sus filas obsoletas y escoger el siguiente hueco institucional concreto antes de ampliar excepciones cripto. No desarrollar sobre el checkout divergente; cualquier incremento nuevo debe partir del SHA actual de `origin/main`.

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

