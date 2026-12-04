# Plata desde imagen

La aplicación puede preparar una importación financiera desde una imagen completa de Plata usando Tesseract local. La imagen debe incluir en el mismo original los resúmenes de Plata Cuenta y Ahorro Flexible, el total publicado y sus movimientos. Se guardan como dos cuentas y el total solo sirve de control.

## Revisión

1. Carga el PNG, JPEG, WEBP, TIFF o BMP completo. No uses capturas parciales para reconstruir períodos o saldos.
2. Abre **Preparar importación financiera** y revisa que el plan incluya ambos productos y el agregado conciliado.
3. En **Consultar evidencia OCR del original**, inspecciona las líneas, coordenadas y confianza asociadas a cada movimiento. Usa **Abrir imagen original** para contrastar los signos, fechas, importes e identidad.
4. Confirma solo si la lectura coincide con el original. La confirmación guarda juntas ambas cuentas, el original, las líneas OCR, las evidencias por movimiento y el hash del plan.

La importación es atómica e idempotente. Un rechazo no guarda movimientos parciales; reintentar un plan confirmado no duplica cargos. El hash verifica el mismo plan y versión del documento. Una segunda imagen del mismo período conserva las reglas existentes de identidad y períodos superpuestos.

## Bloqueos y límites

- Se exige que OCR conserve todas las líneas con confianza mínima de 85, identidad, período, los dos productos, el agregado y conciliación exacta de filas, comisiones, IVA, ISR y saldos. Baja confianza, texto malformado, campos ausentes, importes ambiguos o contradicciones dejan el plan pendiente.
- La lectura OCR no corrige importes ni signos. No hay corrección manual de líneas de baja confianza en este incremento.
- El original debe caber en un único archivo de imagen; los TIFF de varias páginas se rechazan. Se aceptan documentos textuales PDF por el camino financiero existente. Un PDF sin texto requiere OCR por página y permanece pendiente.
- No hay soporte financiero de imagen para otras instituciones. El lector OCR puede producir una vista documental, pero eso no habilita su confirmación.
- No se infieren saldos desde una fotografía recortada ni se completan movimientos faltantes. Las parejas de traspaso siguen siendo candidatas manuales, nunca enlaces automáticos.
- La propiedad de las cuentas no se verifica contra Plata o una red externa. Los estados de prueba son ficticios.

## Comprobaciones

`tests/test_book_plata_image.py` cubre carga y confirmación HTTP, OCR local real sobre una imagen ficticia, productos y agregado faltantes, baja confianza, evidencia y hash persistidos, rollback y reintentos. `tests/browser_plata_image_smoke.js` revisa escritorio y móvil con datos ficticios, evidencia abrible y reapertura de auditoría.

El OCR se ejecuta localmente sin servicios ni cargos. Consulta `docs/IMAGENES.md` y `docs/ENTORNO-TESSERACT-WINDOWS.md` para configurar Pillow, Tesseract y los idiomas locales.
