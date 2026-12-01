# MIS FINANZAS-IA — instrucciones de desarrollo

Lee `docs/CODEX-CONTINUIDAD.md`, `docs/REQUISITOS.md`, `docs/PLAN.md`, `docs/DECISIONES.md` y los últimos avances antes de cambiar código. GitHub es la fuente principal; registra problemas, soluciones, límites, pruebas y pendientes. No repitas incrementos ya validados ni afirmes haber leído chats o fuentes que no están disponibles.

## Reglas del titular

- Español, respuestas breves y concretas. Problemas por orden; cuando el titular deba actuar, pide una sola acción por vez. Preguntas con opciones cuando sea posible.
- Costo operativo objetivo USD 0: sin tarjeta, pruebas gratuitas temporales, APIs de pago o cargos automáticos. Prioriza software libre/local, portabilidad y dependencias existentes. No confundir los costos del agente de desarrollo con los del software.
- Operación local/offline cuando sea viable; documenta qué necesita Internet. No imponer servicios externos para funciones críticas.
- Desarrolla el software con pruebas ficticias. Los estados del titular son muestras de formato; no conviertas este trabajo en contabilidad personal ni esperes estados faltantes para programar.
- Repositorio público: no publiques PDF/capturas reales, saldos, datos fiscales/bancarios, contraseñas, claves, inventarios privados o nombres de archivos fuente. No abras/importes el Excel del titular: contiene información privada y no es fuente de movimientos en esta fase.

## Semántica obligatoria

- Importes Decimal y cadenas exactas; no float para cantidades financieras. Desconocido no es cero. Cada cifra necesita evidencia; no crear ajustes para cuadrar.
- Fechas internas de los documentos, manteniendo operación/liquidación/registro y zona horaria cuando corresponda. No cambiar fechas por el nombre del archivo o por fines de semana.
- Traspaso propio: reducción en origen y aportación en destino; neutral respecto a capital externo global. Cashback es aportación con procedencia. No inferir reinversión ni duplicar el interés reinvertido.
- Retención de ISR no equivale automáticamente a ISR definitivo. Tasas y condiciones históricas no se sustituyen por las actuales. Fiscalidad anual exige fuentes oficiales por ejercicio y sigue siendo otro incremento.
- Categorías e instituciones separadas, dos vistas documentales por institución; resumen separado. Estilo GitHub oscuro y validación visual real.
- Fintual MXN y Fintual USD son Fintual. Alpaca es exclusivamente perfil/custodio técnico; no crear institución independiente.
- Cripto: plataformas/cuentas/activos/redes separados. Una orden puede tener varios fills; otra foto no es otra ejecución. PnL de futuros y resúmenes de bots no son automáticamente efectivo/ingreso spot ni saldos completos.

## Validación y entrega

- Mantén originales, planes confirmados y auditoría. Importación atómica, idempotencia, hash/versión y reapertura.
- Ejecuta `python -m unittest discover -v` con los extras existentes (`requirements-pdf.txt`, `requirements-image.txt` y Tesseract). Comprueba JavaScript y los flujos Chrome que afecte el cambio. No simules pruebas aprobadas o validación visual.
- Manual por incremento y evidencia de las comprobaciones en GitHub. Declara límites reales sin presentar funciones parciales como contabilidad completa.
- Los borradores de `docs/borradores/` son evidencia de trabajo incompleto. No aplicarlos ni fusionarlos como si estuvieran validados; primero completa implementación, controles y pruebas en una rama de trabajo.
