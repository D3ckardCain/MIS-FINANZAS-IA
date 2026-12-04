# Condiciones históricas de tasas

## SuperTasas Empresarial — oferta abril de 2026

Fuente oficial: [Consulta los Costos y las Comisiones, ficha Crediclub SuperTasas.com Empresarial, página 16](https://supertasas.com/costosycomisiones-04-26.pdf#page=16), publicada por Crediclub S.A. de C.V., S.F.P. La ficha indica cálculo al 1 de abril de 2026 y vigencia de oferta del 1 al 30 de abril de 2026. La oferta se refiere a **persona moral**, depósitos desde MXN 1 y saldo hasta MXN 8,000,000 por cliente; declara tasa fija una vez contratado y que nuevas condiciones pueden cambiar. No se prevén comisiones en esa ficha. Valores antes de impuestos.

| Plazo y pago | Tasa anual fija | GAT nominal | GAT real |
| --- | ---: | ---: | ---: |
| 364 días, frecuencia de pago no indicada | 9.00% | 9.00% | 5.06% |
| 364 días, intereses cada 28 días | 8.40% | 8.73% | 4.80% |
| 182 días, frecuencia de pago no indicada | 8.20% | 8.37% | 4.45% |
| 91 días, frecuencia de pago no indicada | 7.60% | 7.82% | 3.92% |
| 28 días, frecuencia de pago no indicada | 7.00% | 7.23% | 3.35% |
| A la vista | 6.90% | 7.12% | 3.25% |

La tabla local reproduce solamente esa ficha con su segmento, fecha, máximo por cliente, mínimo, plazo, frecuencia de pago, GAT, comisión y URL. El selector exige fecha, producto/segmento, plazo, forma de pago, importe y saldo total de cliente explícitos; no aplica una condición a una cuenta identificada solo como SuperTasas. Para períodos fuera de abril de 2026, segmento persona física u otro producto, no hay fallback. La consulta es local y no descarga datos.

No calcula interés realizado, retenciones, impuestos ni rendimiento futuro. El GAT real depende de inflación estimada según la ficha; no se usa como tasa de efectivo. La elegibilidad requiere revisión por separado; el monto/capacidad reportados no acreditan propiedad ni contratación. No se extrapola esta oferta a otras fechas.


## SuperTasas persona física — oferta abril de 2026

Fuente oficial: [misma ficha, página 15](https://supertasas.com/costosycomisiones-04-26.pdf#page=15), cálculo al 1 de abril y vigencia del 1 al 30 de abril de 2026. Para persona física mayor de edad residente en México, con cuenta bancaria, identificación oficial y comprobante de domicilio; desde MXN 1, máximo MXN 5,000,000 por cliente. Tasas, plazos y GAT publicados son los de la tabla empresarial anterior. La ficha indica que no prevé comisión del producto, pero su aviso general señala que operaciones por corresponsales financieros pueden generar una comisión adicional. El catálogo muestra esa salvedad sin cuantificarla ni aplicarla automáticamente. Valores antes de impuestos.

La variante personal y la empresarial se almacenan como fichas separadas, aunque publiquen los mismos porcentajes. Página, segmento y tope permanecen separados; la selección requiere coincidencia exacta de producto/segmento. Los requisitos publicados no acreditan elegibilidad ni contratación.


## Verificación de presentación local

`tests/browser_rate_conditions_smoke.js` comprueba en Chrome escritorio y móvil que las 12 fichas locales muestren vigencia, segmento y página correcta de la fuente; también comprueba que la vista no desborde en ancho móvil. El test no abre la fuente, consulta servicios externos, calcula rendimientos ni enlaza una ficha a una cuenta.
