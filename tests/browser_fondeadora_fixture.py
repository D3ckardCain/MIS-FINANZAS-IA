"""Servidor local con estado Fondeadora completamente ficticio para Chrome."""
import json
from pathlib import Path
import tempfile

from finanzas.app import make_server
from finanzas.intake import Inbox
from tests.test_fondeadora_vault import synthetic_pdf
from finanzas.fondeadora_vault import _source_lines


def sample_document():
    common="""Fondea Technologies S.A. de C.V. S.F.P.
Enero 1-Enero 31, 2026 (31 días)
Referencia de producto REF-MULTI-001
MXN
"""
    vault=common+"""Producto Bóveda Metal
Saldo inicial $100.00
Rendimiento bruto total $5.00
ISR retenido total $1.00
Saldo final $104.00
03/01/2026 Capital aportado $20.00
04/01/2026 Capital retirado $20.00
30/01/2026 Rendimiento bruto $5.00
30/01/2026 ISR retenido $1.00
"""
    apartado=common+"""Producto Apartado a 30 dias
Saldo inicial $200.00
Rendimiento bruto total $8.00
ISR retenido total $2.00
Saldo final $206.00
05/01/2026 Capital aportado $10.00
06/01/2026 Capital retirado $10.00
30/01/2026 Rendimiento bruto $8.00
30/01/2026 ISR retenido $2.00
"""
    return synthetic_pdf([vault,apartado])


def review_for_product(doc,content,*,product,page_no,opening,closing,interest,tax,deposit_date,withdrawal_date,capital):
    source=_source_lines(doc,content)
    page=source[page_no-1]
    def evidence(fragment,amount):
        line_no,line=next((i,line) for i,line in enumerate(page,1) if fragment.casefold() in line.casefold())
        return dict(amount=amount,quote=line.strip(),locator=f"pagina {page_no}, linea {line_no}")
    return dict(intent="investment_statement",product_name=product,account_reference="REF-MULTI-001",
        period_start="2026-01-01",period_end="2026-01-31",ownership_confirmed=True,complete_review=True,
        opening=evidence("Saldo inicial",opening),closing=evidence("Saldo final",closing),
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
                deposit_date="2026-01-03",withdrawal_date="2026-01-04",capital="20.00")
            second_review=review_for_product(doc,content,product="Apartado a 30 dias",page_no=2,
                opening="200.00",closing="206.00",interest="8.00",tax="2.00",
                deposit_date="2026-01-05",withdrawal_date="2026-01-06",capital="10.00")
        with make_server(path) as server:
            print("FONDEADORA_REVIEW="+json.dumps(review,ensure_ascii=True),flush=True)
            print("FONDEADORA_SECOND_REVIEW="+json.dumps(second_review,ensure_ascii=True),flush=True)
            print("FONDEADORA_TEST_URL=http://127.0.0.1:"+str(server.server_port),flush=True)
            server.serve_forever()
