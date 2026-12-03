# Continuidad MIS FINANZAS-IA — 2026-12-02

Repositorio: https://github.com/D3ckardCain/MIS-FINANZAS-IA

## Actualización — 2026-12-03 — cobertura por institución/producto integrada

- PR #18 se integró con squash. Commit de integración remoto: `922a0c3c92fde9f61c375f240d5be5d6527bbb52`; su HEAD era `b0cec6d0281ef1c5338c13f6d4672de6d36142ec`.
- Actions run #154 aprobado para ese HEAD exacto: 796/796 pruebas, `node --check` y Chrome escritorio/móvil; revisión Codex del mismo SHA sin problemas importantes. Cuatro hilos resueltos.
- La cobertura agrupa períodos confirmados y evidencia por institución/producto. Compara etiquetas canónicas, carriles/componentes con evidencia y productos individualmente; mantiene pendientes la cuenta operativa o productos aún no confirmados. No se basa en que ambos lectores se ejecuten. Sin original OCR/contenido expuesto en metadatos del resumen.
- Issue #2 continúa abierto para depósitos, retiros y conciliación cripto; PR #18 no resuelve ese alcance.
- El checkout local no pudo actualizarse: desde `C:\Users\sando\source\repos\MIS-FINANZAS-IA`, `git pull --ff-only` devolvió exactamente `error: cannot open '.git/FETCH_HEAD': Permission denied`. No se cambiaron ACL. `main` local permanece en `45a1596d167d7b4aaaf3196314660c0892597a02`; copias aisladas/recuperación se conservan. Paso único pendiente para PowerShell: `git pull --ff-only origin main` desde la carpeta del repositorio. No desarrollar sobre esta base hasta confirmar el avance local.

## Estado verificado

- `main` local permanece limpio en `fb0c468ebcee46714d82358c4bbc022d7e37a2df`, sincronizado con `origin/main` al inicio del incremento. Las ramas de respaldo `respaldo-main-1e57897` y `codex/recovery-checkout-20261202` se conservan.
- `iniciar.bat` con `LOCALAPPDATA` y `APPDATA` aislados respondió HTTP 200 en `127.0.0.1:8766` y presentó el título MIS FINANZAS-IA. El proceso PowerShell de prueba terminó y restauró su entorno; la limpieza del proceso por CIM estuvo restringida, y se confirmó después que el puerto no tenía listener y que el sandbox fue eliminado.
- Issue #2 sigue abierto. PR #4 está integrado; los incrementos de fees cripto en activo distinto y otros casos quedan registrados en el historial de GitHub/docs.

## Incremento en curso: Fondeadora Bóveda/Apartados

- Base exacta: `fb0c468ebcee46714d82358c4bbc022d7e37a2df`. Rama remota: `codex/fondeadora-vault-apartados`. Git local impidió crear la ref por `Permission denied` en `.git/refs/heads`; no se modificaron permisos. El trabajo se desarrolla en una copia aislada del proyecto dentro de esta carpeta y no modifica el checkout `main`.
- El repositorio solo contiene fixtures sintéticos de Fondeadora operativa/reporte; no se encontraron muestras completas de Bóveda ni se consultaron documentos personales. La ayuda oficial consultada no ofrece plantilla descargable de estado de inversión.
- La revisión manual PDF/imagen exige producto, referencia, período, MXN, apertura/cierre, totales de rendimiento bruto e ISR y filas monetarias con cita literal/localizador verificado contra el original/OCR local, declaración de titularidad y revisión completa. Decimal exacto; capital con origen desconocido; rendimiento e ISR separados solo con evidencia explícita. Faltantes, conflictos, comisiones, penalizaciones, conversiones y transferencias no explicadas permanecen pendientes.
- Revisión Codex sobre el primer HEAD `725e3cca68dfe6eb058921a6db0155b3db7613dc`: P1 monedas mixtas no bloqueadas; P2 citas/revisión fuera del plan hash/auditoría; P2 débitos negativos impresos no admitidos. Corregidos localmente con pruebas para los tres hallazgos, incluidos signos contradictorios.
- Validación local tras correcciones: suite completa **776/776** en 203.8 s; Fondeadora/conciliación **44/44**; Chrome de escritorio/móvil, `node --check` y OCR/Tesseract real **aprobados**. Solo fixtures ficticios.
- La siguiente revisión Codex del HEAD `8df3a8c6433f4b67d08fe856d471699190b315b9` añadió identidad estable de cartera, quitar filas equivocadas y límite JSON de 8 KiB insuficiente. Corregido localmente con normalización de etiqueta derivada de la fuente, invalidación del plan y límite 2 MiB solo en plan/confirmación. Suite completa **778/778 en 218.8 s**; Fondeadora/conciliación **46/46**, Chrome real y JS aprobados.
- PR #15 sigue abierto. Publicar el nuevo HEAD, esperar Actions y revisión para su SHA exacto y registrar resultados finales en issue #2. No integrar el PR en este incremento.

### Hallazgos nuevos de PR #15 — 2026-12-03

- Se exige que la cita de rendimiento bruto e ISR identifique un total/agregado publicado; una fila individual ya no acredita el total. La regresión sintética omite un rendimiento de 5 y un retiro de 5: aunque ambos se compensan y el cierre queda en 104, el plan sigue pendiente. También se prueba cita individual de ISR.
- Idempotencia Fondeadora ahora separa producto/período: cada confirmación se agrega al lote auditable del original, con sus citas, plan hash y período. Se puede confirmar Bóveda y luego Apartado desde un solo PDF; reintentos de cada producto no duplican y no consumen el pendiente. Un fallo del segundo lote revierte solo ese intento.
- Validación local tras cambios: Fondeadora **20/20**; suite completa **781/781 en 106.1 s** con Tesseract 5.5.5 local; Chrome real desktop/móvil confirmó Bóveda + Apartado desde el mismo original; `node --check` y JS aprobados. Solo datos sintéticos.
- Pendiente publicar el SHA corregido, obtener Actions y revisión en ese SHA y actualizar/responder hilos e issue #2. PR #15 sin fusionar; issue #2 abierto.

## Entorno y reglas

Python 3.11.9 y Tesseract local 5.5.5/Leptonica 1.87.0 con idiomas `eng`/`spa`, en `.venv`; procedimiento reproducible en `docs/ENTORNO-TESSERACT-WINDOWS.md`. No cambiar Python global ni desactivar verificación TLS. Costo operativo objetivo USD 0; servicio local/offline. No importar el Excel personal ni publicar documentos, saldos, capturas reales o datos financieros. No tocar otros proyectos ni usar `git reset --hard`/`git clean`.

## Continuidad actual — 2026-12-03 — cobertura por institución/producto

- `origin/main` verificado en `45a1596d167d7b4aaaf3196314660c0892597a02`; el commit de integración `2f801187b32ec5b0ca2f82e4df1d77e296040bf1` es antecesor y no es la punta actual.
- La rama remota `codex/institution-coverage-summary` se creó exactamente desde `45a1596d167d7b4aaaf3196314660c0892597a02`. No se creó rama local: Git bloqueó la escritura de `.git/refs/heads` (`Permission denied`). Los cambios están en `_codex-institution-coverage-summary/`; el checkout principal y las copias `_codex-institutional-batch-upload/` y `_codex-fondeadora-vault-apartados/` se preservan.
- Incremento: en Libro financiero, agrupar cuentas/productos confirmados por categoría e institución; huecos solo entre períodos de la misma cuenta; abrir evidencia por período. Se separan documentos sin cierre confirmado y productos Fondeadora pendientes desde un original ya usado. Revisión documental no significa importación financiera. Sin importes en esta vista.
- Verificación local: `python -m unittest discover -v` **794/794** en `.venv` con Tesseract local; `node --check` de `app.js`, `crypto.js` y smoke; Chrome local sintético pasó escritorio y móvil, incluida apertura de evidencia y separación de Apartado pendiente.
- Diff del PR #18: 11 archivos de esta vista/manual, sin .venv, binarios, bases o evidencia personal. Los finales de línea se normalizaron a LF; Actions y revisión deben aprobar el HEAD vigente del PR. Issue #2 queda abierto y se actualizará con el SHA final y sus resultados.
- Limitación: el panel representa únicamente períodos importados y confirmados; no prueba que la historia esté completa, no infiere estados faltantes en los límites, y no valúa activos ni calcula rentabilidad. Issue #2 sigue abierto.
