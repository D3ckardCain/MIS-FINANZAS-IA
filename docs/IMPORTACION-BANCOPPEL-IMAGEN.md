# BanCoppel desde imagen OCR local

La importación financiera admite un estado de débito completo del diseño cubierto, guardado como una sola imagen. El procesamiento usa Tesseract local. El original, su hash y las citas OCR se conservan en el plan y la auditoría.

La vista de inversiones conserva la extracción documental general y muestra observaciones para revisión; este incremento financiero confirma únicamente la vista de débito.

## Revisión

1. Sube una imagen nítida del estado completo y abre el documento BanCoppel.
2. Consulta el original y las alertas OCR. Revisa institución, moneda, cuenta y CLABE, período, signos, conceptos, saldos y totales publicados.
3. Prepara el plan. Cada movimiento enlaza a su línea OCR; el resumen y sus totales quedan disponibles para contrastarlos con el detalle.
4. Confirma solo cuando la identidad esté acreditada, el detalle concilie con el saldo final y todos los totales coincidan exactamente.
5. Reabre el lote confirmado para verificar evidencias y hash. Repetir la confirmación no duplica movimientos.

Los importes usan Decimal y las fechas proceden del estado. La cuenta conserva su identidad histórica, contrastada con la CLABE completa. El saldo inicial es una ancla documental, no una aportación. SPEI, efectivo y traspasos mantienen su origen pendiente; no se atribuye capital externo ni contraparte propia por coincidencia de fecha o importe. El interés se registra desde su fila explícita y comisiones e IVA se cargan una vez desde las líneas acreditadas.

La confirmación es atómica: un fallo no deja movimientos parciales y permite reintentar con el mismo original. El análisis ocurre en el dispositivo; no se conecta con cuentas financieras ni servicios de pago.

## Límites

Se mantienen pendientes las imágenes parciales o multipágina, diseños distintos, OCR bajo confianza 85, identidad, período o moneda ambiguos, CLABE ausente o contradictoria, totales no acreditados o discordantes, retenciones sin desglose, movimientos sin dirección, importe o concepto reconocibles, cargos sin detalle y diferencias inexplicadas. El original y sus alertas permanecen disponibles; no se crean ajustes para cuadrar. La cobertura sintética no certifica todos los estados reales BanCoppel.

## Reproducción local

Tesseract 5.5.5 con modelos `eng` y `spa` se ejecuta localmente. La preparación del entorno puede necesitar descargas; el OCR instalado funciona sin conexión. Asegura que el binario OCR, su runtime local y los modelos estén visibles para el proceso que inicia la aplicación.

Desde la raíz del proyecto, ejecuta `python -m unittest discover -v` para la suite completa. El workflow del repositorio también valida JavaScript y la confirmación visual en Chrome de escritorio y móvil, con datos ficticios.