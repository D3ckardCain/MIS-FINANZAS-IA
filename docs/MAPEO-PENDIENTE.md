# Mapeo económico posterior a la extracción

El catálogo documental está disponible para todos los formatos bancarios/institucionales presentes. Esta lista delimita lo que falta antes de importar movimientos. No confundir extracción con conciliación terminada.

| Perfil | Trabajo económico pendiente |
| --- | --- |
| BanCoppel | Conciliación PDF del formato conocido implementada; pendientes identidad económica, enlace de transferencias y revisión de discrepancias del propio documento |
| DiDi | Conciliación PDF de dos formatos implementada, depósitos/rendimientos separados; pendientes enlace de transferencias, vigencia contractual de escalones y formatos con retención distinta de cero |
| CETESdirecto | Conciliación PDF de efectivo y posiciones implementada; pendientes identidad global, costo fiscal, distribución de amortizaciones y revisión de diferencias de resumen/detalle |
| Doopla | Lector PDF con conciliación por secciones implementado; pendientes resolver discrepancias documentales, vigencia de anexos, identidad económica de pagos y tratamiento fiscal |
| Fintual | Lector optativo de fondos MXN implementado; pendientes lotes, liquidación por ejecución, homologación de fondos, diferencias de totales y enlace de transferencias |
| Alpaca | Perfil USD con PDF/imagen y revisión optativa implementado; pendientes identidad de ejecuciones, guiones, entradas/salidas agregadas, lotes, acciones corporativas y conversión fiscal |
| Fondeadora | Lector operativo y revisión explícita PDF/imagen de Bóveda/Apartados implementados para filas citadas que concilian principal, rendimiento bruto e ISR por período. Pendientes formatos no coincidentes, comisiones/penalizaciones, identidad o contrapartida de traspasos, contratos, condiciones históricas y continuidad completa |
| Hey | Lector del formato de pagarés y confirmación explícita de propuestas de reinversión implementados; pendientes diferencias documentales, composición histórica del saldo anterior y formatos adicionales |
| Kapital | Lectores de ambos formatos implementados; pendientes confirmar equivalencias/vencimientos, completar huecos y enlazar transferencias antes de importar |
| Nu | Resumen y evidencia por secciones implementados; traspasos entre cuenta y Cajita se enlazan cuando las dos evidencias de contraparte coinciden; pendientes resolver diferencias de distribución, reconstruir contratos/cierres por Cajita/garantía y transferencias sin contraparte única |
| Openbank | Identidad estable, continuidad entre meses, revisión y confirmación transaccional |
| SuperTasas | Lector implementado; pendientes discrepancias, saldos iniciales ausentes, contratos/vencimientos y candidatos de capital |
| Plata | Lector implementado; pendientes atribución temporal de cargos posteriores al corte, identidad económica, cobertura y confirmación de vínculos internos/cashback |
| BingX/Pionex | Validar capturas reales, completar identidad/fills y zona horaria, convertir candidatos revisados en operaciones; costo, bots, derivados y conciliación pendientes |
| Mifel | Lector de cuenta remunerada implementado; pendientes contrapartidas, formatos/productos adicionales y reglas contractuales de devengo/fiscalidad |

Ninguna diferencia se resolverá creando movimientos ficticios. Las condiciones históricas y los documentos complementarios se incorporarán con su evidencia.
