# Continuidad local en Codex — 2026-12-01

Repositorio: https://github.com/D3ckardCain/MIS-FINANZAS-IA

## Punto validado

Base de código/documentación al preparar esta entrega: `49d821ec35ef9d5355f02ac798997adaa4727820` en main. La última validación de código es `302c149cd3d4fcf5371d4591c6dfc29664a08334`: [707 pruebas sin omisiones y Chrome aprobado](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42381269241). La cifra es un resultado histórico verificable, no una nueva ejecución de diciembre.

- App local Python/SQLite, bandeja PDF/imagen, OCR local y evidencia original.
- Integración de efectivo de instituciones, con reglas y límites en `docs/PLAN.md` y manuales específicos. Nu admite agregado o Cajitas individuales acreditadas. Fintual mantiene sus portafolios MXN/USD separados.
- Evolución por cuenta/período, cobertura y diferencias; conciliación revisada de traspasos bancarios completos del mismo importe/unidad, con auditoría y sin capital externo adicional.
- Registro cripto BingX/Pionex: spot/pagos con variaciones nativas; futuros/bots como observaciones. Deduplicación por fill/pago/instante, comisiones desconocidas preservadas. No certifica saldos, costos fiscales o posiciones completas.
- Los tres flujos Chrome (Nu, traspasos y cripto) se validaron. Pruebas y capturas exclusivamente ficticias. No se han importado movimientos personales.

## Siguiente tarea concreta

Completar depósitos/retiros cripto y conciliación de traspasos propios entre exchanges, subcuentas y wallets, separando principal y comisión. El trabajo se interrumpió para trasladar la ejecución al PC del titular.

Se conserva el diff de cuatro archivos en `borradores/cripto-traspasos-wallets-incompleto.patch`. NO está aplicado al código de main ni validado. Incluye un primer diseño de tipos deposit/withdrawal, red/TXID y wallet manual. Todavía faltan `crypto_transfers.py`, API, interfaz, nuevas pruebas y ajustes de catálogo. Aplicarlo directamente dejaría referencias a un módulo inexistente y rompería consultas. Leer y reutilizar solo lo que corresponda al diseño final.

### Criterios de aceptación

1. Depósito/retiro con captura revisada, operación local identificada, cuenta, activo, red, fecha con desplazamiento y estado completado. TXID conserva su caso; no identifica por sí solo todos los eventos de una transacción.
2. Principal enviado/recibido y comisión separados, con semántica explícita de bruto/neto. Comisión ausente no es cero; no deducir redes, activos, propietarios o comisiones por diferencia de saldos.
3. Capturas de wallet identificadas expresamente por el usuario, sin reclasificar una captura reconocida de otra institución ni inventar datos de la wallet. El borrador no es un conector blockchain ni una API de retiros.
4. Proponer pares compatibles; exigir acreditación de propiedad de ambas cuentas. Una pareja completa, mismo activo/red y principal exacto, con TXID compatible. No mezclar redes/puentes, eventos múltiples o tramos sin un modelo explícito. Traslados internos sin TXID necesitan reglas/evidencia propias.
5. Registrar ambas patas reales, neutralizar solo el principal en la clasificación global y conservar comisiones y dos fechas. Si falta la contraparte, mantener pendiente. No crear otra operación al enlazar.
6. Acta y confirmación atómicas, planes ligados al estado/versiones, reintentos, varias fotos, conflictos y reapertura. Una pata no se reutiliza ni se borra la auditoría.
7. UI profesional con evidencia, estados pendientes/confirmados y comprobación en escritorio/móvil. Mantener los flujos Nu/traspasos/cripto existentes.
8. Pruebas ficticias de identidad, red, unidades, comisión/desconocido, pares ambiguos, contraparte ausente, conflictos, rollback y repetición. Manual, decisión y avances actualizados. Nada de mover fondos reales.

## Trabajo en el PC

Esta documentación no concede acceso al PC. El titular debe abrir Codex en la aplicación de escritorio, seleccionar **Este equipo / This computer** y autorizar la carpeta local del proyecto. La sesión que preparó esta entrega tenía un entorno remoto; no se ha conectado ni modificado el Windows del titular.

La carpeta local debe corresponder a este repositorio y a su estado real; inspeccionar rama y cambios antes de actualizar. No tocar OPENMONTAGE-IA, GeeLark-IA u otros proyectos del PC. No sobrescribir trabajo local ni subir documentos financieros al repositorio público.

Arranque de la app: `python -m finanzas.app` o `iniciar.bat`. En esta rama, `iniciar.bat` usa `.venv` si existe y habilita Tesseract local si está en `.venv\tesseract`; instalación reproducible en `docs/ENTORNO-TESSERACT-WINDOWS.md`. Extras en `requirements-pdf.txt` y `requirements-image.txt`. Suite local completa: 720 aprobadas con Tesseract 5.5.5, Leptonica 1.87.0, `eng`/`spa` y `tzdata` en el venv (sin modificar Python global). Flujos de navegador Nu/traspasos/cripto aprobados en escritorio y móvil. PR #3 abierto; Actions aprobó el SHA `1260d0683e001bd31c1845ee67c8792fe8c3b665`. Hallazgo actual del PR: admitir `0x` solo en redes EVM expresamente reconocidas, preservar la cadena fuente y normalizar prefijo/case solo para comparación de conciliación; el commit de corrección requiere su propia ejecución de Actions. Issue #2 continúa abierto y sin fusionar. Pruebas de navegador: scripts `tests/browser_*_smoke.js`, con Node/WebSocket nativo y Chrome; variable `FINANZAS_TEST_PYTHON` si se usa un venv.

El objetivo siguiente es implementar y validar el flujo anterior en una rama. No instalar servicios de pago ni claves de API para conseguirlo; no detener servicios ajenos del PC. Guiar al titular una acción por vez cuando sea imprescindible su intervención.
