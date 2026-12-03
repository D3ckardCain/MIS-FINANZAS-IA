"""Servidor local con estado Fondeadora completamente ficticio para Chrome."""
import json
from pathlib import Path
import tempfile

from finanzas.app import make_server
from finanzas.intake import Inbox
from tests.test_fondeadora_vault import synthetic_pdf
from finanzas.fondeadora_vault import _source_lines


def sample_document():
    header="""Fondea Technologies S.A. de C.V. S.F.P.
Estado de cuenta
Enero 1-Enero 31, 2026 (31 días)
CLABE interbancaria 111111111111111111
Saldo inicial $0.00
Compras $0.00
Depósitos $100.00
Retiros $100.00
Comisiones totales $0.00
Interés ganado $0.00
Impuestos retenidos $0.00
Saldo final al periodo $0.00
Ganancia Anual Total (GAT) nominal antes de impuestos %
Ganancia Anual Total (GAT) real %
Tasa de rendimiento anual, simple, antes de impuestos %
MXN
Referencia de producto REF-MULTI-001
"""
    vault="""Producto Bóveda Metal
Capital inicial $100.00
Rendimiento bruto total $5.00
ISR retenido total $1.00
Capital final $104.00
03/01/2026 Capital aportado $100.00
04/01/2026 Capital retirado $100.00
30/01/2026 Rendimiento bruto $5.00
30/01/2026 ISR retenido $1.00
"""
    apartado="""Producto Apartado a 30 dias
Capital inicial $200.00
Rendimiento bruto total $8.00
ISR retenido total $2.00
Capital final $206.00
05/01/2026 Capital aportado $10.00
06/01/2026 Capital retirado $10.00
30/01/2026 Rendimiento bruto $8.00
30/01/2026 ISR retenido $2.00
"""
    operational="""Movimientos
Fecha Descripción Cargos Abonos Saldo
02/01/2026 Depósito vía SPEI $0.00 $100.00 $100.00
03/01/2026 Traspaso entre cuentas FONDEA $100.00 $0.00 $0.00
2/2
"""
    return synthetic_pdf([header+vault+apartado,operational])


def review_for_product(doc,content,*,product,page_no,opening,closing,interest,tax,deposit_date,withdrawal_date,capital):
    source=_source_lines(doc,content)
    page=source[page_no-1]
    start=next(i for i,line in enumerate(page) if product.casefold() in line.casefold())
    end=next((i for i in range(start+1,len(page)) if page[i].casefold().startswith("producto ")),len(page))
    def evidence(fragment,amount):
        line_no,line=next((i+1,page[i]) for i in range(start,end) if fragment.casefold() in page[i].casefold())
        return dict(amount=amount,quote=line.strip(),locator=f"pagina {page_no}, linea {line_no}")
    return dict(intent="investment_statement",product_name=product,account_reference="REF-MULTI-001",
        period_start="2026-01-01",period_end="2026-01-31",ownership_confirmed=True,complete_review=True,
        opening=evidence("Capital inicial",opening),closing=evidence("Capital final",closing),
        interest_total=evidence("Rendimiento bruto total",interest),withholding_total=evidence("ISR retenido total",tax),
        rows=[dict(kind="principal_in",effective_date=deposit_date,**evidence("Capital aportado",capital)),
              dict(kind="principal_out",effective_date=withdrawal_date,**evidence("Capital retirado",capital)),
              dict(kind="interest",effective_date="2026-01-30",**evidence("Rendimiento bruto $",interest)),
              dict(kind="withholding",effective_date="2026-01-30",**evidence("ISR retenido $",tax))])


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"inbox.sqlite3"
        content=sample_document()
        with Inbox(path) as inbox:
            doc=inbox.upload(content,"Fondeadora productos FICTICIOS.pdf",institution='fondeadora')
            review=review_for_product(doc,content,product="Bóveda Metal",page_no=1,
                opening="100.00",closing="104.00",interest="5.00",tax="1.00",
                deposit_date="2026-01-03",withdrawal_date="2026-01-04",capital="100.00")
            second_review=review_for_product(doc,content,product="Apartado a 30 dias",page_no=1,
                opening="200.00",closing="206.00",interest="8.00",tax="2.00",
                deposit_date="2026-01-05",withdrawal_date="2026-01-06",capital="10.00")
        with make_server(path) as server:
            print("FONDEADORA_REVIEW="+json.dumps(review,ensure_ascii=True),flush=True)
            print("FONDEADORA_SECOND_REVIEW="+json.dumps(second_review,ensure_ascii=True),flush=True)
            print("FONDEADORA_TEST_URL=http://127.0.0.1:"+str(server.server_port),flush=True)
            server.serve_forever()
