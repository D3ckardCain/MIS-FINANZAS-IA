# Continuidad MIS FINANZAS-IA — 2026-12-05

## Estado vigente

- GitHub `main` y el checkout principal quedaron sincronizados mediante fast-forward en `359fda9facaf51fdbf35b1a2546c13619fbe2f8e`. El estado reportado fue limpio para archivos rastreados; se conservaron las copias locales no rastreadas.
- PR #65 de Hey imagen quedó integrado en ese commit después de Actions aprobado y revisión del HEAD exacto. DiDi imagen también quedó integrada. Los issues #59 y #61 siguen abiertos por formatos y evidencia fuera de cobertura; el issue cripto abierto es #24.
- El incremento actual es BanCoppel desde imagen, issue #66, rama remota `codex/bancoppel-image-import-20261205`, creada desde el SHA sincronizado. La creación de rama local falló por denegación de escritura en Git; no se modificaron permisos. El trabajo está en una copia de desarrollo aislada y el checkout principal permanece intacto.

## Implementación y límites

- El estado completo del diseño admitido usa OCR local. El plan compara identidad, CLABE, moneda, período, detalle y totales; conserva hash y evidencia por movimiento y resumen; exige confianza OCR mínima 85, confirmación atómica e idempotencia.
- Fotos parciales o multipágina, otros diseños, OCR débil, identidad incompleta, retenciones sin desglose, movimientos no reconocidos y diferencias permanecen pendientes. Los traspasos no se enlazan por fecha o importe y el principal no se considera capital externo sin evidencia.
- No se usaron documentos personales ni se publicaron datos financieros. El procesamiento es local y no requiere servicios de pago.

## Validación del incremento

- Suite completa: 872/872 pruebas aprobadas en la copia aislada.
- Pruebas BanCoppel relacionadas: 38/38; OCR real con Tesseract 5.5.5 y modelos `eng`/`spa`.
- JavaScript validado. Chrome headless verificó imagen, original, evidencia, confirmación, persistencia, cobertura por períodos y conciliación manual en escritorio y móvil.
- Actions y revisión automática del PR para el SHA final están pendientes.
- Para Tesseract Windows, el proceso necesita las bibliotecas MSYS2 en `PATH` junto con el binario local y `TESSDATA_PREFIX` apuntando a los modelos instalados. Sin esas bibliotecas, Tesseract finaliza con código `-1073741515`.

## Siguiente acción

Completar la validación remota del PR #66 para su HEAD exacto. Resolver hallazgos, registrar estado y límites; integrar solo después de Actions aprobado y revisión sin pendientes. Mantener abierto el issue #24 para conversiones, puentes y diferencias cripto sin evidencia compatible.

El historial de decisiones y entregas anteriores permanece en el historial de Git.