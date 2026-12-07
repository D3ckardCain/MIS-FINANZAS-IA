## 2026-12-06 — Plata integrada: movimientos vacíos explícitos y conceptos sin clasificar

- PR #84 integrado como `06105a4b80d1d3d8ce1f8b9185fa5c8d2b468e6a`; Actions #422 aprobó la suite completa y Chrome/JavaScript para el HEAD `ede832b5dc35157a5c4a70028fcff81b79cd34fd`. Codex Review: sin hallazgos, sin hilos abiertos.
- Una sección ausente solo pasa si todos los flujos publicados son cero, apertura=cierre y el agregado concilia. Conceptos sin clasificación conservan signo, fecha y evidencia como origen `pendiente`; no se suman al capital externo. Operación previa con cargo dentro se conserva y advierte.
- Plata focalizado 72/72; Chrome escritorio/móvil aprobado. Suite local 914 con dos fallos OCR de Hey por Tesseract 5.4.0; Actions remoto completo aprobó. No se alteraron umbrales.
- Issue #70 permanece abierto para formatos y evidencias sin soporte, diferencias y cargos fuera del período. Checkout divergente preservado, sin datos personales publicados.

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

## 2026-12-06 — TIFF multipágina de Plata integrado

- PR #76 se integró en `main` como `7372c3b2ec5dab2d62ebe834dbe513d9ba336e2c`; HEAD revisado `4931a5a316868b2cf4c1756c8546159422942a1b). Actions #369, intento 2, aprobó 898 pruebas, JavaScript y todos los flujos Chrome; el humo de Plata confirmó escritorio/móvil y PNG navegador por página. Codex Review del HEAD exacto sin hallazgos; ambos hilos resueltos.
- Procesa hasta 20 cuadros TIFF de un mismo original, conserva hash y citas de página/línea, limita a 30M píxeles por página/60M total/45 s OCR total y requiere texto verificable en todas las páginas. El original TIFF se mantiene descargable y el plan ofrece PNG para cada página.
- TIFF multipágina de otras instituciones, imágenes separadas, páginas mudas/parciales y layouts incompletos o no conciliados siguen pendientes. Issue #70 permanece abierto.
- El checkout local divergente y sus recuperaciones quedaron intactos; no se sincronizó ni se usaron documentos personales.

## 2026-12-03 — Verificación visual de tasas históricas

## 2026-12-06 — Tasa Plata informativa sin bloquear movimientos conciliados

- Separa la tasa bruta de los movimientos monetarios: ausencia o contradicción queda como desconocida, con aviso y sin estimación; no detiene una importación cuyo saldo, filas, rendimiento bruto publicado, retención, evidencia y agregado concilian exactamente.
- Mantiene bloqueantes el rendimiento bruto ausente/ambiguo, conflictos monetarios entre resúmenes, líneas sin mapeo, OCR bajo umbral, falta de evidencia monetaria y diferencias. El comportamiento aplica a PDF e imagen; los originales y evidencias OCR se preservan.
- Añade regresiones para tasas repetidas iguales/distintas, resúmenes repetidos con diferencia solo de tasa, rendimiento bruto faltante, confirmación HTTP y OCR, además de aceptación Chrome móvil/escritorio.
- Base de trabajo publicada por API desde `main` `d325740322180a4614b50d6b7896fb086e9332d7`, sin tocar el worktree sucio. Validación local y Actions del SHA final pendientes.


- PR #22 está integrado en GitHub `main` como `f77ff8fc775e7c52aae1740007c9598c0d10eb3c`; Actions #166 y revisión Codex aprobaron el HEAD exacto `627693d1100113dc61a542ab3ac101c766cf6eb4` sin hallazgos. El checkout local permanece en `867533a5cc7959da86119884c7c11fde3cc4d47c`; no se desarrolló sobre esas refs desactualizadas.
- Se añade un smoke de Chrome para la ficha SuperTasas fechada: 12 condiciones, segmentos persona física/moral, vigencia abril de 2026, páginas oficiales 15/16 y ajuste escritorio/móvil sin desbordamiento. El fixture usa una base temporal vacía; ninguna cuenta queda asociada a la tasa.
- Verificación local: `python -m unittest discover -v` **805/805** con Python 3.11.9 del `.venv`, Tesseract 5.5.5/Leptonica 1.87.0 e idiomas `eng`/`spa`; `tests.test_rate_conditions` **7/7**; Chrome smoke escritorio/móvil aprobado; `node --check` y `py_compile` aprobados. PATH, `TESSDATA_PREFIX` y `FINANZAS_TEST_PYTHON` se establecieron solo durante las pruebas y se restauraron.
- Límites: solo se valida la presentación de las condiciones oficiales ya guardadas; no se descargan fuentes, recalculan tasas, proyecta rendimiento ni automatiza elegibilidad. Otras vigencias/productos siguen pendientes de fuente oficial fechada. No se publicaron documentos ni capturas personales.
- Issue #2 permanece abierto; este incremento de tasas no agrega ni resuelve casos cripto.

## 2026-12-03 — Aceptación de traspasos manuales DiDi

- Base verificada: `main` local y `origin/main` `867533a5cc7959da86119884c7c11fde3cc4d47c`, sincronizados. Copias de recuperación preservadas. Crear rama local falló con `git switch -c codex/didi-transfer-acceptance` → `fatal: cannot lock ref 'refs/heads/codex/didi-transfer-acceptance': Unable to create 'C:/Users/sando/source/repos/MIS-FINANZAS-IA/.git/refs/heads/codex/didi-transfer-acceptance.lock': Permission denied`; no se cambiaron permisos. Rama remota creada por API desde la base verificada; trabajo en copia aislada de archivos rastreados.
- El conciliador genérico ya cubría movimientos DiDi por descripción/reference y evidencia, pero no tenía prueba de aceptación institucional ni lo reflejaba el mapeo. Se añade caso sintético retiro DiDi → abono Openbank con selección y propiedad explícitas, mismo importe/moneda, hash/evidencia persistidos, principal neutral, rollback cubierto en la suite genérica, reapertura e idempotencia.
- Smoke de Chrome real para DiDi pasa en escritorio/móvil. En el smoke compartido siguen disponibles ambas variantes, DiDi y BanCoppel. La suite afectada `tests.test_book_didi`: 14/14. Validación integral pendiente antes de PR.
- No hay cambios de producción: no se automatizan asociaciones. Pendientes: layouts de referencias no reconocidos, pagos DiDi con ISR no desglosado, tasas/escalones sin vigencia contractual demostrable y toda discrepancia/comisión/conversión. Issue #2 sigue abierto.

## 2026-12-03 — Identidad económica y traspasos BanCoppel

- Base exacta: GitHub/local `main` `ba755dca88aa64dcfdc08ff427f63484c7fc3cd6`, árbol rastreado limpio. `git switch -c codex/bancoppel-economic-identity` falló creando `.git/refs/heads/codex/bancoppel-economic-identity.lock` con `Permission denied`; no se cambiaron permisos. La rama se creó por API desde ese SHA y el código se trabajó en copia aislada generada solo de archivos rastreados; no se copiaron `.venv`, bases ni datos privados.
- El lector exige número de cuenta y CLABE completa de 18 dígitos. Para preservar la identidad histórica, el ID del ledger sigue usando el número de cuenta; una huella separada de CLABE se persiste en el plan. Lotes anteriores sin esa huella se comparan con su original local preservado antes de extender períodos. Identidades incompletas o contradictorias quedan pendientes.
- Referencias `Referencia:`/`Folio:` explícitas y únicas de filas SPEI se conservan. El plan de traspaso liga descripción, referencia y evidencia de ambas patas; modificar una referencia invalida el hash previo. La UI muestra referencias de origen/destino y permite reabrir cada evidencia. La selección sigue manual; coincidencia de fecha, importe o referencia nunca confirma sola.
- Pruebas afectadas: **46/46**. Suite completa: **804/804 en 81.127 s**, extras PDF/imagen y Tesseract local. `node --check` para aplicación/smoke y Chrome headless real desktop/móvil: flujo BanCoppel↔Openbank, revisión de evidencia, confirmación, evolución y ausencia de overflow aprobados; capturas sintéticas inspeccionadas.
- Límites: layouts no conocidos, CLABE/cuenta incompletas o contradictorias y referencias ambiguas no se aceptan; conversión, comisiones incluidas y tramos no se infieren. El enlace requiere pareja completa de mismo importe/unidad, propiedad declarada y evidencia explícita de ambos lados. PR/Actions/revisión remotos pendientes; issue #2 permanece abierto.

## 2026-12-03 — Integración del inventario institucional (PR #19)

- PR #19 se fusionó con protección del HEAD `9c8f68ee6097137d8c7ba37e36491b8d9a16803a`; commit de integración `38324b9674a66f6b97e50c78cf7fa4fd3b0979ed`.
- Actions run #158 del HEAD exacto terminó en éxito: suite completa, JavaScript, Chrome escritorio/móvil y capturas Nu sintéticas. Revisión Codex del mismo SHA completada sin hallazgos ni hilos abiertos.
- PR #16 se cerró como sustituido. Issue #2 sigue abierto; el inventario no implementa flujos financieros. Siguiente candidato: identidad económica y enlaces manuales de transferencia BanCoppel, tras sincronizar el checkout.
- Checkout local/refs `main` y `origin/main`: `040f5ffefa0980293f9a6a4387d70eecbde2284c`, limpio y sin cambios rastreados. GitHub `main`: `38324b9674a66f6b97e50c78cf7fa4fd3b0979ed`. No se cambiaron permisos; copias y ramas de recuperación se conservan.

# Registro de avances

## 2026-12-03 — Inventario de cobertura institucional reconciliado

- Contrastados los perfiles de `finanzas/readers.py`, el despacho de `FinancialBook._plan`, adaptadores de confirmación y suites sintéticas. `docs/MAPEO-PENDIENTE.md` ahora cita el código/prueba por perfil, corrige Hey (revisión de reinversión ya implementada) y Nu (enlaces de Cuenta/Cajita ya implementados), e incorpora YoTePresto, antes omitido.
- Alpaca se registra como perfil técnico de Fintual USD. BingX/Pionex permanecen en su ledger separado; no se propone subir capturas reales ni validar datos personales.
- Continuidad sustituida por estado actual en main: PR #18 integrado; issue #2 abierto; PR #16 viejo queda marcado para sustitución porque su base es `2f801187` y tiene conflictos contra main.
- Rama remota `codex/institutional-coverage-inventory` parte de `040f5ffefa0980293f9a6a4387d70eecbde2284c`. Crear rama local falló con `git switch -c codex/institutional-coverage-inventory` → `Permission denied` al crear `.git/refs/heads/codex/institutional-coverage-inventory.lock`; no se cambiaron permisos.
- Cambio documental, sin suite local repetida. Actions se ejecutará al abrir el PR; límites y siguiente candidato documentados. No se leen/importan documentos personales.


## 2026-12-03 — Regresiones de cobertura de productos y componentes Fondeadora

- Se corrigió el fixture Chrome que comparaba Bóveda Metal con Bóveda y ahora se prueba que la Bóveda ya confirmada no aparezca como pendiente.
- Se detectó y corrigió la pérdida de pendientes cuando el mismo original Fondeadora también contiene cuenta operativa: la bandeja publica únicamente componentes aplicables; el panel contrasta carriles confirmados y productos confirmados y mantiene visibles los demás. Los componentes aplicables se derivan de encabezados explícitos del original y no de que el análisis haya ejecutado ambos lectores; si falta esa evidencia, la vista conserva «componentes sin identificar» como pendiente. Las líneas explícitas de producto Bóveda/Apartado también se cotejan aunque falte el encabezado de inversión, para no ocultar productos pendientes dentro de estados operativos.
- Regresión unitaria comprueba que /api/state no exponga el resultado documental/OCR al añadir metadatos de componentes. Smoke Chrome sintético espera Bóveda confirmada, Apartado y cuenta operativa pendientes. Docs de continuidad y panel actualizadas.
- Los fallos de runs previos se corrigieron en el HEAD final. Actions run #154 aprobó 796/796 pruebas, `node --check` y Chrome escritorio/móvil para `b0cec6d0281ef1c5338c13f6d4672de6d36142ec`; revisión Codex del mismo SHA sin problemas importantes y cuatro hilos resueltos.

## 2026-12-03 — Cobertura por institución/producto en el Libro financiero

- Base verificada: `origin/main` y rama remota `codex/institution-coverage-summary` en `45a1596d167d7b4aaaf3196314660c0892597a02`. La sesión no puede crear refs locales en `.git/refs/heads` (`Permission denied`); se trabaja en copia aislada, sin tocar el checkout principal ni las copias previas.
- El Libro agrupa cuentas/productos con períodos confirmados por categoría e institución. Muestra huecos solo entre períodos de la misma cuenta y da acceso a cada evidencia original. No expone importes en esta vista ni completa períodos fuera del intervalo observado.
- Archivos sin períodos confirmados y productos Fondeadora aún no importados desde un original se listan aparte; revisar un original no confirma su información financiera.
- Chrome headless real: escritorio y viewport móvil, período interno, documentos sin período, evidencia abrible y Apartado pendiente tras confirmar Bóveda desde un mismo original. `node --check` para aplicación y prueba: aprobado.
- `python -m unittest discover -v` con `.venv` local, extras PDF/imagen y Tesseract: **794/794**.
- PR #18 integrado con squash en `922a0c3c92fde9f61c375f240d5be5d6527bbb52`; issue #2 sigue abierto para el alcance cripto. Límites: cobertura documental confirmada, no completitud histórica ni valuación patrimonial. El fast-forward del checkout local falló con `git pull --ff-only` → `error: cannot open '.git/FETCH_HEAD': Permission denied`; no se cambiaron ACL. Main local permanece en `45a1596d167d7b4aaaf3196314660c0892597a02`; queda ejecutar `git pull --ff-only origin main` en PowerShell.

## 2026-11-03 — Primera base funcional

- Consolidado el alcance de inversiones, reglas de capital, reinversión, cashback, evidencia e ISR.
- Documentadas alternativas, límites y etapas; arquitectura inicial local sin dependencias de pago.
- Implementado núcleo en memoria con Decimal y movimientos inmutables.
- Incluidos 16 casos de prueba sintéticos: transferencias, contraparte faltante/incompatible, reinversión, cashback, importación repetida por ID, conflicto, retención desconocida/cero, origen desconocido, saldo inicial, unidades, fechas efectivas, precisión, validaciones y vínculo reutilizado.
- Verificación previa a publicación: 16 pruebas aprobadas mediante unittest sobre los mismos contenidos del repositorio, cargados en memoria.
- No se importaron estados ni Excel. No hay base de datos, interfaz ni motor fiscal implementados.
- Siguiente incremento: persistencia local y trazabilidad documental, antes de incorporar datos reales.

## 2026-11-03 — Persistencia y evidencia

- Implementado Store SQLite sin dependencias externas: documentos por huella SHA-256, decisiones de revisión, lotes atómicos, importes decimales exactos y múltiples evidencias.
- Correcciones explícitas con versión esperada, motivo e historia conservada; documento corregido no sustituye movimientos automáticamente.
- Implementadas copia consistente a destino vacío y recuperación de imagen SQLite.
- Añadidas pruebas de documentos solapados, conflictos, revisión, correcciones, recuperación y conexiones separadas.
- Verificación previa a publicación: 35 pruebas aprobadas y 2 omitidas por no disponer de escritura local. Las dos pruebas de archivo se ejecutarán mediante GitHub Actions.
- CI limitada a Ubuntu estándar en repositorio público, sin cachés ni artifacts; ejecución local independiente.
- No se importaron datos reales ni Excel. Siguiente módulo: vista previa del primer adaptador documental.

### Verificación completa de persistencia

- [GitHub Actions: 37 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/41577502496).
- Entorno: Ubuntu 24.04, Python 3.12.3, SQLite 3.45.1.
- Confirmados cierre/reapertura de archivos, copia a otro archivo y dos conexiones con control de versión.
- Resultado vinculado al commit 4f741507c18a5313d604d38019d863077dd6fe2a.
- Actualizada la acción checkout a v7 tras el aviso de deprecación de Node 20 observado en la primera ejecución.
- Finalizado el incremento de persistencia. Continúan pendientes los límites expresados en el manual; no se incorporaron registros reales.

## 2026-11-03 — Dos lectores y organización del panel

- Registrada la decisión del titular: categorías separadas, instituciones dentro de ellas, vistas de débito e inversiones por institución y resumen global independiente.
- Implementados dos lectores independientes de Openbank con resumen, filas, página/línea, controles contables y propuestas de transferencias.
- Contrastadas extracción por columnas y extracción lógica para conservar descripciones partidas.
- Lectura PDF local mediante pypdf 6.10.0, licencia BSD-3-Clause según metadatos del paquete; biblioteca externa solo para este extra.
- Añadidas 15 pruebas sintéticas del lector, incluida lectura de PDF generado en memoria; aprobadas localmente.
- Vista previa exclusivamente: no se aprobó ni guardó ningún movimiento financiero real.
- Pendientes interfaz, revisión de identidad y confirmación transaccional de importación.

### Verificación completa de los dos lectores

- [Suite completa: 52 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/41579036184).
- Commit probado: 42934e73c5075d5ed4bc92da5d7edbe748600717.
- Instalación del extra PDF verificada en entorno virtual; generación y lectura del PDF sintético sin archivos financieros privados.
- Cerrado el incremento de lectura y vista previa. La estructura del panel está documentada en PANEL.md; la interfaz y la confirmación de importación siguen pendientes.

## 2026-11-03 — Catálogo de todas las instituciones disponibles

- Añadido catálogo de 13 perfiles con vistas débito/inversiones: 26 entradas de lectura.
- Conservadas las dos implementaciones específicas conciliadas de Openbank.
- Los 12 perfiles adicionales extraen evidencia documental por sección; no se presentan como importadores contables terminados.
- Incluidos períodos del contenido, números Decimal, porcentajes, localizadores e IDs documentales compartidos cuando procede.
- Añadida consola local para listar lectores y consultar PDF, sin guardado ni acceso bancario.
- Diferenciada sección ausente de saldo cero/producto inexistente.
- Documentados límites, reglas particulares y mapeo económico pendiente por institución.
- Verificación local sintética: 73 pruebas aprobadas y 2 de disco omitidas en el entorno local; CI ejecutará la suite completa.
- Verificación privada adicional: lectores ejecutados sobre los formatos disponibles, sin incorporar documentos ni datos al repositorio.
- No se importó Excel ni se guardaron movimientos financieros reales.

### Verificación completa del catálogo

- [75 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/41580568736).
- Commit probado: b36a7b490c1e3e6e2bfc1143156680f66ce467ec.
- Cobertura de prueba adicional: componentes de pago/ISR en préstamos, precisión del precio de títulos y orden inverso de movimientos.
- Resultado: catálogo documental y consola operativos para las vistas registradas. Openbank conserva conciliación específica; los 12 perfiles adicionales siguen en revisión documental y no están autorizados por el software para importar.
- El avance no equivale a haber terminado los importadores económicos, lectores de constancias fiscales, cripto ni interfaz.

## 2026-11-04 — OCR y capturas de cripto

- Incorporada entrada de imagen en las 26 vistas documentales y dos lectores iniciales BingX/Pionex: catálogo de 28 entradas.
- OCR Tesseract local con Pillow, texto/coordenadas/confianza y huella original. Las imágenes no se envían a una API.
- La consola detecta PDF/imagen por contenido y permite seleccionar idioma OCR; la interfaz visual sigue pendiente.
- Candidatos cripto con unidades, precisión Decimal, ID de orden/fill, PnL por tipo, bot, funding y pendientes de zona horaria/estado.
- Comprobados importes ambiguos, campos ausentes/repetidos y propuestas de coincidencia entre fotos de una ejecución sin fusionar órdenes distintas.
- 108 pruebas locales aprobadas, sin omisiones, incluyendo OCR real sobre imágenes ficticias en cinco formatos y reapertura de archivos SQLite.
- No se validaron todavía capturas reales de las plataformas ni se importaron datos reales. Los originales permanecen fuera del repositorio.

### Verificación completa de OCR y cripto por imagen

- [GitHub Actions: 108 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/41965052220).
- Commit probado: 5cf304854318c9981b9eba0c0c0db37338c9e7ac.
- Extras Pillow 13.0.0 y pypdf 6.10.0 instalados correctamente en CI; Tesseract y modelos inglés/español disponibles.
- OCR real sobre imágenes ficticias en PNG, JPEG, WebP, TIFF y BMP; comprobados los recorridos de BingX/Pionex y detección de formato por contenido.
- Las propuestas permanecen pendientes de revisión: no se importaron movimientos ni se archivaron originales financieros reales.
- Pendientes: calibración con capturas reales, pantalla de carga/revisión y confirmación contable.

## 2026-11-04 — Conciliación de débito BanCoppel y cobertura documental

- Implementada lectura PDF detallada optativa de BanCoppel con fechas MM/DD dentro del período, orden inverso, interés bruto/neto, retención y tasa informativa.
- Contrastados importes/saldos por movimiento, depósitos, retiros, comisiones, IVA y ecuación de resumen; las discrepancias no crean ajustes.
- Añadida comprobación de documentos duplicados, huecos, solapamientos y continuidad de saldos para una misma cuenta identificada.
- La consola ofrece --reconcile en perfiles compatibles. La entrada de imagen sigue su revisión OCR, sin heredar la conciliación PDF.
- Validación adicional con documentos privados: el informe y su inventario no se publican en GitHub.
- 122 pruebas locales aprobadas, sin omisiones. Se conservan pruebas de OCR, cripto, núcleo y almacenamiento.
- No se importaron movimientos reales ni Excel. Las transferencias no se califican automáticamente como capital externo.

### Verificación completa de BanCoppel y cobertura

- [122 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/41967058012).
- Commit probado: 1558210d7da3c541ccf6e9f0076be3b569b5685d.
- Preservadas las verificaciones existentes de OCR, capturas cripto, núcleo y persistencia.
- El informe financiero del lote y sus referencias de integridad se guardaron de forma privada; no forman parte de este repositorio.
- El resultado sigue siendo revisión documental, sin importación automática ni ajustes ficticios.

## 2026-11-04 — CETESdirecto: efectivo y posiciones

- Implementado lector PDF de conciliación optativa para CETESdirecto, manteniendo el lector documental y OCR existentes.
- Separados efectivo, títulos, valuación, entradas/salidas, compras/ventas, amortización e ISR.
- Preservadas fechas de registro y liquidación, incluida operación registrada fuera del mes pero liquidada dentro del período documental.
- Conservadas etiquetas de resultados BONDDIA/GUBER/ENERFIN sin convertir valoración en cobro ni duplicar ISR acumulado.
- Añadida huella de texto normalizado, distinta de la huella binaria, para comparar evidencia equivalente sin fusionar movimientos.
- Validación con documentos privados e informe de cobertura privado; no se publican nombres particulares de archivos, fechas del inventario ni importes del titular.
- Añadidas pruebas sintéticas de formatos antiguos/nuevos, efectivo temporal negativo, diferencias de resumen, acumulados, posiciones vacías, PDF y consola.
- No se importaron movimientos reales ni Excel.

### Verificación completa de CETESdirecto

- [133 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/41969285172).
- Commit probado: bf75c51bc304e0712a089cc7af6b249938dc67a5.
- Conservadas las verificaciones de OCR, capturas cripto, BanCoppel, núcleo y persistencia.
- El informe del lote, sus faltantes y las referencias documentales se guardaron de forma privada, fuera del repositorio.
- No se importaron operaciones reales ni se resolvieron discrepancias mediante ajustes ficticios.

## 2026-11-05 — DiDi Cuenta: formatos de resumen y cuenta compartida

- Añadido lector optativo de conciliación para ambos formatos reconocidos, con disposición visual del resumen y detalle de movimientos.
- Conservados rendimientos, retención, transferencias pendientes, referencias partidas entre páginas y condiciones históricas publicadas.
- Las vistas de débito e inversión comparten identidad/evidencia; no representan saldos adicionales.
- Pruebas sintéticas de diferencias de resumen/saldos, referencias ausentes/duplicadas, tipos y moneda desconocidos, fechas, retención, PDF y consola.
- Revisión de documentos reales e informe de cobertura privados, sin publicar importes, identificadores ni inventario del titular.
- No se importaron movimientos reales ni datos de Excel. Sin nuevas APIs ni servicios externos.

### Verificación completa de DiDi Cuenta

- [145 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42030988263).
- Commit probado: 7eb9228ebf4a313a029a67ca5192a446f13905a1.
- Conservadas las verificaciones de OCR, cripto, Openbank, BanCoppel, CETESdirecto, núcleo y persistencia.
- El informe financiero y la cobertura documental se guardaron de forma privada.
- No se importaron movimientos reales ni se aplicaron ajustes para forzar la conciliación.

## 2026-11-05 — Doopla: efectivo y cartera por separado

- Añadido lector PDF optativo para ambas perspectivas de la cuenta de plataforma.
- Separados principal, interés, IVA ordinario/moratorio, ISR, comisión, depósitos/retiros e inversión/cancelación.
- Conservados signos del IVA del resumen, retención no informada frente a cero y cifras acumuladas del anexo.
- Añadidos estados independientes de conciliación del efectivo, componentes y documento completo; diferencias exactas con página/línea, sin ajustes ficticios.
- Revisión entre documentos de continuidad y anexos económicos repetidos pese a actividad de capital.
- Pruebas sintéticas y revisión de fuentes privadas; sin datos personales ni inventario financiero en el repositorio.
- No se importaron movimientos reales ni Excel. Identidad económica y flujo visual siguen pendientes.

### Verificación completa de Doopla

- [160 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42033120060).
- Commit probado: ae1415a164edfb7f66ec58348dc2465b2467fbad.
- Conservadas las verificaciones de OCR, cripto, Openbank, BanCoppel, CETESdirecto, DiDi, núcleo y persistencia.
- Informe financiero, cobertura y diferencias documentales guardados de forma privada.
- Efectivo conciliado y conciliación completa son estados distintos; no se importaron datos reales ni se ocultaron diferencias mediante ajustes.

## 2026-11-05 — Fondos Fintual y acciones/ETF Alpaca

- Añadido lector optativo de fondos MXN: posiciones anterior/actual, efectivo, operaciones, resumen y retención informativa separados.
- Añadido perfil Alpaca USD, dos perspectivas de una misma cuenta, PDF/imagen y revisión optativa de acciones, ingresos, retención extranjera y Memopost.
- Catálogo actualizado a 14 perfiles institucionales con dos vistas (28 entradas), más BingX/Pionex (30 entradas totales).
- Preservados guiones como no informados, importes mensuales frente a acumulados y diferencias exactas sin ajustes ficticios.
- Pruebas sintéticas de separación de capital/rendimiento, monedas, dividendos/retención, fechas, fuentes vacías, PDF y catálogo ampliado.
- Informes financieros y cobertura de documentos reales guardados de forma privada, sin publicar datos ni inventario del titular.
- No se importaron datos reales ni Excel; lotes, conversión fiscal a MXN e interfaz siguen pendientes.

### Verificación completa de Fintual y Alpaca

- [176 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42035477324).
- Commit probado: 982b4eb0a6f4faf1179b06b7e1e795a81ede6caf.
- Conservadas las pruebas de OCR, capturas cripto, catálogo ampliado, lectores previos, núcleo y persistencia.
- Informes de ambos productos guardados de forma privada, con faltantes y diferencias documentales.
- MXN/USD, valuación/cobro, principal/rendimiento y período/acumulado permanecen separados; sin importación real ni ajustes ficticios.

## 2026-11-05 — Fondeadora: formatos operativos y traspasos de inversión

- Añadido lector optativo para estados operativos y reportes de movimientos, manteniendo el emisor impreso y los campos no informados.
- Vista inversiones limitada explícitamente a evidencia de traspasos/Apartados; no se usa saldo operativo como saldo invertido.
- Normalización localizada de espacios de fuente en campos, contraste de fechas y conservación de página/línea.
- Distinción entre tabla vacía y detalle no incluido; diferencias entre resumen y detalle preservadas sin ajustes.
- Corregida la cobertura común para no contar dos saldos desconocidos como continuidad verificada.
- Pruebas sintéticas de formatos, desconocido/cero, tasa vacía, traspasos, diferencias, fechas, cobertura, PDF y consola.
- Informe de los documentos reales guardado de forma privada. No se importaron movimientos reales ni Excel.

### Verificación completa de Fondeadora

- [189 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42039373304).
- Commit probado: ac281d0a953750003cf3e74c06dcadc9702aa48f.
- Conservadas las verificaciones de los lectores previos, OCR, cripto, monedas, núcleo y persistencia.
- Cobertura común verificada con saldos ausentes: no se cuentan como coincidencias de cero.
- Informe financiero y evidencia de Apartados guardados de forma privada; saldo de inversión pendiente, sin importación de datos reales.

## 2026-11-05 — Hey: pagarés y propuestas de reinversión

- Añadido lector optativo para ambas vistas del formato mensual reconocido, con cuenta operativa, resumen de pagarés y condiciones por contrato.
- Separados capital retornado, interés pagado, retención, devengado incluido en saldo y proyección al vencimiento.
- Añadidas propuestas de reinversión con referencias y cuatro filas fuente; sin confirmación ni importación automática.
- Comprobados saldos, resumen, tasas/plazos, pagos frente a contratos y total de portafolio; diferencias de totales futuros preservadas.
- Pruebas sintéticas de neto/bruto, devengo, contratos, referencias reutilizadas/duplicadas, PDF, consola y separación de vistas.
- Revisión con fuente real e informe privado. Sin publicación de datos del titular ni cambios de reglas fiscales; no se importaron datos reales o Excel.

### Verificación completa de Hey

- [203 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42043748201).
- Commit probado: 1a3dde032d1ddab5e2af98e500f9643b7c6f0867.
- Conservadas las pruebas de los lectores anteriores, OCR, cripto, núcleo, persistencia y cobertura de saldos desconocidos.
- Informe financiero privado con contratos y propuestas de reinversión; diferencias abiertas sin ajustes ficticios.
- No se importaron movimientos reales ni Excel, ni se confirmó automáticamente una renovación.

## 2026-11-05 — Kapital: formatos y vencimientos

- Añadido lector optativo en ambas vistas para el formato anterior y el nuevo, con efectivo y capital invertido separados.
- Preservados los movimientos de inversión fuera del resumen operativo anterior y los componentes ya incluidos en depósitos/retiros nuevos.
- Conservados timbrado/descuento, folios compartidos y saldos con signo final, sin compensar ni borrar evidencia.
- Contratos con condiciones históricas; campos de proyección no informados permanecen desconocidos.
- Añadida revisión entre documentos con propuestas de equivalencia de identificadores y cotejo de vencimientos, sin confirmación ni fusión automática.
- Pruebas sintéticas y revisión con documentos privados; informe de cobertura y contratos guardado de forma privada.
- No se importaron movimientos reales ni Excel ni se asumieron reglas fiscales anuales.

### Verificación completa de Kapital

- [219 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42047255047).
- Commit probado: 8a36989c68cc96767dbe30a2bee3cf830bd0f641.
- Conservadas las pruebas de lectores anteriores, OCR, cripto, núcleo, persistencia y cobertura.
- Cotejos entre formatos, timbrado compensado, saldos con signo final y vencimientos verificados con fuentes sintéticas.
- Informe financiero privado; sin importación real, fusión de contratos ni confirmación automática de vínculos.

## 2026-11-05 — Mifel: cobros y rangos remunerados

- Añadido lector optativo de cuenta a la vista remunerada para ambas vistas, sin duplicar saldo.
- Separadas fecha de cobro y fechas remuneradas, incluidos rangos que cruzan fin de mes.
- Cotejados saldos, depósitos/retiros, interés bruto, retención, posición y rangos; se preservan gráficos redondeados como ajenos al cálculo exacto.
- Agrupación documental de interés/retención por fecha y raíz de referencia, sin calcular impuestos anuales.
- Pruebas sintéticas de rangos, meses, duplicados, conceptos desconocidos, productos adicionales, PDF y consola.
- Fuente real e informe financiero privados; no se importaron movimientos ni datos de Excel.

### Verificación completa de Mifel

- [233 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42051723372).
- Commit probado: 5c3d270919a951a6d6e677a9f10dee82ac1f86ef.
- Se conservan las verificaciones de lectores previos, OCR, cripto, núcleo y persistencia.
- Informe y cobertura privados; sin importación real ni doble cómputo de rangos entre meses.

## 2026-11-05 — Nu: resumen y evidencia por secciones

- Añadido lector optativo de resumen consolidado, rendimiento bruto/neto y retención publicada.
- Separadas las evidencias de cuenta, Cajitas y garantía; congelamientos y fechas futuras no se convierten en ganancias.
- Conservadas distribución publicada, disponible/congelado y diferencias exactas sin ajustes.
- Estados explícitos de resumen/composición frente a detalle económico aún pendiente; no se marca listo para importar.
- Pruebas sintéticas de traspasos reflejados en dos secciones, garantías ausentes/cero, tasas publicadas, importes ambiguos, PDF y catálogo.
- Informe e inventario de fuentes reales privados. Sin importación real, Excel ni cálculo fiscal anual.

### Verificación de Nu y suite completa

- [245 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42054094723).
- Commit probado: d9c7a1b8753bb299859fdf9c755e99e64aefe42b.
- Se preservan lectores anteriores, OCR, cripto, núcleo, persistencia y revisión de cobertura.
- Nu mantiene detalle económico pendiente aunque concilie el resumen; no se fuerza cierre de diferencias de distribución.
- Informe financiero privado; sin importación de datos reales o Excel.

## 2026-11-05 — Nu: detalle y traspasos

- Corregidas fechas con año en otra línea o contextual y descripciones que continúan entre páginas.
- Añadidas claves SPEI, nombres explícitos de Cajita y conservación de devoluciones con la misma clave.
- Añadidos asientos de cambio para cuenta, disponible, congelado y garantía; los congelamientos son movimientos internos neutrales.
- Pareo documental único de depósitos/retiros entre secciones, con ambigüedades sin confirmar.
- Revisión histórica con duplicados, cuenta única, rechazo de solapamientos y candidatos de vencimiento por nombre/fecha explícitos.
- Detalle accesible desde API y consola; salida normal sin cantidades ni identificadores privados.
- Rendimiento global sin reparto publicado permanece sin asignar; saldos individuales no informados no se inventan. Las diferencias reales siguen bloqueando cierre.
- Pruebas sintéticas y revisión privada de fuentes; no se importaron datos reales ni Excel.

### Verificación del detalle de Nu

- [259 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42055981359).
- Commit probado: 0849887ff491bce63358e7302ea2d195624597fb.
- Incluye fechas antiguas, continuaciones entre páginas, traspasos ambiguos, neutralidad de congelamientos, devoluciones SPEI y candidatos de vencimiento sin calcular rendimientos implícitos.
- Revisión documental completada al alcance de las fuentes; el cierre individual sin desglose publicado y las diferencias de composición siguen bloqueados por evidencia. No se atribuye conciliación completa a un documento incompleto.
- Informe privado actualizado y sin importación financiera real.

## 2026-11-05 — Nu: variante documental del emisor

- Añadida variante de emisor bancario con conservación de la etiqueta por documento y reconocimiento de sus pies de página.
- La continuidad sigue la cuenta explícita sin duplicarla por un cambio del nombre del emisor.
- Se rechazan emisores desconocidos o contradictorios; no se infieren fechas regulatorias ni tratamiento fiscal.
- Ampliada la revisión de fuentes privadas y cobertura, sin publicar inventarios, saldos o archivos personales.
- Pruebas de variantes, ambigüedad, pie de página, catálogo PDF y duplicados.

### Verificación de la variante Nu

- [263 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42091872791).
- Commit probado: c4c12d0ca5b237c69bb914120a283c4e6b2c224b.
- Suite completa de lectores, OCR, cripto, núcleo, persistencia y cobertura conservada.
- Informe privado actualizado. Sin importación financiera, ajuste de diferencias ni reclasificación fiscal automática.

## 2026-11-05 — Nu: constancias fiscales documentales

- Añadido lector local separado de constancias, sin generar movimientos ni duplicar el rendimiento o las retenciones de los estados mensuales.
- Portada y cadena se conservan por separado, con diferencias explícitas de campos y aritmética, sin aplicar correcciones.
- Cotejo contextual con meses completos del período publicado, duplicados binarios, cuenta única y detección de períodos ausentes.
- Indicadores, tipo/códigos de pago, UUID y procedencia preservados; sin validación de firma/SAT ni cálculo de declaración anual.
- Un RFC genérico y la ausencia de número de cuenta impiden confirmar automáticamente el vínculo personal.
- Fuentes e informe privados; pruebas públicas ficticias y manual del lector.

### Verificación de constancias Nu

- [279 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42092938543).
- Commit probado: d11243e57fadc638ffe9a81397a3149b0287feb5.
- Incluye diferencias portada/cadena, períodos parciales del año, meses ausentes, duplicados, identidad fiscal, comparación contextual y salida de consola sin cantidades privadas.
- Se conserva la suite completa previa. No se generan movimientos desde constancias, correcciones monetarias ni cálculos del impuesto anual.

## 2026-11-05 — Openbank: cobertura y constancias PDF/XML

- Incorporada identidad documental por vista, con RFC en columnas y referencia de cuenta padre para Apartado, sin equipararla al folio fiscal.
- Admitido resumen completo explícito en cero sin tabla; ausencia de sección y tabla malformada siguen siendo casos distintos.
- Añadido lector de constancias por producto y XML directo/multipart con huella original e IDs exactos de addenda.
- Cotejo PDF/XML por UUID, producto, receptor, emisor y período, separado de igualdad de importes.
- Cotejo de totales mensuales observados y addenda, sin acreditar cobertura anual cuando faltan meses.
- Sin duplicar rendimientos, retenciones o documentos, sin escribir datos reales ni verificar firmas o consultar SAT.
- Fuentes, inventario e informe financiero privados; manuales y pruebas ficticias públicos.

### Verificación de Openbank y constancias XML

- [301 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42095107298).
- Commit probado: f3faa3a1b0a53be59adbec1ddc198f33fdd55040.
- Verificados PDF, XML directo/multipart, IDs exactos, identidad, discrepancias, doble representación fiscal, cobertura incompleta y resumen vacío sin tabla.
- Suite previa conservada. Informe y fuentes privados; ninguna importación financiera, validación criptográfica o consulta a SAT.

## 2026-11-05 — SuperTasas: efectivo y plazos

- Añadido lector específico para ambas vistas, con cuenta compartida, capital devuelto, interés pagado y proyecciones diferenciados.
- Preservados saldos iniciales no publicados, negativos entre paréntesis, importes con decimales variables y saldos inconsistentes sin ajustes.
- Posiciones mensuales con condiciones históricas; capital al vencimiento en sus formas publicadas y alerta por posición vencida aún listada como vigente.
- Cobertura, duplicados binarios y candidatos de apertura/devolución, sin fusionar contratos ni suponer reinversión.
- PDF protegido mediante contraseña explícita en memoria; sin incorporar credenciales a código, argumentos o vistas previas.
- Documentación y pruebas ficticias; fuentes e informe privados, sin importación real ni Excel.

### Verificación de SuperTasas

- [317 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42117349623).
- Commit probado: ea16c6832307174154a543520bff012480e48fc3.
- Cubiertos PDF protegido con contraseña ficticia, campos ausentes, signos negativos, proyecciones, vencimientos, cuenta compartida y candidatos ambiguos.
- Suite anterior conservada; informe financiero privado. Sin contraseñas reales en el repositorio, ajustes de saldos, importaciones ni cálculo fiscal anual.

## 2026-11-05 — YoTePresto: plataforma operativa y préstamos

- Añadido perfil institucional con dos vistas PDF/imagen: el catálogo suma 15 instituciones y 32 entradas, incluidas capturas cripto.
- Lectura específica de resumen global, efectivo, interés/IVA, comisiones y retenciones IVA/ISR, sin mezclar pagos compuestos con ganancias.
- «Ganaste» conserva su base observada por documento; retenciones ausentes quedan desconocidas, distintas de cero.
- Cartera admite formato con/sin usuario, tasas históricas y acumulados; atrasos se conservan aparte.
- Controles separados de resumen, saldos operativos y cartera, sin ordenar filas por saldo ni introducir ajustes.
- Historia con duplicados, continuidad de efectivo entre meses y controles de acumulados, sin reinversión automática o importación real.
- Documentos e informe privados; manuales y pruebas públicas ficticias.

### Verificación de YoTePresto y catálogo ampliado

- [334 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42124832410).
- Commit probado: 84817c729a1c1104d5aa5a65530f4c58a632515a.
- Cubiertos formatos con/sin usuario, acumulados, retenciones ausentes, IVA/ISR separados, bases de ganancia, continuaciones, diario, cartera, atrasos e identidad compartida.
- Catálogo y OCR verificados para 15 instituciones y 32 entradas. Suite previa conservada.
- Informe y fuentes reales privados; discrepancias preservadas sin ajustes, importación o cálculo fiscal anual.

## 2026-11-05 — Plata: cuenta y ahorro flexible

- Dos productos separados con relación compartida; saldo agregado cotejado sin descontar ISR dos veces.
- Conservados depósitos/rendimientos combinados, signos en continuaciones, referencias desconocidas y operaciones iguales legítimas.
- Cashback como aportación identificada y pares internos candidatos, sin duplicar capital externo.
- Fechas de operación/cargo y período separados; cargos posteriores al corte conservan alerta aunque cuadre el resumen.
- Tasas, promedio y GAT publicados; anexo CFDI excluido de movimientos.
- 348 pruebas locales aprobadas, incluidas 14 específicas; verificación remota aprobada.
- Documentación y datos sintéticos públicos; fuentes e informe privados. Sin importación real o cálculo fiscal anual.

### Verificación de Plata

- [348 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42126737348).
- Commit probado: 03b11fca8d48bb30eff917b51a32d742d25beb7c.
- Verificados ambos productos, cashback y vínculos candidatos, doble conteo ISR, continuaciones/encabezados, fechas fuera de corte, referencias desconocidas y exclusión de anexo fiscal.
- Suite anterior conservada; informe y fuentes privados. El siguiente trabajo del orden aprobado es conciliación/cobertura por institución.

## 2026-11-05 — Aplicación local y prioridad corregida

- Registrada la aclaración: los PDF son muestras para desarrollar lectores; los estados faltantes no bloquean la aplicación.
- Interfaz GitHub oscura con categorías, instituciones y pestañas de cuenta/inversiones; búsqueda y tablas paginadas.
- Carga individual, detección por contenido, prioridad al emisor frente a contrapartes, extracción de ambas vistas y fallback documental explícito.
- Original y resultado atómicos en SQLite, deduplicación binaria, descarga exacta, reapertura y revisión con control de versión; contraseñas solo en memoria.
- Sin APIs nuevas, CDN o servicios externos; localhost con verificación de Host/Origin y token para cambios.
- Inspección visual con documentos ficticios y pruebas HTTP del servidor real. PDF reales usados solo para probar formatos; sin informes personales nuevos ni importación al ledger.
- Importación financiera normalizada y resumen patrimonial siguen pendientes. Manual de aplicación y plan actualizados.

### Verificación de aplicación local

- [360 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42132916426).
- Commit probado: e190c356571816aff4bcc0b93cbdde7509dca650.
- Cubiertos HTTP real, carga y descarga exacta, duplicados, reapertura, dos vistas, retención de alertas, versiones de revisión, contraseña no persistida, identidad del emisor, OCR y precisión decimal.
- JavaScript validado con `node --check`; inspección visual de bandeja y ambas pestañas en navegador con ejemplo ficticio.
- La bandeja persistente está implementada. Próximo objetivo: normalización e importación financiera al ledger, sin depender de documentos faltantes.

## 2026-11-05 — Openbank: del documento al libro financiero

- Implementados plan automático, revisión visible y confirmación financiera desde la aplicación; extracción documental y aprobación financiera siguen separadas.
- Normalización de aportaciones/retiros, interés y retención explícita cero; orígenes no acreditados permanecen pendientes.
- Reducción/aportación de traspasos internos con pareja única, sin inflar capital externo; pares ambiguos bloqueados.
- Anclas de apertura/cierre por período, meses fuera de orden, solapamientos bloqueados y huecos de cobertura visibles.
- Guardado atómico de documento, aprobación, movimientos, evidencias, cobertura y plan; savepoints para transacciones anidadas.
- Control de versión y huella del plan/libro; reintentos idempotentes, sin cambios silenciosos en importaciones existentes.
- Primera consulta del libro con cierres por producto/fecha e intereses/retenciones de períodos importados.
- Pruebas y vista visual con documentos ficticios; ninguna contabilidad real confirmada. Otras instituciones, correcciones y resumen patrimonial completo siguen pendientes.

### Verificación de importación financiera Openbank

- [373 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42134255465).
- Commit probado: ba69f6b09666b2598cc7e3869e703ff7a40b373f.
- Trece pruebas nuevas verifican conversión, pares internos, ambigüedad, origen pendiente, precisión, idempotencia, reapertura, continuidad, meses fuera de orden, huecos, versiones/planes obsoletos, rollback completo y confirmación HTTP.
- Suite previa conservada; JavaScript validado. Inspección visual del plan y del libro con datos ficticios; prueba de generación de plan sobre formato real sin confirmar movimientos.
- Próxima integración: extender la capa financiera a otra institución, manteniendo los lectores y reglas particulares.

## 2026-11-05 — Mifel: confirmación financiera de cuenta remunerada

- Plan automático y confirmación en la aplicación, con un solo período/cuenta compartida entre ambas vistas.
- Normalizados interés bruto, retención ISR no nula o cero explícito y aportaciones/reducciones SPEI con origen pendiente.
- Conservados fecha de cobro, rango remunerado, referencias de los pares y condiciones históricas en el plan, sin duplicar por resumen/grupo.
- Nuevos controles de cierre/interés/ISR, continuidad y solapamientos; transacción, idempotencia y planes obsoletos reutilizados.
- Libro multiinstitución: Openbank y Mifel conviven sin colisiones, con cierres por fecha e interés menos ISR de períodos confirmados.
- Pruebas ficticias y generación de plan sobre el formato real, sin confirmar movimientos personales. Sin dependencias o servicios externos nuevos.
- Manual Mifel y documentación general actualizados; otras instituciones siguen pendientes de confirmación financiera.

### Verificación de importación financiera Mifel

- [387 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42135626963).
- Commit probado: 98585b689ba2f96c6c956ad649a3995952cea2a2.
- Catorce pruebas nuevas cubren cuenta compartida, ISR no nulo/cero, observación de interés cero, rangos remunerados, aportaciones/reducciones pendientes, duplicados, continuidad, orden de meses, bloqueo de discrepancias, rollback, coexistencia con Openbank y confirmación HTTP.
- Suite previa conservada; JavaScript validado. Plan automático y cuenta única con interés/ISR/neto comprobados en navegador con datos ficticios.
- Prueba de generación de plan con formato real sin confirmar movimientos personales. Manual y código públicos; datos financieros privados fuera del repositorio.

## 2026-11-05 — BanCoppel: confirmación financiera de cuenta de paso

- Conectado débito PDF al plan automático y confirmación del libro, sin crear producto de inversión ni segunda cuenta.
- Efectivo/SPEI/devoluciones como aportaciones/reducciones pendientes de origen y contrapartida, sin capital externo acreditado por suposición.
- Comisiones e IVA separados en filas de cargos operativos; ISR cero documentado e interés solo si está publicado.
- Identidad contradictoria rechazada y moneda nacional explícita requerida, sin inferir MXN por símbolo dólar.
- Reconciliación adicional de importes normalizados, fechas de cambio de año, duplicados binarios, solapamientos, continuidad y atomicidad.
- Libro con tres instituciones distintas, identificación de cuenta de paso y consulta separada de cargos e interés menos ISR.
- Manual y pruebas ficticias; muestra real usada para validar plan sin confirmar movimientos personales. Sin dependencias ni pagos nuevos.

### Verificación de importación financiera BanCoppel

- [400 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42136586720).
- Commit probado: 445543852e83afc35e68c82edcafea879df44d42.
- Trece pruebas nuevas cubren cuenta de paso, efectivo/SPEI/devoluciones con origen pendiente, comisiones/IVA/ISR separados, ausencia de interés, cambio de año, operaciones iguales legítimas, identidad y moneda, solapamientos, continuidad, reintentos/reapertura, rollback, tres instituciones y confirmación HTTP.
- Suite previa conservada y JavaScript validado; muestra real usada para generar plan sin confirmar movimientos personales.
- Código, manual y decisiones guardados; otras instituciones y conciliación entre cuentas permanecen pendientes.

## 2026-11-05 — DiDi: confirmación financiera de ambos formatos

- Plan automático y confirmación desde la aplicación para ambos formatos textuales de resumen.
- Cuenta y período únicos compartidos entre pestañas; aportaciones y rendimientos separados sin duplicar el interés incluido en depósitos.
- Retención cero explícita, referencias continuadas, fechas de cobro y condiciones históricas preservadas; transferencias con origen pendiente.
- Normalización vuelve a comprobar cierre, depósitos, retiros, interés e ISR; referencias ausentes/repetidas, diferencias o moneda no reconocida bloquean.
- Solapamientos, continuidad, meses fuera de orden y folios acotados por período; transacción e idempotencia reutilizadas.
- Cuatro instituciones coexisten en el libro sin fusionar cuentas ni duplicar las compartidas.
- Manual actualizado, pruebas ficticias y generación de plan con muestra real sin confirmar movimientos personales; sin dependencias o servicios nuevos.

### Verificación de importación financiera DiDi

- [413 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42138993692).
- Commit probado: d4d46872f0b8d302865f61c9fda666b0b6c70121.
- Trece pruebas nuevas cubren ambos resúmenes, cuenta compartida, interés incluido en depósitos, folios continuados y escalones preservados, cero/sin interés, orígenes pendientes, duplicados, meses fuera de orden, referencias/moneda/diferencias, rollback, cuatro instituciones y confirmación HTTP.
- Suite previa conservada y JavaScript validado; muestra real utilizada para generar plan sin confirmar movimientos personales.
- Código, manual, límites y decisiones guardados. Confirmación financiera de otras instituciones y conciliación entre cuentas siguen pendientes.

## 2026-11-06 — Fondeadora: cuenta operativa y revisión explícita de moneda

- Confirmación de estados operativos completos y conciliados; reportes sin apertura/cierre conservados como evidencia, sin saldos o impuestos inventados.
- Entradas/salidas, traspasos y Apartados con origen/destino pendientes; ninguna Bóveda, reinversión o segundo saldo creado desde las pestañas.
- Moneda desconocida conservada en extracción. Selección MXN revisada desde la app, vinculada al plan y confirmación; no sobrescribe moneda publicada contradictoria ni se aplica a otros documentos.
- Control adicional de fechas, cargos/abonos y totales; conceptos de compra/comisión/interés/ISR no nulos requieren adaptación antes de confirmar.
- Interfaz de moneda inspeccionada con datos ficticios; envío/revisión/confirmación probados por HTTP real, con rollback, versiones, reintentos y cinco instituciones.
- El reporte real permanece bloqueado por no publicar saldos, sin confirmar movimientos personales. Código y manual sin nuevas dependencias o servicios obligatorios.

### Verificación de importación operativa Fondeadora

- [429 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42236172498).
- Commit probado: 4c8e752dad3887aa0affd7272331a3eabf139750.
- Dieciséis pruebas nuevas cubren estados completos/vacíos, reportes sin saldo, destino desconocido, moneda publicada/revisada, restricciones y versiones HTTP, fechas, conceptos no mapeados, duplicados, continuidad, tasas desconocidas/cero, rollback y coexistencia de cinco instituciones.
- Suite previa conservada y JavaScript validado. Control de selección de moneda comprobado en navegador con una muestra ficticia; envío y confirmación comprobados por HTTP real.
- Reporte real correctamente bloqueado por ausencia de saldos de apertura/cierre; sin confirmar movimientos personales. Bóvedas, productos adicionales y reportes parciales permanecen fuera de la confirmación financiera.


## 2026-11-06 — Plata: confirmación financiera de débito y ahorro

- Plan automático y confirmación indivisible de dos productos, sin tercera cuenta por el agregado.
- Cashback como aportación, traspaso propio único enlazado, SPEI con origen pendiente y sin reinversión inferida.
- Interés/retención de filas sin duplicar el resumen combinado, ISR global o anexo fiscal; cero publicado por producto preservado.
- Fechas de operación/cargo conservadas; cargos fuera de corte bloquean ambos productos sin cambiar fechas.
- Controles de normalización, continuidad, solapamiento, versiones, transacción y reintentos; seis instituciones coexisten sin colisiones.
- Catorce pruebas nuevas; suite local de 443 pruebas aprobada y JavaScript validado. Muestra real comprobada solo mediante vista previa: bloqueo temporal correcto y cero movimientos confirmados.
- Manual y decisiones actualizados, sin nuevas dependencias o pagos obligatorios. Otros productos, imágenes y enlaces entre instituciones pendientes de confirmación financiera.

### Verificación de importación financiera Plata

- [443 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42287677713).
- Commit probado: 06fa7f42d96e4a29591b968d65d8edcf0a6c6f0c.
- Catorce pruebas nuevas cubren dos productos, cashback único, traspaso neutral, origen SPEI pendiente, ISR no nulo/cero, anexo excluido, corte temporal, operación/cargo separados, operaciones iguales legítimas, pares ambiguos, conceptos/moneda, continuidad, meses fuera de orden, duplicados, versiones, rollback, seis instituciones y confirmación HTTP.
- Suite previa conservada; JavaScript validado. Muestra real utilizada solo para vista previa: bloqueo por fechas fuera del período y ningún movimiento financiero confirmado.
- Código y manual publicados; confirmación desde imágenes, otros productos y conciliación entre instituciones siguen pendientes.


## 2026-11-06 — SuperTasas: efectivo y observaciones a plazo

- Plan y confirmación para efectivo conciliado, con posiciones a plazo fechadas en el plan y visibles por separado; ninguna cuenta o ganancia adicional por proyecciones.
- Apertura como reducción y devolución de principal como aportación, con origen pendiente; interés a la vista registrado una vez y cero ISR acotado al producto publicado.
- Moneda explícita o revisada por documento. PDF protegido releído con contraseña transitoria, sin guardarla en plan/base ni alterar originales.
- Bloqueo de pagos a plazo sin desglose acreditado de bruto/retención y de retenciones/comisiones no nulas, formatos incompletos o posiciones inconsistentes.
- Diecinueve pruebas nuevas: transacción, versiones, continuidad, meses fuera de orden, siete instituciones, moneda y contraseñas también por HTTP. JavaScript validado y muestra real probada solo mediante plan bloqueado, sin movimientos confirmados.
- Manual, decisiones y límites actualizados. Sin nuevas dependencias, servicios ni pagos obligatorios.

### Verificación de importación de efectivo SuperTasas

- [462 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42299302319).
- Commit probado: a84406f1f824bf6fd9830d8278f144c3f2a0d5ba.
- Diecinueve pruebas nuevas cubren efectivo único, observaciones a plazo sin duplicación, principal devuelto/apertura, interés e ISR cero acotados, cobros no soportados, moneda publicada/revisada/contradictoria, PDF protegido sin guardar contraseñas, versiones, rollback, continuidad, meses fuera de orden, siete instituciones y confirmación HTTP.
- Suite previa conservada y JavaScript validado. La muestra real se utilizó solo para comprobar el bloqueo de cobros a plazo sin desglose acreditado, con cero movimientos financieros confirmados.
- Manual y límites publicados. Cartera contable de contratos, cobros a plazo con detalle fiscal, comisiones/retenciones no nulas, reinversiones y confirmación desde imágenes permanecen pendientes.


## 2026-11-06 — Hey: pagos efectivos, pagarés y renovación pendiente

- Plan automático y confirmación atómica de efectivo con principal, interés bruto e ISR separados; neto, devengo y proyecciones sin nuevos cobros.
- Pagarés/resumen de inversiones observados por fecha y propuestas de renovación con sus cuatro evidencias pendientes; sin segunda cuenta, reinversión o capital externo inventados.
- Moneda explícita o revisada por documento y lectura de PDF protegido con contraseña transitoria, sin guardarla.
- Se exige conciliación de ambas vistas: discrepancias de proyección bloquean el lote completo sin importar solo efectivo.
- Dieciocho pruebas nuevas: retención real/cero, capital, proyecciones, folios por categoría, moneda, contraseñas, continuidad, transacción, reintentos, ocho instituciones y confirmación HTTP.
- Muestra real usada únicamente para plan: diferencia de Total Vigentes correctamente bloqueada y ningún movimiento personal confirmado. Manual, límites y decisiones actualizados; sin nuevas dependencias o pagos.

### Verificación de importación de pagos Hey

- [480 pruebas aprobadas, sin omisiones, intento 2](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42300205474/attempts/2).
- Commit probado: 5779daa7e4aacd8bb256c973af45ebeaf4e14a7b.
- Dieciocho pruebas nuevas cubren efectivo único, principal y apertura, bruto/neto/ISR real y cero, proyecciones y devengo, renovación pendiente con cuatro evidencias, categorías por referencia, moneda revisada, PDF protegido sin guardar contraseña, discrepancias, continuidad, meses fuera de orden, versiones, rollback, ocho instituciones y confirmación HTTP.
- Suite local y JavaScript aprobados. El primer intento remoto agotó el tiempo descargando paquetes OCR, antes de ejecutar pruebas; el reintento del mismo commit pasó completo sin cambios de código.
- Muestra real utilizada solo para verificar el bloqueo por diferencia de Total Vigentes; ningún movimiento personal confirmado. Manual y límites publicados; cartera contractual y reinversión confirmada permanecen pendientes.


## 2026-11-06 — Kapital: pagos en ambos formatos y timbrado compensado

- Plan automático y confirmación de pagos operativos, con pagarés/saldos de inversión observados por fecha; sin duplicar capital o proyecciones.
- Principal, interés e ISR pagados separados; apertura anterior conserva signo impreso y reduce efectivo, con origen pendiente.
- Tipo de devolución de comisión en el núcleo: descuento y cargo de timbrado preservados, sin aportación/ganancia artificial y con cargos netos en el libro.
- Moneda publicada/revisada y PDF protegido con contraseña transitoria; equivalencias entre contratos no fusionadas automáticamente.
- Dieciocho pruebas de integración y dos del núcleo: ambos formatos, pagos, timbrado compensado/no compensado, proyecciones, moneda, contraseñas, reintentos, versiones, rollback, nueve instituciones y confirmación HTTP.
- Muestra real genera plan listo dentro del alcance, sin confirmar movimientos personales. Manual, límites y decisiones guardados; sin nuevas dependencias o pagos.

### Verificación de importación de pagos Kapital

- [500 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42303313799).
- Commit probado: aaf0dac2a03688857030ba23738b281b3ded1484.
- Dieciocho pruebas de integración y dos del núcleo cubren ambos formatos, principal/interés/ISR, timbrado compensado/no compensado, devolución sin capital o interés, proyecciones desconocidas, referencias por categoría, moneda, PDF protegido, versiones, rollback, meses fuera de orden, huecos, nueve instituciones y confirmación HTTP.
- Suite local y JavaScript aprobados; ejecución remota completa sin omisiones. Muestra real utilizada solo para generar un plan listo, con cero movimientos personales confirmados.
- Código, manual y límites publicados; cartera contractual, equivalencias entre identificadores y reinversión confirmada pendientes.


## 2026-11-06 — Doopla: efectivo por componentes y cobertura de retención

- Plan automático y confirmación de pagos separados en principal/interés/IVA; inversión/cancelación y depósitos/retiros con origen pendiente.
- IVA recibido/pagado y recompensa como tipos específicos, sin capital/interés/ISR artificiales; comisión con IVA agrupada registrada una sola vez.
- ISR ausente queda desconocido; total y neto también si hay meses con cobertura incompleta. Retención documentada parcial y cero explícito diferenciados.
- Cartera y cobranza observadas sin cobros acumulados o pérdidas automáticas; continuidad de efectivo/plataforma y anexo repetido con actividad de capital bloqueado, en ambos órdenes de importación.
- Moneda explícita/revisada y PDF protegido con contraseña transitoria; transacción, reintentos y evidencia por fila/componente reutilizados.
- Veinte pruebas de integración y una del núcleo con datos ficticios: pagos, IVA, retención, recompensas, diferencias, duplicados legítimos, versiones, rollback, diez instituciones y confirmación HTTP. Ningún movimiento personal confirmado.
- Manual, límites y decisiones actualizados; sin nuevas dependencias, servicios o pagos obligatorios.

### Verificación de importación de efectivo Doopla

- [521 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42304406900).
- Commit probado: 47b01d5df4a0e8d97b3c3c5d66df40591a29bada.
- Veinte pruebas de integración y una del núcleo cubren pago por componentes, IVA separado, recompensa, comisión agrupada, ISR ausente/cero/no nulo y cobertura parcial, cartera/cobranza observadas, anexos repetidos, pagos iguales legítimos, moneda, PDF protegido, versiones, rollback, meses fuera de orden, diez instituciones y confirmación HTTP.
- Suite local y JavaScript aprobados; ejecución remota completa sin omisiones. Pruebas ficticias y ningún movimiento personal confirmado.
- Código, manual y límites publicados; cartera contable por préstamo, contrapartidas, reinversión, declaración anual y confirmación desde imágenes pendientes.


## 2026-11-06 — Fintual: efectivo del portafolio y valuación observada

- Plan automático y confirmación de efectivo con compras/ventas, depósitos/retiros y comisión/IVA separados; origen de capital pendiente.
- Posiciones anterior/actual, costo, valuación, variación, porcentaje, pendientes e ISR informativo conservados como observaciones sin ingresos/cargos adicionales.
- Etiqueta explícita de efectivo del portafolio en plan y libro; retención/neto de efectivo desconocidos hasta acreditar atribución fiscal.
- Moneda documentada y PDF protegido con contraseña transitoria; quince pruebas nuevas sobre conceptos, impuestos informativos, gastos, vacíos, duplicados legítimos, versiones, rollback, once instituciones y confirmación HTTP.
- Muestra real comprobada solo mediante plan bloqueado por inconsistencia del valor inicial de cartera; ningún movimiento personal confirmado. Manual y límites publicados, sin nuevas dependencias o pagos.

### Verificación de importación de efectivo Fintual

- [536 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42307559452).
- Commit probado: 58b9e27060317cd73ac9f5183a03a245e7390407.
- Quince pruebas nuevas cubren efectivo único, compra/venta sin ganancia supuesta, ISR informativo sin cargo o cero ficticio, valuación/porcentaje observados, comisión/IVA, vacío explícito, diferencias/NaN/moneda, duplicados legítimos, meses fuera de orden, versiones, rollback, PDF protegido, once instituciones y confirmación HTTP.
- Suite local y JavaScript aprobados; ejecución remota completa sin omisiones. La muestra real se utilizó solo para verificar el bloqueo de inconsistencia en la composición del saldo inicial, con cero movimientos personales confirmados.
- Código y manual publicados; unidades/costo por lote, continuidad de posiciones, atribución fiscal y reinversión confirmada permanecen pendientes.


## 2026-11-06 — Alpaca: efectivo USD, dividendos y retención extranjera

- Plan automático y confirmación de efectivo USD con compras/ventas, dividendos/intereses, comisiones y retención extranjera separados; sin ISR mexicano supuesto ni conversión de monedas.
- Tipos de dividendo y retención extranjera en el núcleo, incluido cero extranjero explícito sin generar cero mexicano.
- Posiciones/costo/resultados, acumulados y operaciones conservados como observaciones; Memopost solo excluido con efecto monetario cero acreditado.
- Control de Holdings frente a cierre, Cost and Fees frente a comisiones, secciones y conceptos admitidos. PDF protegido con contraseña transitoria, sin guardarla.
- Diecisiete pruebas de integración y dos del núcleo con datos ficticios: ingreso/impuesto, compra/venta, gastos, acumulados, discrepancias, instrumentos no admitidos, Memopost, versiones, rollback, doce instituciones/USD-MXN y confirmación HTTP.
- Código y manual preparados sin nuevas dependencias, servicios o pagos obligatorios; ningún movimiento personal confirmado.

### Verificación de importación de efectivo Alpaca

- [555 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42311958286).
- Commit probado: 8cede6caf098577d5f17bea35cef04aadee9a356.
- Diecisiete pruebas de integración y dos del núcleo cubren efectivo USD único, dividendos/retención extranjera distintos de interés/ISR mexicano, compra/venta, comisiones y Fees sin duplicar, cero extranjero, valuación/acumulados, Holdings/cierre, moneda/instrumentos, Memopost, meses fuera de orden, versiones, rollback, contraseña transitoria, doce instituciones y confirmación HTTP.
- Suite local y JavaScript aprobados; ejecución remota completa sin omisiones. Pruebas ficticias y ningún movimiento personal confirmado.
- Código, manual y límites publicados; lotes/costo, ganancia realizada calculada, fiscalidad mexicana, conversión documentada y reinversiones permanecen pendientes.


## 2026-11-06 — Corrección de identidad: Fintual MXN/USD

- Por instrucción del titular, Alpaca deja de ser institución de registro y navegación; se conserva exclusivamente como custodio/perfil técnico de Fintual USD.
- Detección, selección manual, bandeja, plan y libro muestran Fintual. Nuevos documentos financieros guardan Fintual como institución; MXN/USD mantienen cuentas e importes separados.
- Compatibilidad con documentos/lotes previos sin reescribir originales o auditoría, alterar referencias financieras o duplicar movimientos. Catálogo sin institución independiente Alpaca.
- Ocho pruebas nuevas de identidad, selección, dos portafolios, registro en base, compatibilidad, agrupación y flujo HTTP; manuales y documentación corregidos.

### Verificación de identidad Fintual

- [563 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42316543597).
- Commit probado: 99ae699ce479e5bc67e304f0400bfaf1d5638991.
- Ocho pruebas nuevas verifican institución/candidatos/catálogo Fintual, selección del lector USD, registro financiero como Fintual, cuentas MXN/USD separadas, presentación compatible de documentos/lotes anteriores sin reescribir auditoría ni duplicar, agrupación y HTTP.
- Suite local y JavaScript aprobados; ejecución remota completa. Corrección limitada a identidad, presentación y compatibilidad; importes e impuestos sin cambios.


## 2026-11-06 — YoTePresto: apertura acreditada y desglose de cobro único

- Plan automático con revisión explícita del candidato de apertura de efectivo o enlace a cierre contiguo confirmado, sin confundir saldo global con efectivo.
- Pago único enlazado a préstamo preexistente: principal cotejado con cambio de saldo e interés/IVA mensuales, con ISR e IVA retenido separados y comisión con IVA una vez.
- Cartera/acumulados/atrasos observados, sin rendimientos o capital externo duplicados. Pagos/retenciones múltiples, cancelaciones y referencias ambiguas bloqueados.
- Revisión de apertura ligada a documento, versión y plan; moneda y contraseña temporal también admitidas. Transacción, reintentos, continuidad y fechas preservados.
- Catorce pruebas nuevas de apertura, componentes, controles, cero/ausencia ISR, meses en ambos órdenes, revisión/rollback y confirmación HTTP; datos exclusivamente ficticios.
- Manual y límites documentados; sin nuevas dependencias o pagos. Fintual sigue siendo la institución de sus portafolios MXN/USD.

### Verificación de importación YoTePresto

- [577 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42317499606).
- Commit probado: b6a2994ec8cac983305db10c704b1af745cc0236.
- Catorce pruebas nuevas cubren candidato de apertura sin aprobación automática, revisión ligada al plan/versión, valores inválidos, principal/pago único, interés/IVA/ISR/comisión, ambigüedades, cero/ausencia de retención, enlace contiguo, meses fuera de orden, solapamientos, moneda, rollback, contraseña y flujo HTTP.
- Suite local y JavaScript aprobados; ejecución remota completa. Documentos ficticios y ningún movimiento personal confirmado.
- Código y manual publicados. Pagos múltiples, cancelaciones, cartera contable, reinversión, fiscalidad anual y confirmación desde imágenes pendientes. Identidad Fintual MXN/USD preservada.


## 2026-11-06 — CETESdirecto: efectivo liquidado y cobros sin desglose

- Plan automático y confirmación de efectivo, compras, cobros e ISR; posiciones, precios, resultados y acumulados como observaciones.
- Amortización/venta como cobro de valores sin asignación de principal/interés, sin calcular capital desde valuación o duplicar el interés informado. Interés clasificado/neto desconocidos mientras falte asignación.
- Registro y liquidación separados; fecha efectiva de liquidación dentro del período. Folios con distintas operaciones y cobros iguales legítimos conservan evidencias.
- Moneda documentada y contraseña transitoria para PDF protegido; columnas, cierres y totales normalizados, transacción y reintentos existentes.
- Dieciocho pruebas de integración y una del núcleo: efectivo/valuación, cobros, interés/ISR período-acumulado, fechas, códigos, vacíos, duplicados, meses fuera de orden, versiones/rollback, HTTP y coexistencia sin alterar Fintual MXN/USD.
- Muestra real usada solo para verificar bloqueo por efectivo de resumen/detalle discordante, sin confirmar movimientos personales. Manual y límites documentados, sin nuevas dependencias o pagos.

### Verificación de importación de efectivo CETESdirecto

- [596 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42318251572).
- Commit probado: a121e77cab6a01f23312eee9f97c2365a1a25e4a.
- Dieciocho pruebas de integración y una del núcleo cubren cuenta de efectivo, cobros sin principal/interés supuestos, interés informado/clasificado, ISR período/acumulado, registro/liquidación, folios por código, venta, columnas, vacíos, operaciones iguales legítimas, meses fuera de orden, versiones, rollback, contraseña, HTTP y coexistencia con Fintual MXN/USD.
- Suite local y JavaScript aprobados; ejecución remota completa. Muestra real usada únicamente para comprobar el bloqueo de discrepancia entre efectivo del resumen y detalle; ningún movimiento personal confirmado.
- Código, manual y límites publicados. Desglose de cobros, títulos/costo por lote, continuidad de posiciones, reinversión y fiscalidad anual pendientes; Fintual mantiene su identidad corregida.


## 2026-11-06 — Cierre de pagos múltiples y cancelaciones YoTePresto

- Desglose revisado por fila para pagos y retenciones múltiples, con préstamo acreditado, sumas exactas y controles mensuales; sin prorrateos de agregados.
- Cancelaciones de préstamo/pago/comisión/retención enlazadas a originales del mismo documento o meses anteriores. Reversos de componentes exactos y protección contra reutilizar/corregir un original sin resolver evidencia.
- Tipos de reverso/devolución y netos coherentes de interés/IVA/ISR/comisión; devoluciones sin ingreso o capital externo ficticios. Originales/auditoría conservados.
- Continuidad global/efectivo/saldos y cambios de acumulados por préstamo, en ambos órdenes de meses. Ausencia explícita de movimientos distinguida de tabla ausente.
- Interfaz de revisión y selección de originales, con confirmación ligada a versión/hash y operación atómica. PDF protegido y revisiones de apertura/moneda compatibles; documentación reescrita alrededor del flujo completo.
- Treinta pruebas nuevas del flujo y tres del núcleo, exclusivamente ficticias; ningún movimiento personal confirmado. Sin nuevas dependencias o pagos, manteniendo Fintual MXN/USD.


### Verificación del cierre de pagos múltiples y cancelaciones YoTePresto

- [629 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42321231780).
- Commit probado: a2e54295eebec3af4ada6bf53beee703543cb023.
- Treinta pruebas nuevas de integración y tres del núcleo verifican pagos/retenciones múltiples, revisión por fila, cancelaciones de los cuatro tipos con originales actuales o históricos, compatibilidad con planes anteriores, componentes exactos, dobles reversos, cambios del original, continuidad en ambos órdenes, importes/préstamos inválidos, tablas vacías/ausentes, versiones, rollback, PDF protegido y HTTP.
- Suite local y JavaScript aprobados; ejecución remota completa. Datos de prueba ficticios y ningún movimiento personal confirmado.
- Código y manual publicados. Si el documento no acredita el desglose o el original, la aplicación solicita revisión o bloquea la confirmación; no inventa información. Cartera contable completa, reinversión automática, fiscalidad anual y confirmación financiera desde imágenes conservan sus límites documentados.


## 2026-11-06 — Evolución financiera por cuenta y período

- Consulta local de solo lectura sobre instantánea SQLite: historia cronológica por cuenta/moneda y fechas internas del documento, sin reconstruir meses ni sumar posiciones.
- Panel por categoría/institución/producto, filtro de cuenta, tablas de apertura/aportaciones/retiros/interés/ISR/neto/cierre y detalle con evidencia y componentes.
- Separación de capital externo, cashback, traspasos, reinversión, dividendos, impuesto extranjero, IVA, comisiones y cobros de valores sin desglose. Desconocido no equivale a cero; cancelaciones/devoluciones pueden producir netos negativos.
- Cierre calculado frente al documental, huecos contiguos, revisiones posteriores y movimientos fuera de cobertura visibles, sin ajustar o reescribir el libro.
- Diecisiete pruebas nuevas con datos ficticios; coexistencia de trece instituciones integradas y Fintual MXN/USD sin institución independiente del custodio. Sin dependencias o pagos nuevos. Manual EVOLUCION.md y plan actualizados.
- Verificación sintáctica JavaScript y flujo HTTP; validación visual en navegador pendiente porque el ejecutable Chromium no está disponible en este entorno. Ningún dato personal importado.

### Verificación de evolución financiera

- [646 pruebas aprobadas, sin omisiones](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42326357613).
- Commit probado: 6351a1c52db88f6e09b49e7d94ca1a92b02711d6.
- Diecisiete pruebas nuevas: anclas y traspasos sin capital duplicado, períodos fuera de orden/huecos, desconocido/cero, Fintual MXN/USD, cobros sin desglose, cancelaciones históricas, precisión decimal, revisiones dentro/fuera de período y cuenta, coexistencia de trece instituciones, lectura consistente y HTTP.
- Suite local y JavaScript aprobados; ejecución remota completa. No se modificaron datos personales. La revisión visual en navegador permanece pendiente por ausencia de Chromium en este entorno.


## 2026-11-06 — Nu: confirmación financiera con distribución acreditada

- Cuenta/Cajitas agregadas/garantía separadas, con revisión de aperturas y distribución de bruto/ISR ligada a documento, versión y plan. Globales registrados una vez al cierre por resumen, no como pagos diarios.
- Traspasos con dos patas documentales únicas; congelar/descongelar conserva observación neutral, sin capital externo, ingresos o reinversión ficticios.
- Controles de composición, tablas, signos, fechas, importes, conceptos, depósitos/gastos brutos, cierres y continuidad. Apertura contigua no asigna rendimientos no nulos automáticamente.
- PDF protegido con contraseña temporal, revisión de moneda, emisor histórico, confirmación atómica y evolución por producto. Sin saldos individuales inventados por Cajita ni nuevas dependencias/pagos.
- Diecinueve pruebas nuevas, exclusivamente ficticias; ningún movimiento personal importado. Manual IMPORTACION-NU.md, documentación y decisión D029 actualizados. Revisión visual de navegador pendiente por ausencia de Chromium en el entorno.

### Verificación local de importación Nu

- 665 pruebas aprobadas, sin omisiones, en la suite completa local; JavaScript sin errores sintácticos.
- Commit del código probado: 125c2ccb4bad74a72715f285a212e3e29eab4962.
- Diecinueve pruebas nuevas verifican separación de productos, desgloses explícitos, traspasos, reconocimiento al cierre, controles de filas/totales, monedas, revisiones/planes, historia, atomicidad, contraseñas y HTTP.
- Código y manual publicados en main. La consulta de Actions todavía no devuelve una ejecución para este commit; verificación remota pendiente, sin atribuirle el resultado local. Revisión visual en navegador también pendiente por ausencia de Chromium en el entorno.


## 2026-11-06 — Cierre del flujo Nu por Cajita individual

- La ejecución pendiente del incremento anterior ya aprobó: [665 pruebas en GitHub](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42327724619), commit 125c2ccb4bad74a72715f285a212e3e29eab4962.
- Desglose individual acreditado sustituye el agregado: cuenta por Cajita, incluso sin movimientos, con apertura/cierre/bruto/ISR y conciliación global e individual. Nombres normalizados, historia contigua, no omisión de Cajitas históricas ni mezcla automática de granularidades.
- Cashback explícito como aportación con origen, sin interés adicional; congelamientos como evidencia de liquidez, sin activo o reinversión duplicados.
- Doce pruebas adicionales y 677 pruebas locales aprobadas, sin omisiones; controles de JavaScript aprobados. Ningún dato personal importado.
- Chrome local no se pudo instalar: el destino de descarga entregó HTML en lugar del ZIP. Se incorpora comprobación automática de navegador en Actions con carga ficticia, revisión individual, confirmación, evolución y móvil; capturas de un día. Resultado remoto del nuevo incremento por verificar.
- Manuales, plan y decisión D030 actualizados; no se añadieron dependencias de pago ni servicios críticos externos.

### Verificación final del flujo Nu

- [677 pruebas aprobadas, sin omisiones, y flujo Chrome aprobado](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42329263937).
- Commit probado: c189fc4a1ab13e2fdbfbb3a63a74ae76b4a2884a.
- Treinta y una pruebas Nu entre integración de productos y Cajitas individuales; suite completa sin regresiones. JavaScript comprobado en CI.
- Chrome completó revisión individual desde la interfaz, confirmación financiera, evolución de tres cuentas sin agregado duplicado y comprobación de ancho móvil. Capturas ficticias de escritorio/móvil descargadas e inspeccionadas; fechas móviles mejoradas y limpieza del perfil Chrome corregida.
- Se cierran los pendientes de Actions y revisión visual anotados en incrementos anteriores. PDF/contraseña, distribución acreditada, saldos individuales revisados y cashback explícito listos dentro del formato conocido; la app conserva pendientes concretos cuando las fuentes no acreditan un dato.
- Sin importación personal ni nuevas dependencias operativas. No se amplía el alcance a fiscalidad anual, devengo contractual supuesto o confirmación financiera automática de OCR; se mantienen las reglas documentadas.


## 2026-11-06 — Conciliación de traspasos entre cuentas

- Candidatos elegibles en el libro, evidencia de origen/destino, acreditación de propiedad y plan antes de confirmar. Igual importe/unidad entre cuentas distintas; varias coincidencias no se resuelven automáticamente.
- Dos revisiones y acta en una transacción: misma reducción/aportación, fechas e importes intactos, sin movimientos/capital externo nuevos. Versiones, hash, idempotencia y reapertura.
- Evolución acepta la conciliación de origen acreditada sin falsa diferencia de efectivo; cambios financieros/evidencia posteriores señalan el vínculo para revisión. Lotes originales preservados.
- Once pruebas nuevas y 688 pruebas locales aprobadas, sin omisiones; JavaScript comprobado. Navegador CI ampliado a traspasos, además de Nu; capturas exclusivamente ficticias por un día.
- Manual TRASPASOS-ENTRE-CUENTAS.md y decisión D031. Sin datos personales, nuevas dependencias o pagos; conversiones, comisiones/tramos y conciliación uno a varios permanecen fuera del flujo de pareja completa.

### Verificación de traspasos entre cuentas

- [688 pruebas aprobadas, sin omisiones, y Chrome aprobado](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42330762816).
- Commit probado: 8ac3e6abbb6f96712845deade4dee4595668c8a6.
- Once pruebas nuevas cubren acreditación, compatibilidad, dos fechas/efectos conservados, exclusión de capital económico no transferible y evidencia cambiada, varias coincidencias, versiones/hash, rollback de ambas patas, idempotencia, reapertura, evolución y revisión posterior; HTTP incluido.
- Chrome comprobó selección, acreditación, plan, confirmación, evolución sin diferencias ficticias y ancho móvil; el flujo Nu también sigue aprobado. Capturas ficticias de escritorio/móvil inspeccionadas; tabla de vínculos móvil legible con desplazamiento interno.
- Procesos Chrome aislados y cierre de prueba robusto ante perfiles temporales ocupados. Código/manual publicados; ningún documento o movimiento personal importado. Sin dependencias o pagos operativos nuevos.


## 2026-11-06 — Registro revisado cripto BingX/Pionex

- Capturas con revisión por tipo, cuenta/subcuenta, ejecución/pago/bot, activos, importes y desplazamiento horario explícito. Imagen original visible; OCR solo propone campos y conserva sus alertas.
- Spot y rendimientos pagados con variaciones nativas; comisiones por activo conocido o desconocidas, sin saldo global/MXN/ISR inventados. Futuros, PnL/funding y resúmenes de bot observados sin sumar a spot.
- Identidad por fill/pago/instante de bot. Varias fotos compatibles añaden evidencia; orden con varios fills no se colapsa y un conflicto no sobrescribe. SQLite local, revisión/hash, transacción, rollback, idempotencia y reapertura.
- Nuevo panel Registro cripto por plataforma/cuenta/activo/tipo, fuentes accesibles y operaciones paginadas. Fuera del ledger de bancos; sin paquetes, APIs o pagos nuevos.
- Diecinueve pruebas nuevas, fuentes exclusivamente ficticias; ningún registro personal confirmado. Manual REGISTRO-CRIPTO.md y decisión D032. Comprobación Chrome añadida junto con Nu/traspasos; resultados remotos por verificar.


## 2026-11-07 — Verificación final del registro cripto

- [707 pruebas aprobadas, sin omisiones, y tres flujos Chrome aprobados](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/42381269241).
- Commit probado: 302c149cd3d4fcf5371d4591c6dfc29664a08334.
- Diecinueve pruebas nuevas del registro: identidad por ejecución/pago/resumen, foto adicional, cuentas/plataformas/unidades, desconocido/cero, precisión, fecha con desplazamiento, observaciones de futuros/bots, atomicidad, reintentos, versiones/hash y HTTP con imagen original.
- Chrome completó lectura de la captura original, revisión y confirmación spot, consulta por activo y ancho móvil, además de Nu y traspasos. Se inspeccionaron capturas ficticias de revisión, escritorio y móvil.
- Se corrigió la sincronización de la prueba de navegador: espera a que termine la confirmación visual antes de abrir Registro cripto. El fallo anterior no requería modificar los datos ni la contabilidad.
- Manual y código publicados. No se importaron operaciones personales. Las variaciones registradas siguen separadas de saldos completos, fiscalidad/costo por lote y contabilidad de futuros/wallets; no se inventan datos de esas etapas.


## 2026-12-01 — Continuidad para Codex local

- Instrucciones duraderas en AGENTS.md y estado/encargo en CODEX-CONTINUIDAD.md. Última base publicada y comprobaciones históricas identificadas por commit/ejecución, sin atribuirles una nueva prueba local.
- Borrador parcial de depósitos/retiros/wallets conservado como patch documental. No se aplica al código estable: faltan módulo de conciliación, API, interfaz y pruebas. Ninguna función nueva se declara terminada.
- El titular solicita acceso al PC mediante Codex local. La sesión remota no se ha conectado a su Windows ni ha cambiado su modelo o permisos. La selección de equipo/carpeta se realiza en la app del titular, una acción por vez.


## 2026-12-01 — Issue #2: primer avance en rama local

- Rama confirmada `codex-crypto-deposits-withdrawals`, iniciada desde `0d628fb`, checkout limpio al comenzar.
- Se implementa en SQLite local captura revisada de depósito/retiro con IDs de operación/evento separados del TXID, red, activo, fecha con desplazamiento, estado completado, principal exacto con base neto/bruto y fee explícita o desconocida. Identidad no depende solo de TXID.
- Wallet se elige expresamente solo para una imagen sin institución reconocida; sigue fuera del catálogo general y no se reclasifica BingX/Pionex. No consulta blockchain.
- Conciliación sugerida y confirmación atómica de pareja completa exigen propiedad acreditada, mismo activo/red/principal/base/TXID y patas no usadas. Variaciones de cuenta retienen principal y fee; `external_asset_changes` excluye solo principales enlazados. Fees permanecen separados por pata. Sin TXID, tramos, puentes o diferencia de principal bruto/neto permanece pendiente.
- Se añadieron pruebas sintéticas de depósito/retiro, fee desconocida, propiedad, incompatibilidad, reutilización y reapertura. Prueba directa independiente de Pillow/PDF confirmó canonicalización Decimal, enlace/reintento/reapertura, neutralidad del principal y fees distintas conservadas por pata.
- Verificación lograda: `py_compile`, `node --check` para `web/crypto.js`/`web/app.js`, `git diff --check`; ledger/storage 46 pruebas aprobadas. `python -m unittest discover -v`: 625 tests descubiertos, 359 errores por extras `PIL`/`pypdf` ausentes (no es una suite aprobada). Chrome no ejecutado por las mismas dependencias; Tesseract no está en PATH.
- Pendiente para cerrar issue: ejecutar con extras/Tesseract, resolver/testear balance bruto/neto cuando fee varía, mejorar panel para sugerencias y wallet, validar Chrome desktop/móvil y Actions, revisar diff completo y publicar solo evidencia/código ficticio. Ningún dato personal o documento financiero subido.


## 2026-12-01 — Issue #2: entorno local, suite y navegador

- Rama verificada: `codex-crypto-deposits-withdrawals`. `.venv` dentro del repositorio; Pillow 13.0.0 y pypdf 6.10.0 instalados allí, sin cambiar Python global. TLS de pip reparado con almacén de raíces Windows exportado a `.venv/windows-root-ca.pem`; verificación TLS permaneció habilitada. Se quitó `SSLKEYLOGFILE` solo del proceso de prueba porque su ruta interfería con OpenSSL.
- Se rastreó Tesseract en PATH, carpetas de instalación, LocalAppData y registro: no estaba instalado. Winget descargó el instalador UB Mannheim 5.4.0.20240606 y verificó SHA-256; Authenticode lo reportó fuera del periodo de validez del certificado. No se ejecutó ignorando esa verificación ni se cambiaron permisos. Por eso OCR real sigue bloqueado y la suite no está aprobada.
- `python -m unittest discover -v`: 714 pruebas, 3 fallas y 12 errores atribuibles a Tesseract ausente en comprobaciones/lecturas OCR reales. La base `302c149` tiene 707 métodos `test_*`; esta rama tiene 714: cinco casos cripto de libro y dos HTTP sintéticos nuevos. Las 625 iniciales no eran la suite completa: faltaban Pillow/pypdf, varios módulos de pruebas no se importaban y unittest contabilizó esos errores de importación. Con extras presentes se descubren las 714.
- Pruebas locales independientes: 22 casos `CryptoBookTests` aprobados; los dos HTTP nuevos de depósitos/retiros/confirmación y wallet con OCR sintético aprobados. No sustituye la prueba HTTP con OCR real, bloqueada por Tesseract.
- Chrome headless local comprobó spot previo, retiro, depósito, enlace con propiedad acreditada, comisiones, registro y ancho móvil. Aprobado con OCR sintético. Capturas ficticias `artifacts/cripto-desktop.png` y `artifacts/cripto-mobile.png` inspeccionadas; se ajustó el espacio del título del traspaso para que no se superponga con su tabla en móvil.
- `py_compile`, `node --check` (app.js, crypto.js, smoke), y `git diff --check` aprobados. Falta reinstalar Tesseract desde una distribución con firma vigente para reejecutar la suite completa y el HTTP OCR real. Mantener issue abierto y no fusionar hasta resolver y validar los límites bruto/neto/fee.


## 2026-12-01 — Issue #2: Tesseract local y suite completa

- Hora revisada antes de instalar: reloj local sincronizado por `time.windows.com`, sin aviso de salto; el equipo reportó `2026-12-01 23:35 -05:00` y UTC `2026-12-02 04:35Z`. El instalador antiguo UB Mannheim 5.4.0.20240606 (SHA-256 `C885FFF6998E0608BA4BB8AB51436E1C6775C2BAFC2559A19B423E18678B60C9`) no se ejecutó: Authenticode lo marcó `CERT_E_EXPIRED`; su sello decía 2024-06-06, posterior al vencimiento del certificado firmante de 2023. El certificado de sellado vigente no rescata una firma cuyo certificado de código ya había vencido al sellarse.
- En vez de relajar TLS, Authenticode o el reloj, se compiló Tesseract 5.5.5 del tag oficial GitHub verificado, commit `4292f6890aa86ef64eba32090358f40f69dd6d28`. No había clave pública del firmante local para repetir `git verify-tag`; GitHub presenta la firma del tag como verificada. MSYS2 2026-11-20 se verificó por SHA-256, Authenticode y firma GPG/fingerprint de upstream. Paquetes pacman mantuvieron firmas requeridas; para TLS se configuró curl con el almacén raíz confiable exportado de Windows. No se usó `trusted-host`, no se desactivó TLS y no se cambió Python global ni ACL/permisos de Windows.
- Tesseract y sus herramientas quedaron bajo `.venv` (ignorado por Git), compilado con Leptonica 1.87.0. Modelos locales `eng`/`spa` desde `tessdata_fast` commit `87416418657359cb625c412a48b6e1d6d41c29bd`; ejecución offline. `iniciar.bat` ahora prefiere el Python del venv y configura PATH/TESSDATA_PREFIX solo para la aplicación. Se añadió `tzdata==2026.6` a `requirements-image.txt` porque Windows no incluye la base IANA necesaria para `zoneinfo`; no toca configuración global.
- Resultado final: `python -m unittest discover -v` ejecutado con Tesseract 5.5.5 y modelos activos: **714 pruebas, OK**, 56.7 s. La base de 707 métodos en `302c149` más siete métodos nuevos de este incremento da 714. Los 625 descubrimientos anteriores ocurrieron sin extras PDF/imagen: módulos que no podían importarse por `pypdf`/Pillow redujeron los casos descubiertos y dejaron errores de importación; 625 no era una suite aprobada ni comparable a la base completa. La primera suite completa de 714 reveló un único error independiente de OCR (`ZoneInfo('UTC')` sin `tzdata`); tras fijar esa dependencia, caso aislado y suite completa pasaron.
- HTTP con OCR real local: captura de retiro completamente ficticia leída por Tesseract, extracción OCR comprobada por HTTP, revisión manual, plan hash, confirmación y registro validados. También se repitieron los dos flujos HTTP reales de OCR existentes.
- Chrome headless local: compra spot anterior, retiro, depósito, pareja sugerida y enlace confirmado; fees en patas, principal neutralizado y móvil sin desbordamiento. Capturas ficticias de escritorio/móvil inspeccionadas. `node tests/browser_crypto_smoke.js` y `git diff --check` aprobados.
- El OCR real se comprobó sobre una captura sintética local con Tesseract; la API HTTP sirvió el original PNG y completó plan/confirmación/registro usando OCR sintético de prueba. No se atribuye OCR real a la ruta HTTP de carga.
- Diferencia de descubrimiento histórica: 707 en `302c149`; el intento sin extras descubrió 625 por errores de importación de módulos que requieren Pillow/pypdf y no constituyó suite aprobada. Con extras instalados se descubrieron y aprobaron 720 (13 pruebas netas añadidas desde la base).
- Límites pendientes: transferencias por tramos/múltiples TXID, puentes/cambios de red, movimientos sin TXID, principal neto/bruto no reconciliable y clasificación automática de fees incluidas/deducidas siguen sin soporte y no se enlazan; no hay consulta blockchain ni saldos completos, custodia, fiscalidad ni PnL de derivados.
- Validación final local completada; pendiente publicar commit/PR y obtener Actions para el SHA final. Issue #2 permanece abierto; no se fusiona ni cierra. No se importaron ni publicaron documentos o datos financieros personales.


## 2026-12-02 — Revisión semántica final de depósitos/retiros

- Cada captura exige base `net`/`gross` y tratamiento de comisión `separate`/`included`/`unknown`. Solo `separate` produce efecto; comisión incluida/deducida o tratamiento desconocido queda pendiente, sin calcular el otro extremo. La comisión separada se conserva como cargo en la cuenta que la acredita. Si una fee cambia el principal recibido, las patas distintas no se sugieren ni enlazan.
- Una pareja compatible debe ser única. Varias patas con TXID/principal compatible ya no generan sugerencias ni se pueden confirmar arbitrariamente; API y Registro cripto detallan el motivo pendiente. Mismo ID de evento con contenido distinto no sobrescribe el registro existente.
- Pruebas ficticias nuevas: importe/red/activo/base/TXID incompatibles, comisión separada con principal bruto, comisión incluida/desconocida, principal alterado por fee, conflicto de identidad, candidatos ambiguos, plan obsoleto, rollback inducido después del INSERT, reintento tras reabrir SQLite, neutralidad del principal, comisiones por pata y caso HTTP ambiguo.
- Suite completa: **720 aprobadas en 58.4 s**, con Tesseract 5.5.5/Leptonica 1.87.0 y modelos `eng`/`spa`. `py_compile`, `node --check` y `git diff --check` aprobados.
- Chrome local: spot, depósitos/retiros, enlace único, fee por pata y caso incompatible visible como pendiente; móvil sin desbordamiento, capturas ficticias inspeccionadas. Flujos Nu y traspasos bancarios también pasan.
- Procedimiento con versiones/commits/huellas y TLS estricto en `docs/ENTORNO-TESSERACT-WINDOWS.md`. Herramientas, binarios y modelos siguen solo dentro de `.venv`.
- Commit inicial `238b3e1920fda30af453e7d248d4900f47975c94` publicado y validado por [Actions](https://github.com/D3ckardCain/MIS-FINANZAS-IA/actions/runs/46821604970): suite completa, JavaScript/Chrome y capturas ficticias aprobadas. PR #3 abierto y relacionado con #2. La edición de este registro requiere una ejecución final de Actions sobre el SHA actualizado.
- Issue #2 permanece abierto; no se fusiona ni cierra. No se importaron ni publicaron documentos ni datos financieros personales.

## 2026-12-02 — Traspasos propios cripto por tramos

- Desde `main` integrado en `d6e71c3` se creó `codex-crypto-transfer-tranches`. El selector presenta patas pendientes sin selección previa; exige marcar cada retiro/depósito y confirmar expresamente propiedad. Solo admite uno-a-varios o varios-a-uno, cuentas origen/destino distintas, activo/red/base compatibles, TXID por pata y totales Decimal exactamente iguales.
- Se añadieron planes con hash del estado, persistencia atómica SQLite, rollback, idempotencia tras reintento/reapertura y restricción única de reutilización entre grupos y enlaces simples. El resumen conserva fecha, evento, TXID y documentos por pata, excluye del cambio externo solo el principal y retiene las comisiones independientes.
- Pruebas ficticias: ambos sentidos uno-a-varios/varios-a-uno, monto con alta precisión, rechazo de suma distinta/red/activo/base/forma, falta de propiedad, plan obsoleto, rollback, retry e HTTP. Con Tesseract 5.5.5/Leptonica 1.87.0 y modelos `eng`/`spa`, `tests.test_crypto_book`: **41 aprobadas**. Una ejecución con PATH incompleto mostró dos errores HTTP; faltaban las DLL de `.venv/build/msys64/mingw64/bin`. Las pruebas HTTP aisladas y la repetición completa pasaron con las rutas corregidas.
- Chrome headless cripto: selección explícita, plan y confirmación de retiro más dos depósitos; escritorio/móvil sin overflow y capturas ficticias inspeccionadas. `py_compile`, `node --check` y `git diff --check` aprobados.
- Suite completa `python -m unittest discover -v`: **729 pruebas aprobadas en 60.6 s**, con extras y Tesseract configurados desde `.venv`. Base integrada: 720; el incremento añade nueve métodos de prueba (la aserción de reuso se agregó a un caso existente).
- Chrome fue repetido después del ajuste de interfaz: flujo cripto y selección/confirmación de tramos aprobados en escritorio/móvil; también smoke de Nu y traspasos bancarios. `py_compile`, `node --check` y `git diff --check` aprobados.
- Actions inicial sobre SHA `2b50ce8` pasó las 729 pruebas y falló en el paso conjunto de Chrome con timeout de 20 s, sin indicar qué smoke. Se elevó el timeout CDP a 60 s para Nu/traspasos/cripto y se añadieron marcas de etapa al workflow. Los tres smokes pasaron localmente; Actions aprobó esos cambios en `cffdc89` (run 46829819635).
- Fuera de alcance: puentes, conversiones, redes/activos distintos, montos/base neto-bruto distintos, diferencias no explicadas, comisiones incluidas/desconocidas y operaciones sin TXID. No hay lectura blockchain, saldo global ni prueba independiente de propiedad. Issue #2 sigue abierto; sin documentos/datos personales ni costo operativo.

## 2026-12-02 — Respuesta obsoleta al preparar tramos

- Hallazgo en PR #4: la selección podía cambiar mientras esperaba `group-plan`; una respuesta tardía restauraba el plan anterior y permitía confirmar patas distintas a las visibles.
- Se versionan cambios de selección y confirmación de propiedad; cada respuesta se descarta si la versión o el snapshot IDs/propiedad difieren. El plan preparado se vuelve a validar antes de confirmar y envía exclusivamente los IDs del snapshot verificado.
- Smoke Chrome añade respuesta HTTP retenida: inicia plan para retiro+A+B, cambia a retiro+A+C antes de liberar respuesta, verifica que no queda confirmación antigua, vuelve a preparar y confirma A+C. Aserta que B no aparece en payload/grupo conciliado.
- Validación: `tests.test_crypto_book` **41 OK**, `node --check`, `py_compile`, `git diff --check` y Chrome cripto desktop/móvil aprobados. Actions aprobó la corrección funcional en `f1afbee` (run 46831576673); hallazgo respondido y resuelto después de esa ejecución.
- Sincronización local bloqueada: `git add finanzas/web/crypto.js tests/browser_crypto_smoke.js tests/browser_crypto_fixture.py docs/REGISTRO-CRIPTO.md docs/DECISIONES.md docs/AVANCES.md` devolvió `fatal: Unable to create 'C:/Users/sando/source/repos/MIS-FINANZAS-IA/.git/index.lock': Permission denied`. No se cambiaron permisos. Diff de trabajo completo preservado en `.venv/local-patches/crypto-transfer-tranches-sync.patch`; publicación remota completada vía GitHub API.
- PR #4 e issue #2 siguen abiertos; no se fusiona ni cierra. Casos no soportados quedan explícitos.


## 2026-12-02 — Fees cripto y transferencias internas sin TXID (trabajo local)

- Checkout verificado tras PR #4: rama `codex-crypto-transfer-tranches`, limpia, HEAD `633858d`; el remoto `main` es `72cf100cd28b1509e3af268ac794584dea9099d1`. Se renombró la rama de trabajo a `codex/crypto-fees-reconciliation`; el cambio afecta solo ref local. No se modificaron permisos.
- El sistema conserva además del principal `amount_sent`, `amount_received`, `fee_payer` y `transfer_reference`; unknown sigue `null`. Solo concilia una fee incluida pagada por remitente, mismo activo y diferencia exacta Decimal. Variaciones por cuenta se preservan y cambio global excluye principales, reinsertando la comisión acreditada. Fees en otra unidad y casos contradictorios siguen pendientes.
- Traslado sin TXID: pareja seleccionada manualmente, ambas patas con referencia idéntica, propiedad declarada, plan hash/version, botón de confirmación protegido; no se sugieren enlaces por fecha/importe o referencia. Vista previa permite abrir evidencia y muestra cuenta, principal, fee y neutralidad.
- Pruebas de libro cripto: **41 OK**; API HTTP de fee explicativa y traslado interno sin TXID aprobada. Suite completa final: **736 pruebas OK en 70.5 s**. `node --check finanzas/web/crypto.js` y `node --check tests/browser_crypto_smoke.js` OK. Falta repetir HTTP con PATH/TESSDATA local; la primera ejecución sin entorno arrojó HTTP 404 por OCR no activo. No es un fallo del endpoint: la respuesta fue `El documento no es una imagen.`
- Chrome desktop/móvil con patas ficticias y traslado sin TXID por referencia manual aprobado; preview incluye cantidades, fees/evidencia y neutralidad. Validación local final completada; Actions del SHA publicado quedan pendientes. Fees en activos distintos y referencias/evidencia internas sin clave compartida siguen sin soporte explícito.
- PR #4 se fusionó en `main` como `72cf100`; el inicio de app mostró el proceso/listener, pero la petición local no respondió en el sandbox. Checkout no se pudo sincronizar por los bloqueos Git/network previamente registrados. Issue #2 permanece abierto; no se cierra hasta validar y resolver los límites listados.


## 2026-12-02 — Procedencia uniforme de términos y estimaciones

- Inventario: Hey conserva contratos (apertura/vencimiento, tasa, GAT, comisión) y propuestas de renovación con cuatro filas fuente en estado candidato; SuperTasas conserva posiciones, tasa/GAT y proyecciones; el ledger ya distingue reinversión vinculada de capital externo.
- Hey/SuperTasas ahora presentan localizador del documento, fecha de observación, fechas contractuales publicadas, tasa como observación, proyección como estimación y campos desconocidos para rendimiento realizado/reinversión. Contradicciones de fechas quedan visibles sin declarar vigencia válida.
- Pruebas afectadas: 40 OK. Suite completa: 739 OK en 67.9 s (736 base + 3 nuevas). `node --check`, `py_compile`, `git diff --check` OK. Chrome real con datos ficticios: Nu, traspasos y cripto desktop/móvil OK. No hay fixture visual dedicado de términos Hey/SuperTasas.
- Sin recalcular períodos históricos ni añadir condiciones comerciales sin fuente oficial fechada. Pendientes: escalones, topes, elegibilidad y vigencias externas históricas; revisión de reinversiones entre instituciones.


## 2026-12-02 — Catálogo local fechado de tasas SuperTasas Empresarial

- Se consultó la ficha pública oficial de Crediclub, folleto de abril 2026, página 16. Se documentaron tasas, GAT, plazos/frecuencia, mínimo, máximo por cliente y vigencia 01–30 abril 2026. Segmento publicado: persona moral.
- Nuevo catálogo sin llamadas de red en ejecución, API local protegida y vista de escritorio/móvil. Tarjetas legibles muestran tasas, GAT, plazo/frecuencia, topes y fuente. La resolución interna requiere fecha, producto/segmento, plazo/frecuencia, importe y saldo global explícitos; fuera de vigencia/segmento/tope no hay fallback. Frecuencia omitida por la fuente permanece desconocida, sin inferir pago al vencimiento. Sin cálculo ni asociación automática a cuenta.
- Pruebas de condiciones/API: 7 nuevas; 47 afectadas OK. Suite completa: 746 OK en 68.8 s (739 base + 7). La primera ejecución tuvo un `ConnectionResetError` local en HTTP; la repetición completa inmediata pasó. `node --check`, `py_compile`, `git diff --check` OK. Chrome real: vista de tasas móvil/escritorio, Nu, traspasos y cripto aprobados con fixtures ficticios. Actions run 46846220318 aprobó el SHA `6f22b264d8ab63648c7876db4cafe6334735fb24`; se repetirá para el SHA documental final.
- Fuente directa, interpretación y límites en `docs/FUENTES-TASAS.md`. Tasas no se trasladan a persona física ni a fechas no cubiertas.


## 2026-12-02 — SuperTasas persona física segmentada

- Se añadió la ficha oficial de abril 2026, página 15, como producto/segmento distinto de persona moral (p.16). Mismos plazos, tasas y GAT publicados; tope separado MXN 5,000,000 frente a MXN 8,000,000 empresarial, mínimo MXN 1 y requisitos publicados explícitos.
- La advertencia sobre corresponsales se conserva como posibilidad de comisión adicional para persona física, sin importe ni cargo inferido. Requisitos no demuestran elegibilidad ni contratación. Sin extrapolación temporal, cálculo de intereses/ISR ni aplicación automática.
- Pruebas afectadas: 20 OK; suite completa: 747 OK en 73.3 s. Chrome catálogo en escritorio/móvil, Nu, traspasos y cripto; `node --check`, `py_compile`, `git diff --check` OK. Artefactos solo sintéticos y locales.
- Fuente: https://supertasas.com/costosycomisiones-04-26.pdf#page=15. PR y Actions del SHA final pendientes; issue #2 permanece abierto.


## 2026-12-02 — Confirmación explícita de reinversión Hey

- Hey detectaba una candidata con cuatro filas de la misma fecha, pero hasta ahora solo la mostraba pendiente. Se añade selección/revisión por propuesta, contratos, fecha, importe y referencias de evidencia.
- Solo confirma si principal devuelto + interés pagado - ISR retenido coincide exactamente con apertura. Se enlazan solo devolución de principal y nueva apertura; interés cobrado e ISR siguen separados. Hash liga la selección y versión local descarta respuestas HTTP obsoletas; la prueba Chrome retrasa la respuesta y cambia la casilla antes de liberarla. La confirmación mantiene atomicidad/rollback/idempotencia.
- El ledger admite la pareja de reinversión dentro de la misma cuenta/producto con importes distintos después de la revisión especializada; no cambian las reglas de transferencias propias.
- Suite: 751/751 en 71.7 s; 61 pruebas afectadas; Chrome Hey desktop/móvil con revisión visual, y smokes Nu/traspasos/cripto desktop/móvil. node --check, py_compile, git diff --check OK. Datos/capturas sintéticos locales.
- Pendiente Actions para el SHA del PR; otros formatos/productos de reinversión siguen fuera.

## 2026-12-02 — Comisiones cripto en otro activo

- Incremento reconstruido desde `origin/main` SHA `9aa0c52e68cf47835106af430da0ed77a7750b9e`; cambios funcionales aplicados como delta acotado. Se preservaron intactos el checkout principal y `codex/recovery-checkout-20261202`.
- La fee separada requiere activo, cuenta y referencia; afecta solo esa cuenta y activo. Referencias repetidas bloquean cargos duplicados; las fees de plataforma/terceros no se cargan al usuario. Campos nuevos ausentes en operaciones antiguas equivalen a desconocido para comparar identidad y permiten añadir evidencia idempotente.
- Validación local: suite completa **757/757 en 82.6 s**; módulo cripto/API **54/54 en 12.3 s**, incluye OCR HTTP real; Chrome cripto desktop/móvil, `py_compile`, `node --check` y `git diff --check` aprobados.
- Entorno local: Python 3.11.9, SQLite 3.45.1, Pillow 13.0.0, pypdf 6.10.0, Tesseract 5.5.5/Leptonica 1.87.0 con modelos `eng`/`spa`; versión e instalación local reproducible en `ENTORNO-TESSERACT-WINDOWS.md`.
- Datos y capturas de pruebas son ficticios/locales; no se subieron documentos ni datos personales. Pending: Actions y revisión del SHA final del PR; issue #2 abierto. Puentes, conversiones, pagadores externos no modelados y balances completos permanecen fuera/pendientes.


## 2026-12-02 — Correcciones de revisión para comisiones cripto

- Se atendieron tres hallazgos P2: las fees en otro activo no justifican diferencias de principal enviado/recibido cuando ambos son conocidos; la revisión de parejas y tramos muestra la cuenta efectiva por efecto y la cuenta/ref de cargo; cuenta y referencia de cargo se rechazan con fees de tratamiento incluido/desconocido.
- Regresiones para principal contradictorio y cuenta incompatible con fee incluida. Smoke Chrome comprueba cuenta efectiva, cuenta y referencia antes de confirmar pareja y tramo.
- Suite completa local: **757/757 en 78.372 s**; libro/API cripto: **54/54 en 12.155 s**, incluye OCR HTTP real. Chrome cripto escritorio/móvil, `node --check`, `py_compile` y `git diff --check` aprobados en clon de trabajo limpio, fixtures ficticios.
- Entorno: Python 3.11.9, SQLite 3.45.1, Pillow 13.0.0, pypdf 6.10.0, Tesseract 5.5.5, Leptonica 1.87.0 y modelos `eng`/`spa`; guía en `docs/ENTORNO-TESSERACT-WINDOWS.md`.
- Actions y nueva revisión del SHA final pendientes. Issue #2 permanece abierto; PR #12 sustituido. Checkout `main` y recuperación preservados. No se publicaron datos personales.



## 2026-12-02 — Comisiones cripto externas en otro activo

- Incremento desde `main` `8a7e6361495be7c7034023ea40175d24c26d0d16`, en rama separada `codex/crypto-external-paid-fees`; checkout `main` y rama de recuperación permanecen intactos.
- Comisiones en activo distinto pagadas expresamente por plataforma/tercero requieren tratamiento separado y referencia única; se preservan como metadatos/evidencia, sin `fee_account` ni efecto a cargo del usuario. Principal mantiene conciliación propia exacta y neutral; fee no puede cuadrar discrepancias. Payer incierto, referencia ausente o conflicto permanece bloqueado.
- La revisión de registro y traspaso muestra pagador/referencia y “sin débito en cuenta propia”; el selector incorpora “Tercero”. Pruebas de aceptación/rechazo, conciliación/reapertura/idempotencia/duplicado y Chrome desktop/móvil son ficticias.
- Validación local: `python -m unittest discover -v` **761/761 en 83.9 s**; `tests.test_crypto_book` **58/58 en 13.3 s**, con OCR HTTP real. Chrome cripto desktop/móvil pasó revisión de pagador externo, cuenta propia oculta, enlace confirmado y neutralidad de principal. `py_compile`, `node --check` (crypto.js y smoke), y `git diff --check` aprobados.
- Arranque de `main` `8a7e6361495be7c7034023ea40175d24c26d0d16`: `iniciar.bat` aislado HTTP 200; título correcto; `finally` cerró solo procesos de prueba, restauró entorno y eliminó carpeta temporal.
- Issue #2 permanece abierto. Límites: puentes, conversiones, discrepancias no explicadas y pagador/propiedad sin evidencia explícita; Actions/revisión remotos y SHA final se registrarán cuando concluyan.
## 2026-12-02 — Revisión Fondeadora Bóveda/Apartados

- Base de trabajo verificada: `main` `fb0c468ebcee46714d82358c4bbc022d7e37a2df`; rama remota `codex/fondeadora-vault-apartados`. La creación de rama local en el checkout principal fue bloqueada por `.git/refs/heads/...lock: Permission denied`; no se cambiaron permisos. Implementación en copia aislada del mismo proyecto, sin copiar `.venv`, bases u originales.
- Inventario de muestras: solo fixtures sintéticos de cuenta operativa/reporte; ningún PDF/imagen personal ni fixture descargable de Bóveda. La ayuda oficial indica que el saldo y movimientos se consultan dentro de la aplicación, pero no publica una plantilla de estado. No se adoptan tasas actuales como evidencia histórica.
- Añadida revisión manual PDF/imagen con cita/localizador contrastados al original/OCR local, producto y período explícitos, declaración de titularidad y revisión completa. Principal se conserva con origen desconocido; rendimiento bruto e ISR separados únicamente con filas/totales evidenciados y ecuación Decimal exacta. Incompletos, conflictos, falta de moneda/referencia o conceptos no soportados quedan pendientes. El archivo operativo mantiene su comportamiento previo.
- La revisión automatizada del primer HEAD del PR #15 (`725e3cca68dfe6eb058921a6db0155b3db7613dc`) encontró tres casos: monedas contradictorias aceptadas, revisión/citas no versionadas en el plan y débitos impresos negativos no importables. Correcciones y regresiones añadidas: otra moneda en el documento bloquea MXN, se guardan y hashean citas/referencia/declaraciones, y solo retiros/retenciones explícitos normalizan signo a magnitud positiva.
- Validación local tras las correcciones: `python -m unittest discover -q` **776/776**; Fondeadora/conciliación **44/44**. Chrome real, escritorio/móvil, pasó confirmación y edición invalidante; JS y OCR real con Tesseract aprobados. En la suite un test HTTP de origen tuvo un fallo intermitente en una ejecución anterior; aislado y en la repetición pasó. Una ejecución completa tardó 203.8 s y pasó.
- Pendiente publicar el nuevo HEAD corregido y volver a obtener Actions/revisión para ese SHA exacto. PR #15 sustituye el HEAD previo; issue #2 permanece abierto y no se fusiona.

### Revisión posterior del PR #15

- Codex revisó el HEAD `8df3a8c6433f4b67d08fe856d471699190b315b9` y encontró: identidad duplicable por etiqueta transcrita, filas añadidas imposibles de quitar y límite HTTP 8 KiB insuficiente para meses completos. Corregido localmente: identidad por referencia + etiqueta acreditada normalizada; quitar fila invalida revisión/plan; plan/confirmación permiten hasta 2 MiB de JSON con demás límites conservados.
- Regresiones locales: producto abreviado/extendido mantiene la identidad; navegador añade y quita una fila sin dejar plan confirmable; HTTP prepara y confirma 62 filas con solicitud >8 KiB. Fondeadora/conciliación **46/46**; Chrome desktop/móvil y JavaScript aprobados. Suite completa **778/778 en 218.8 s**. Publicar el nuevo HEAD y volver a esperar Actions/revisión para el SHA exacto.

### Segundo ciclo de hallazgos — 2026-12-03

- Hallazgo de totales: una línea de movimiento individual no puede citarse como total bruto ni ISR. Regresión ficticia con apertura 100, rendimiento publicado 10, omisión de rendimiento 5 y retiro omitido 5 deja cierre aparente 104; la cita individual ahora mantiene el plan pendiente pese a la igualdad accidental. Cita individual de ISR también rechazada.
- Hallazgo de varios productos: la clave documental única descartaba el Apartado después de confirmar Bóveda desde el mismo original. Se habilitó confirmación secuencial por producto/período, manteniendo un lote auditable por documento con evidencia y plan hashes de cada producto, períodos independientes, reintentos idempotentes y rollback limitado al intento nuevo. Las pruebas verifican Bóveda + Apartado, una fuente única, ocho movimientos, un documento, dos reintentos duplicados y rollback que preserva la primera importación.
- Manual actualizado con los pasos para volver al mismo original, los términos que acreditan agregados y los límites. Se añadieron dos hallazgos de decisión D044.
- Validación local: `python -m unittest tests.test_fondeadora_vault -q` **20/20**; suite completa `python -m unittest discover -q` **781/781 en 106.1 s**, Tesseract local real; `node --check` y Chrome real desktop/móvil aprobaron completar Bóveda y Apartado desde un mismo PDF sintético. Sin documentos personales.
- Publicación del SHA y Actions/revisión automatizada del nuevo HEAD pendientes. Issue #2 permanece abierto; PR #15 no se fusiona.


## Hey desde imagen OCR — issue #65 (en desarrollo)

Rama remota `codex/hey-image-import-20261205`, creada desde el `main` verificado `ba13dc8ab1c1454be88c3ddd396fb760310882a1`. Se trabaja en la copia aislada `_codex-hey-image-work`; el checkout principal y las carpetas/ZIP `_codex-*` no se modificaron.

El incremento habilita el camino financiero Hey desde una imagen completa del layout soportado: reconstrucción de columnas mediante coordenadas OCR, confianza mínima 85, identidad y evidencia del original/hash preservadas, evidencia por fila, plan auditable, confirmación atómica, idempotencia y reintento tras rollback. Pruebas nuevas cubren OCR real Tesseract con fixture sintético, baja confianza segura y rollback/reintento. El smoke Chrome confirma vista, original, evidencia, auditoría y dimensiones escritorio/móvil.

Validación local en copia aislada: suite completa 867/867; pruebas `tests.test_book_hey_image` 3/3 con Tesseract real; `node --check` aprobado; Chrome Hey imagen, reinversión y cobertura por períodos aprobados en escritorio/móvil. Tesseract local 5.5.5/Leptonica 1.87.0, modelos `eng`/`spa`; procedimiento en `docs/ENTORNO-TESSERACT-WINDOWS.md`. El código está publicado en PR #65 desde `codex/hey-image-import-20261205`. HEAD funcional `9059bd156867e0eb61b327da3a1d0988ff9145ba`: Actions #321 aprobó suite y flujos Chrome; revisión Codex del mismo SHA sin hallazgos importantes. El hallazgo de conciliación OCR se corrigió y su hilo quedó resuelto. Esta nota actualiza continuidad; PR abierto y sin fusionar.

Límites: una imagen completa del formato reconocido; parcial/multipágina, OCR <85, discrepancias, comisiones no mapeadas y evidencias ambiguas quedan pendientes. Sin documentos personales ni cambios al checkout principal.

## 2026-12-06 — Plata OCR con varias cuentas Ahorro Flexible

- Rama remota `codex/plata-multi-clabe-image-20261206`, desde `main` `1096b9827cbdddc01146a6cbce2d6e14d5552b4b`; issue #70 abierto. No se sincronizó ni sobrescribió el worktree histórico.
- El OCR de Plata se deriva ahora a `PlataReader`, para que el plan financiero reciba un `PlataPreview` con sus cuentas por CLABE en lugar de una vista documental genérica. Cada bloque OCR acredita sus campos en la CLABE exacta y el total agregado; cada movimiento conserva su línea. Baja confianza, ambigüedad o diferencia bloquean el lote.
- Validación local (Windows, procesamiento ficticio): 12/12 pruebas Plata imagen/intake; Chrome headless de Plata multi-CLABE aprobó escritorio/móvil, evidencia original, citas por cuenta, agregado, confirmación y auditoría; node --check y py_compile aprobados. Suite completa: 880 ejecutadas, 877 OK, con 2 fallos/errores dependientes de OCR Hey por confianza baja y 1 reset de conexión HTTP Fondeadora; el caso HTTP Fondeadora pasó aislado, mientras que los 2 casos Hey se reprodujeron aislados. Tesseract 5.4.0/Leptonica 1.84.1, modelos locales eng/spa/osd; Python 3.11.9, Pillow 13.0.0 y pypdf 6.10.0. Actions para el SHA final aún pendiente.
- Los casos de Hey/Fondeadora señalados no están en los archivos de este incremento. El HTTP Fondeadora pasó aislado; los dos errores Hey se reprodujeron aislados con este Tesseract local. No se modificaron los umbrales ni se cambiaron Tesseract/reloj/certificados.
- Solo fixtures ficticios; cero dependencias/servicios de pago y ningún documento privado publicado. Actions y revisión del SHA final pendientes.
# 2026-12-06 — Plata Crédito, validación local

- El libro de pasivo está separado de efectivo e inversiones. Revisa PDF/imagen, fechas de operación y aplicación, MXN publicado, conceptos/totales con cita literal y ecuación Decimal; los planes guardan hash/versión, confirman atómicamente y bloquean solapes. Rollback, reintento e idempotencia cubiertos.
- El vínculo manual de un pago con un retiro MXN conserva ambas evidencias y requiere importe exacto, titularidad y relación declaradas. No cambia saldos ni principal; no empareja por fecha/importe.
- La regresión Chrome fuerza clasificación expresa cuando el lector devuelve “sin clasificar”; también cubre respuesta obsoleta, importación, vínculo y móvil. Pruebas Plata/Crédito/intake: 43/43; Chrome aprobado en escritorio y móvil; Tesseract real local pasó con una imagen sintética; `node --check` aprobado.
- Suite completa final: 929 pruebas; 927 pasan. Quedan dos problemas locales ajenos al cambio, reproducidos en Hey con Tesseract 5.4.0: una confianza OCR bajo el umbral 85 y el test que después intenta usar un `plan_hash` ausente. Los resets HTTP de la ejecución previa pasaron aislados y en esta suite. No se cambiaron umbrales; entorno reproducible en `ENTORNO-TESSERACT-WINDOWS.md`.
- El lector reconoce el formato de las muestras locales; filas ambiguas requieren revisión explícita. No se importaron al ledger ni se copiaron/publicaron muestras personales. Escaneos reales y otros layouts, varias tarjetas, pagos fraccionados, moneda extranjera, conversión y MSI siguen pendientes.
- Base verificada con `git fetch origin main`: `9935d535011b3bcb4b2e203a7651a324546e2bdc`; seguimiento en issue #86. Cambios locales todavía sin commit/PR; Actions y revisión remotas pendientes.

## Plata Crédito — correcciones a revisión automática del PR #87

La revisión encontró cuatro riesgos en el primer HEAD: importe/fechas/descripción no ligados a la fila citada; filas compensadas omitibles; reutilización de patas reportada como duplicado; y vínculos que no se invalidaban cuando cambiaba el retiro. En la rama `codex/plata-credit-import-20261206` se corrigió la comprobación contra cada fila original, se exige cobertura sin repetir de todas las filas reconocidas y se concilian también los totales adicionales. Idempotencia ahora requiere las dos patas y el hash original. Un retiro corregido vuelve el vínculo pendiente, deja de contarse como conciliado y la UI mantiene visibles el motivo y las evidencias para abrir.

Regresiones nuevas incluyen importe/fechas alteradas, cita duplicada, interés/devolución omitidos que se compensan, pata reutilizada, hash idempotente y retiro corregido. `tests.test_plata_credit tests.test_plata_intake tests.test_book_plata`: 47/47; Chrome Plata Crédito real: escritorio/móvil, importación, respuesta obsoleta, vínculo y visualización de vínculo pendiente aprobados. Suite local: 933 ejecutadas, 930 aprobadas; 1 fallo de confianza OCR Hey con Tesseract Windows 5.4.0 y 2 errores de conexión HTTP durante ejecución concurrente; `tests.test_intake` y el caso HTTP Fondeadora >8 KiB aprobaron aislados. El Actions previo (SHA `a98017c09b70c6c4af7fcdebf578b40b67e718d6`) pasó suite, pero falló el Chrome de Fondeadora Bóveda/Apartados, ajeno a este cambio. Nuevo commit, Actions y revisión siguen pendientes.

El lector solo puede probar cobertura de filas que reconoce en el layout; filas no parseadas, escaneos distintos, varias tarjetas, moneda extranjera/conversión, pagos fraccionados, MSI y disputas/cancelaciones no modeladas continúan sin confirmar. No se importaron/publicaron documentos personales. Issue #86 continúa abierto.

Actions #427 quedó rojo en el smoke Fondeadora porque, tras reabrir el original confirmado, la prueba intentaba preparar el segundo producto sin volver a seleccionar la pestaña Inversiones. Se añadió la selección explícita de la vista; `node tests/browser_fondeadora_smoke.js` pasó en Chrome local, con ambos productos, cuenta operativa, conciliación de principal y escritorio/móvil. Este cambio solo corrige la secuencia de la prueba; no modifica la lógica de Fondeadora. Suite remota sí pasó en #427. Nuevo commit y Actions del SHA final pendientes.
# 2026-12-07 — Plata Crédito: pagos parciales agrupados

- Una tarjeta MXN ahora admite vincular manualmente un pago con hasta diez retiros de débito cuando la suma Decimal coincide exactamente. Cada pata mantiene fecha, cuenta, cita y evidencia.
- Importación: patas seleccionadas explícitamente; sin sugerencias basadas solo en fecha/importe. El grupo es atómico, idempotente, versionado y no reutiliza pagos ni retiros. Corregir cualquiera de los retiros invalida el grupo completo; el vínculo no cambia el ledger ni el principal.
- Dirigidas: 52/52 Plata Crédito/Plata/intake; Chrome real escritorio/móvil para dos retiros y respuesta obsoleta; JS, compilación Python y diff check aprobados. Suite completa: 936/938; fallan solo 1 OCR Hey por confianza baja y un error plan_hash derivado del rechazo. El reset HTTP de Fondeadora no se reprodujo. No se modificaron esas áreas.
- Base main c56a280341e70cd073b283ebde063a5a33834da4. Rama remota creada mediante API desde ese SHA porque Git local denegó la creación del branch (HEAD.lock: Permission denied); código conservado en _codex-plata-split-work. Actions/revisión del SHA final y PR pendientes. Issue #86 abierto.
- Sin datos personales. Límites: varias tarjetas, conversión/moneda extranjera, más de diez patas, relación de varios pagos de tarjeta al grupo, MSI y disputas/cancelaciones.
