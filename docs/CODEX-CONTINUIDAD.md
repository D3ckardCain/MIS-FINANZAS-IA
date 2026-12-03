# Continuidad MIS FINANZAS-IA — 2026-12-02

Repositorio: https://github.com/D3ckardCain/MIS-FINANZAS-IA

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

## Entorno y reglas

Python 3.11.9 y Tesseract local 5.5.5/Leptonica 1.87.0 con idiomas `eng`/`spa`, en `.venv`; procedimiento reproducible en `docs/ENTORNO-TESSERACT-WINDOWS.md`. No cambiar Python global ni desactivar verificación TLS. Costo operativo objetivo USD 0; servicio local/offline. No importar el Excel personal ni publicar documentos, saldos, capturas reales o datos financieros. No tocar otros proyectos ni usar `git reset --hard`/`git clean`.
