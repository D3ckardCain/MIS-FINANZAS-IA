# Continuidad MIS FINANZAS-IA — 2026-12-03

Repositorio: https://github.com/D3ckardCain/MIS-FINANZAS-IA

## Estado local y remoto

- El checkout local y las refs locales `main`/`origin/main` permanecen limpios en `040f5ffefa0980293f9a6a4387d70eecbde2284c`. GitHub `main` avanzó a `38324b9674a66f6b97e50c78cf7fa4fd3b0979ed` al integrar PR #19. Sigue pendiente sincronizar el checkout; las escrituras Git locales han fallado por permisos en `.git`. Se conservan las copias `_codex-institution-coverage-summary/`, `_codex-institutional-batch-upload/` y `._codex-fondeadora-vault-apartados/`.
- PR #18 quedó integrado con squash en `922a0c3c92fde9f61c375f240d5be5d6527bbb52`. Actions #154 aprobó su HEAD exacto `b0cec6d0281ef1c5338c13f6d4672de6d36142ec` con 796 pruebas y Chrome escritorio/móvil; revisión Codex sin problemas importantes. Actions #157 verificó después el commit documental `040f5ffefa0980293f9a6a4387d70eecbde2284c` con 796 pruebas y Chrome escritorio/móvil.
- Issue #2 sigue abierto. Parejas y tramos cripto básicos, TXID EVM con/sin `0x`, revisión de patas obsoletas, fees en otro activo y pagadores externos tienen decisiones/pruebas integradas; puentes, conversiones y casos no explicados continúan pendientes.
- PR #19 integró el inventario reconciliado en `38324b9674a66f6b97e50c78cf7fa4fd3b0979ed`. Su HEAD exacto `9c8f68ee6097137d8c7ba37e36491b8d9a16803a` obtuvo Actions #158 exitoso (suite, JavaScript y Chrome) y revisión Codex sin hallazgos ni hilos pendientes. PR #16 (`aaa4593f7a0d7f168a595a06aa96726f4ec23438`) se cerró como sustituido: partía de `2f801187b32ec5b0ca2f82e4df1d77e296040bf1` y tenía conflictos contra main. Sus notas válidas de Hey/Nu se reconciliaron en el mapeo.
- La sesión no puede crear refs locales: `git switch -c codex/institutional-coverage-inventory` devolvió `fatal: cannot lock ref 'refs/heads/codex/institutional-coverage-inventory': Unable to create 'C:/Users/sando/source/repos/MIS-FINANZAS-IA/.git/refs/heads/codex/institutional-coverage-inventory.lock': Permission denied`. No se cambiaron ACL. El checkout principal queda en main; la rama de trabajo se creó en GitHub desde SHA `040f5ffefa0980293f9a6a4387d70eecbde2284c`.

## Inventario institucional revisado

`docs/MAPEO-PENDIENTE.md` cruza `PROFILES`, `FinancialBook._plan`, adaptadores de importación y suites correspondientes. Corrige los estados de Hey y Nu que PR #16 tenía identificados, agrega YoTePresto omitido y distingue el ledger cripto del libro institucional. Las pruebas citadas son sintéticas y no certifican todos los documentos reales.

Alpaca permanece como perfil técnico de Fintual USD, no como institución independiente. Las diferencias, cuentas o productos no acreditados siguen pendientes; no se usan documentos personales.

## Entorno y reglas

Python 3.11.9; Tesseract local 5.5.5/Leptonica 1.87.0, idiomas `eng`/`spa` dentro de `.venv`. Procedimiento reproducible en `docs/ENTORNO-TESSERACT-WINDOWS.md`. Objetivo de costo USD 0, persistencia local/offline. No importar el Excel personal, publicar originales/saldos ni modificar otros proyectos. Importes Decimal, desconocido distinto de cero; no crear ajustes para cuadrar.

## Siguiente incremento

Después de integrar este inventario documental, tomar un solo faltante institucional respaldado por el adaptador y sus fixtures. BanCoppel ofrece el primer candidato claro: revisión de identidad económica y enlaces de transferencia sobre el lector ya integrado. Mantener los casos cripto excepcionales pendientes hasta avanzar la cobertura institucional.
