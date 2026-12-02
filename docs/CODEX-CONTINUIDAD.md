# Continuidad local en Codex — 2026-12-02

Repositorio: https://github.com/D3ckardCain/MIS-FINANZAS-IA

## Punto validado

Base de código/documentación: `d6e71c379a4359f44be03327862ca577a919b696` en `main`, donde se integró PR #3. Trabajo actual: rama `codex-crypto-transfer-tranches`, descendiente de esa base; cambios locales aún no publicados al iniciar este incremento.

- App local Python/SQLite, bandeja PDF/imagen, OCR local y evidencia original.
- Integración de efectivo de instituciones, con reglas y límites en `docs/PLAN.md` y manuales específicos. Nu admite agregado o Cajitas individuales acreditadas. Fintual mantiene sus portafolios MXN/USD separados.
- Evolución por cuenta/período, cobertura y diferencias; conciliación revisada de traspasos bancarios completos del mismo importe/unidad, con auditoría y sin capital externo adicional.
- Registro cripto BingX/Pionex: spot/pagos con variaciones nativas; futuros/bots como observaciones. Deduplicación por fill/pago/instante, comisiones desconocidas preservadas. No certifica saldos, costos fiscales o posiciones completas.
- Los tres flujos Chrome (Nu, traspasos y cripto) se validaron. Pruebas y capturas exclusivamente ficticias. No se han importado movimientos personales.

## Tarea actual y alcance de esta rama

Implementar traspasos propios por tramos con selección expresa de todas las patas: uno-a-varios o varios-a-uno, propiedad confirmada, activo/red/base compartidos, igualdad Decimal exacta, TXID/fecha/evidencia/fee por pata, confirmación atómica versionada, reintento idempotente y bloqueo de reuso. Implementación y validación local completas: 729 pruebas totales (41 cripto/libro/API), Chrome escritorio/móvil y comprobaciones estáticas aprobadas. La rama está publicada como PR #4; queda esperar Actions para el SHA final y revisión antes de integrar.

El archivo `borradores/cripto-traspasos-wallets-incompleto.patch` se conserva como evidencia histórica sin aplicar literalmente: el diseño funcional se implementó en el módulo existente y con el catálogo actual. La descripción/criterios del borrador quedan supersedidos por `docs/DECISIONES.md` D033/D034 y `docs/REGISTRO-CRIPTO.md`; no reutilizar sus referencias a un módulo ausente.

## Trabajo en el PC

Esta documentación no concede acceso al PC. El titular debe abrir Codex en la aplicación de escritorio, seleccionar **Este equipo / This computer** y autorizar la carpeta local del proyecto. La sesión que preparó esta entrega tenía un entorno remoto; no se ha conectado ni modificado el Windows del titular.

La carpeta local debe corresponder a este repositorio y a su estado real; inspeccionar rama y cambios antes de actualizar. No tocar OPENMONTAGE-IA, GeeLark-IA u otros proyectos del PC. No sobrescribir trabajo local ni subir documentos financieros al repositorio público.

Arranque de la app: `python -m finanzas.app` o `iniciar.bat`. `.venv` local, Tesseract 5.5.5/Leptonica 1.87.0 y modelos `eng`/`spa` se configuran según `docs/ENTORNO-TESSERACT-WINDOWS.md`; no modificar Python global. Extras PDF/imagen y `tzdata` están documentados. Suite completa: **729 aprobadas**; módulo cripto/API: **41 aprobadas**, incluye HTTP con OCR real. Chrome cripto con selector y confirmación de tramos aprobado en escritorio/móvil; `py_compile`, `node --check`, `git diff --check` aprobados. PR #3 está integrado en `main` como `d6e71c3`; TXID EVM `0x` preserva la fuente y normaliza solo al conciliar. El review encontró carrera por respuesta antigua de `group-plan`: corregida con versiones/snapshot de patas y propiedad; respuesta descartada y confirmación revalidada. Chrome prueba A+B→A+C con respuesta HTTP retenida. Actions aprobó las correcciones en runs 46829819635 y 46831576673. Hallazgo respondido y resuelto en PR #4, aún abierto; issue #2 también sigue abierto.

Limitaciones de tramos: sin TXID, propiedad no confirmada, base/comisión sin resolver, diferencias no explicadas, redes/activos distintos, puentes y conversiones siguen pendientes; no hay consulta blockchain ni prueba independiente de propiedad. Próximo caso después de este incremento: modelar evidencia suficiente para traspasos por puentes/conversiones y diferencias neto/bruto, como trabajo separado. No instalar servicios de pago ni claves de API; no detener servicios ajenos del PC. Issue #2 queda abierto.

## Registro de este incremento — 2026-12-02

- Rama `codex-crypto-transfer-tranches`, creada desde `main` en `d6e71c3`. Implementación local: selector explícito one-to-many/many-to-one, plan/hash, propiedad por declaración, validación de activo/red/base, suma Decimal exacta, patas indivisibles, idempotencia, rollback, bloqueo de reuso y neutralidad de principal manteniendo fees.
- Validación final local: 729 pruebas completas, de las cuales 41 son cripto libro/API; Chrome cripto escritorio/móvil con tramo one-to-many aprobado; `py_compile`, `node --check` y `git diff --check` aprobados. Los 720 de `main` eran el hito anterior; este incremento añade nueve métodos de prueba.
- Pendiente publicar commit/PR y obtener Actions para SHA final. GitHub issue #2 debe actualizarse con SHA, PR y límites; no cerrar ni fusionar.
