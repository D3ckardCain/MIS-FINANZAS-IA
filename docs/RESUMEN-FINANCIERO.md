# Resumen financiero

Al iniciar, la app muestra cierres documentales confirmados agrupados por moneda. La tabla permite revisar cada institución, cuenta/producto, corte, saldo, saldo en productos de inversión, aportaciones y retiros con origen externo identificado, rendimientos, retenciones y cargos.

## Cómo leer las cifras

- **Últimos saldos importados:** suma los cierres más recientes de las cuentas incluidas en esa moneda. Es el último corte de documentos confirmados, no un saldo bancario en tiempo real.
- **Saldo en productos de inversión:** cierres de productos identificados como inversión. Excluye efectivo de fondos, garantías y el agregado Nu cuando ya se muestran Cajitas individuales.
- **Aportaciones externas:** aportaciones y cashback con origen clasificado, de períodos conciliados. No suma traspasos propios ni reinversiones.
- **Retiros externos:** retiros cuyo origen está clasificado como externo; movimientos con origen desconocido quedan fuera del total y visibles en el Libro financiero.
- **Rendimientos registrados:** interés, dividendos y recompensas clasificados. La etiqueta indica cuando la suma es parcial. ISR y retenciones no se descuentan otra vez del rendimiento.
- **Cargos/comisiones:** comisiones e IVA cargados que el libro reconoce, con devoluciones neteadas según sus filas documentadas. Retenciones aparecen aparte.

Los montos se presentan como cadenas decimales exactas. MXN, USD y activos cripto nunca se suman entre sí; el registro cripto sigue separado y no se valoriza aquí. La app no infiere ganancia/pérdida de mercado: necesita valuaciones de apertura y cierre con fecha y evidencia. Venta de valores, cobros de principal, saldo de efectivo y rendimiento no se confunden con utilidad realizada. Cuando un período no concilia, no se usa para totalizar aportaciones o retiros.

Los documentos marcados para revisión documental pueden coexistir con importaciones financieras confirmadas: son controles distintos. Usa **Archivo financiero** para revisar originales y **Libro financiero** para cobertura, diferencias y detalle por período.

## Reproducir

1. Instala las dependencias gratuitas locales documentadas en [IMAGENES.md](IMAGENES.md) si se usarán imágenes.
2. Ejecuta `iniciar.bat` y abre la URL local que imprime.
3. Importa un PDF o imagen compatible, revisa original, evidencia y plan, y confirma. El resumen solo usa las importaciones confirmadas guardadas en la base local.
4. Pulsa **Actualizar** en Resumen para releer las cifras.

La validación automatizada usa documentos ficticios; no hace falta cargar estados personales para reproducirla. Sin confirmaciones, las tarjetas muestran el estado vacío.
