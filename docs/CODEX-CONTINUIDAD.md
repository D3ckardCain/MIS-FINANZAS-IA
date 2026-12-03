# Continuidad local en Codex — 2026-12-02

Repositorio: https://github.com/D3ckardCain/MIS-FINANZAS-IA

## Punto validado

Base remota actual: `main` en `72cf100cd28b1509e3af268ac794584dea9099d1` (PR #4 integrado). El checkout local continúa en código equivalente a la cabeza PR #4 `633858d`, rama de trabajo renombrada a `codex/crypto-fees-reconciliation`; cambios locales de fees/traslados sin TXID pendientes de validación y publicación. No se sobrescribió el checkout.

- App local Python/SQLite, bandeja PDF/imagen, OCR local y evidencia original.
- Integración de efectivo de instituciones, con reglas y límites en `docs/PLAN.md` y manuales específicos. Nu admite agregado o Cajitas individuales acreditadas. Fintual mantiene sus portafolios MXN/USD separados.
- Evolución por cuenta/período, cobertura y diferencias; conciliación revisada de traspasos bancarios completos del mismo importe/unidad, con auditoría y sin capital externo adicional.
- Registro cripto BingX/Pionex: spot/pagos con variaciones nativas; futuros/bots como observaciones. Deduplicación por fill/pago/instante, comisiones desconocidas preservadas. No certifica saldos, costos fiscales o posiciones completas.
- Los tres flujos Chrome (Nu, traspasos y cripto) se validaron. Pruebas y capturas exclusivamente ficticias. No se han importado movimientos personales.

## Incrementos cripto integrados y trabajo vigente

Tramos seleccionados explícitamente e idempotencia están integrados por PR #4 en `main` (`72cf100`), Actions aprobado para HEAD `633858d`. El incremento local D036/D037 amplía cantidades enviadas/recibidas, fee acreditada que explica diferencias exactas y traslados internos seleccionados sin TXID; comprobar suite/Chrome y publicar como PR nuevo antes de integrar.

El archivo `borradores/cripto-traspasos-wallets-incompleto.patch` se conserva como evidencia histórica sin aplicar literalmente: el diseño funcional se implementó en el módulo existente y con el catálogo actual. La descripción/criterios del borrador quedan supersedidos por `docs/DECISIONES.md` D033/D034 y `docs/REGISTRO-CRIPTO.md`; no reutilizar sus referencias a un módulo ausente.

## Trabajo local y protecciones

La carpeta autorizada es este repositorio. Al continuar, comprobar rama/cambios locales antes de escribir; preservar trabajo y copias de seguridad. No tocar OPENMONTAGE-IA, GeeLark-IA u otros proyectos del PC. No subir documentos ni datos financieros personales.

Arranque de la app: `python -m finanzas.app` o `iniciar.bat`. `.venv` local, Tesseract 5.5.5/Leptonica 1.87.0 y modelos `eng`/`spa` se configuran según `docs/ENTORNO-TESSERACT-WINDOWS.md`; no modificar Python global. Extras PDF/imagen y `tzdata` están documentados. Suite completa: **729 aprobadas**; módulo cripto/API: **41 aprobadas**, incluye HTTP con OCR real. Chrome cripto con selector y confirmación de tramos aprobado en escritorio/móvil; `py_compile`, `node --check`, `git diff --check` aprobados. PR #3 está integrado en `main` como `d6e71c3`; TXID EVM `0x` preserva la fuente y normaliza solo al conciliar. El review encontró carrera por respuesta antigua de `group-plan`: corregida con versiones/snapshot de patas y propiedad; respuesta descartada y confirmación revalidada. Chrome prueba A+B→A+C con respuesta HTTP retenida. Actions aprobó las correcciones en runs 46829819635 y 46831576673. Hallazgo resuelto; PR #4 integrado en `72cf100`; issue #2 permanece abierto.

Limitaciones: puentes/conversiones, fees en otro activo o no acreditadas, diferencias no explicadas, otras referencias internas que no sean una clave compartida y prueba independiente de propiedad siguen pendientes; no hay consulta blockchain. No instalar servicios de pago ni claves de API; no detener servicios ajenos del PC. Issue #2 queda abierto.

## Registro de este incremento — 2026-12-02

- Rama `codex-crypto-transfer-tranches`, creada desde `main` en `d6e71c3`. Implementación local: selector explícito one-to-many/many-to-one, plan/hash, propiedad por declaración, validación de activo/red/base, suma Decimal exacta, patas indivisibles, idempotencia, rollback, bloqueo de reuso y neutralidad de principal manteniendo fees.
- Validación final local: 729 pruebas completas, de las cuales 41 son cripto libro/API; Chrome cripto escritorio/móvil con tramo one-to-many aprobado; `py_compile`, `node --check` y `git diff --check` aprobados. Los 720 de `main` eran el hito anterior; este incremento añade nueve métodos de prueba.
- Pendiente publicar commit/PR y obtener Actions para SHA final. GitHub issue #2 debe actualizarse con SHA, PR y límites; no cerrar ni fusionar.


## Continuidad — 2026-12-02, después de integrar PR #4

- Issue #2 sigue abierto. Inicio de la ventana autónoma: 2026-12-02 07:34:49 UTC; fin previsto 14:34:49 UTC.
- Trabajo local actual describe D036/D037 en el Registro cripto y decisiones; probar antes de publicar. Suite completa local: **736 OK**; Chrome cripto desktop/móvil y API HTTP fee/traslado sin TXID aprobados. Últimos resultados en `docs/AVANCES.md`.
- Restricción local anterior: fetch remoto falla `Could not resolve host: github.com`; operaciones Git de índice/ORIG_HEAD fallan `Permission denied`. No cambiar ACL ni usar reset/clean. Se puede continuar con GitHub Git Database API y mantener la copia local intacta.
- Configurar OCR por proceso de PowerShell antes de pruebas HTTP/Chrome: `.venv\tesseract\bin` y `.venv\build\msys64\mingw64\bin` al inicio de PATH; `TESSDATA_PREFIX=.venv\tesseract\share\tessdata`; navegador usa Python de `.venv`.
- Límites no resueltos: reconciliación de fees en otro activo o soportadas por tercero, evidencia no concluyente, bridges/conversiones, saldo completo y declaración blockchain de propiedad. No crear sugerencias solo por fechas/importes. Después de validar fees y transferencias sin TXID, avanzar a tasas históricas/reinversión solo si resta ventana, documentando fuentes oficiales fechadas.


## Continuidad posterior a PR #5 — 2026-12-02

`main` remoto: `13aa82f4e50e248268b9cd0ecf108ca8e8946606`; PR #5 integrado con Actions aprobado para HEAD `6108955b818b233215cbb2e86232fdf1d1693f25`. Issue #2 permanece abierto. La rama `codex/historical-terms-provenance` parte de este main. El checkout local conserva cambios anteriores de PR #5 contra refs viejos; no se usó reset/clean ni se cambiaron permisos. Tesseract local 5.5.5/Leptonica 1.87.0 según `docs/ENTORNO-TESSERACT-WINDOWS.md`.

Tasas/reinversión: Hey ya entrega contratos fechados y propuestas con evidencia; SuperTasas expone tasas y proyecciones; el ledger soporta vínculos explícitos de reinversión. El cambio normaliza su procedencia y estatus sin calcular rendimiento. 739 tests OK y Chrome desktop/móvil Nu/traspasos/cripto OK; CI/Actions del PR nuevo queda pendiente. Limitaciones y siguiente alcance, en D038/PLAN: catálogo de condiciones históricas oficiales (vigencia, plazos, topes, escalones y elegibilidad) y fixture visual específico de términos Hey/SuperTasas.


## Continuidad — catálogo de tasas (2026-12-02)

Corrección de estado: PR #6 fue fusionado por squash en `main` como `53534e0b016a8f65097e3c35f4142d7230c57ea2`; Actions aprobó el HEAD `261734d4b7608370d01ab39fad9b72a078e5c012` (run 46842471692). Issue #2 sigue abierto.

Siguiente rama remota: `codex/supertasas-historical-terms`, desde `main` `53534e0`. Implementa una ficha oficial con vigencia abril 2026 para SuperTasas Empresarial, persona moral. Suite completa 746 OK (739 base + 7), Chrome desktop/móvil para catálogo y los tres flujos Nu/traspasos/cripto aprobados en Actions run 46846220318 para código SHA `6f22b264d8ab63648c7876db4cafe6334735fb24`. Primera ejecución local tuvo `ConnectionResetError`, repetición completa pasó. Un commit documental posterior volverá a correr Actions en su SHA final. Frecuencias no publicadas siguen desconocidas. No se aplica a otras cuentas/fechas ni calcula intereses. El checkout local sigue en refs antiguos; preservar sin reset/clean ni cambios ACL; publicación mediante GitHub API.


## Continuidad — ficha SuperTasas persona física (2026-12-02)

- Inicio autónomo: 2026-12-02 07:34:49 UTC; fin previsto: 14:34:49 UTC. Main remoto base de este incremento: `6cbda8d117e1f5be3ca5b1a77f65d714777e8f49`; PR #7 integrado y Actions aprobado. Issue #2 abierto; no había PRs abiertos.
- Checkout local: rama `codex/crypto-fees-reconciliation`, `HEAD 633858d`, seis commits locales antiguos por delante de la referencia remota y varios cambios previos en el worktree. Se conserva sin sobrescribir, resetear o limpiar. Este PR parte de main mediante GitHub API. No se cambiaron permisos.
- Catálogo añadido: segunda ficha oficial SuperTasas persona física (p.15), separada de persona moral (p.16); mínimo MXN 1, tope físico MXN 5m frente a MXN 8m empresarial, tasas/GAT abril 2026. Comisión posible en corresponsales queda condicional y sin valor. Fuente oficial: https://supertasas.com/costosycomisiones-04-26.pdf#page=15.
- Validación local con `.venv`, Tesseract 5.5.5/Leptonica 1.87.0: 747/747 pruebas; 20 afectadas; HTTP y Chrome real Nu, traspasos y cripto en escritorio/móvil. Captura de tasas móvil revisada, sintética/no publicada. `node --check`, `py_compile`, `git diff --check` OK.
- Próximo: PR/Actions en SHA exacto, atender fallos/hallazgos, actualizar issue #2 e integrar solo con revisión/CI aprobados; mantener issue abierto.


## Continuidad — confirmación revisada Hey (2026-12-02)

- Main remoto tras PR #8: `1760a8be190d1862245440fda45bc9358ab5c224`; issue #2 abierto. PR #8 HEAD `8a7f01567f0529a59f4e157dc1f44b22dfd3eae1`, Actions 46849870649 aprobó el mismo SHA; revisión automática sin hallazgos; fusionado.
- Nuevo incremento: propuesta de reinversión Hey permanece pendiente hasta selección expresa de candidata. Cuatro filas/contratos y la fórmula principal + interés - ISR = nueva apertura deben cuadrar exactamente. Principal devuelto y nueva apertura comparten ID de reinversión; interés/ISR independientes. Plan hash ata selección, versionado local descarta respuesta retrasada si cambia checkbox; el smoke Chrome retiene y libera una respuesta vieja; fallo inducido revierte lote; retry no duplica.
- Validación local: 751/751; 61 pruebas ledger/Hey; Chrome nuevo Hey escritorio/móvil, y smokes Nu/traspasos/cripto aprobados. node --check, py_compile y git diff --check OK. Capturas sintéticas no publicadas.
- Checkout sigue en `codex/crypto-fees-reconciliation`, HEAD `633858d`, con commits/cambios previos; evitar sobrescrituras, reset/clean y ACL. Publicar rama desde main usando GitHub API.
- Pendiente Actions en SHA final, revisión automática, actualizar PR/issue #2 e integrar solo con validaciones aprobadas.

## Reconciliación local completada — 2026-12-02

- `main` local y `origin/main`: `8f2c568a525f8a267c38e07e20982dceed847975` al inicio de la verificación. Checkout limpio antes de actualizar esta nota.
- Rama de recuperación preservada: `codex/recovery-checkout-20261202` (snapshot `596a4c6`; conserva cambios locales anteriores al fast-forward).
- Suite completa: 751 pruebas aprobadas durante la reconciliación. No se repitió en esta comprobación porque no hubo cambios de código.
- `iniciar.bat`: `Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8766/` devolvió HTTP 200 y contenido de la app. Datos dirigidos a `%TEMP%\\MIS-FINANZAS-IA-recovery-20261202-110647\\iniciar-sandbox`; la base personal no se usó.
- El `finally` cerró el `cmd.exe` de prueba y su hijo Python directo; restauró `PATH`, `TESSDATA_PREFIX`, `LOCALAPPDATA` y `BROWSER`.


## Continuidad — comisiones externas cripto (2026-12-02)

- `main` local y `origin/main` verificados en `8a7e6361495be7c7034023ea40175d24c26d0d16`, `git status` limpio. Se mantienen `respaldo-main-1e57897` (`1e578974...`) y `codex/recovery-checkout-20261202` (`596a4c6...`).
- `iniciar.bat` se comprobó sobre ese SHA con `LOCALAPPDATA`/`APPDATA` bajo carpeta GUID temporal, navegador deshabilitado solo en el proceso de prueba y limpieza `finally`: `Invoke-WebRequest -UseBasicParsing` a `127.0.0.1:8766` respondió HTTP 200 y título esperado; se cerraron únicamente procesos propios de prueba y se retiraron los datos aislados.
- Nuevo incremento desde ese `main`: `codex/crypto-external-paid-fees`. Comisiones en activo distinto declaradas expresamente a cargo de plataforma/tercero ahora preservan importe, activo, referencia y evidencia, no aceptan cuenta propia ni generan efecto de fee en los activos/cuentas del usuario. Siguen requiriendo tratamiento separado; no explican diferencias ni se descuentan del principal. Pagador incierto, evidencia contradictoria o referencia ausente permanecen pendientes.
- La UI etiqueta los pagadores, requiere referencia y oculta la cuenta de cargo propia al elegir plataforma/tercero; la previsualización de operación y la conciliación informan “sin débito en cuenta propia”.
- Validación local: suite completa **761/761**; `tests.test_crypto_book` **58/58** (incluye HTTP con OCR real); Chrome cripto desktop/móvil validó revisión, confirmación de pagadores externos y enlace de principal. `py_compile`, `node --check` para ambos JavaScript y `git diff --check` aprobados. Fixtures son sintéticos; no se utilizaron datos personales.
- Entorno: `.venv` local con Python 3.11.9 y Tesseract 5.5.5/Leptonica 1.87.0, modelos `eng`/`spa`, según `ENTORNO-TESSERACT-WINDOWS.md`.
- Issue #2 permanece abierto. Pendientes: puentes/conversiones, discrepancias de principal no explicadas o contradictorias, casos con pagador sin evidencia verificable y balance/tenencia completa; la propiedad de cuenta y pagador sigue siendo declaración revisada, no verificación externa.
