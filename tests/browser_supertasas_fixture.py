"""Servidor Chrome con dos estados SuperTasas sintéticos y reinversión principal-only."""
from pathlib import Path
import tempfile

from finanzas.app import make_server
from finanzas.intake import Inbox
from finanzas.book import FinancialBook
from tests.test_book_supertasas import content, row, source


def documents():
    previous=source().replace('2026-01-06 2027-01-05','2025-02-06 2026-02-05')
    previous=previous.replace('5.00 .00 5.00 55.00','5.00 .00 5.00 50.00')
    next_doc=source().replace('01 al 31 de Enero','01 al 28 de Febrero')
    next_doc=next_doc.replace(row('2026-01-05','ABONO STP','1001',deposit='20',balance='120'),row('2026-02-05','PAGOINVERSION.CAPITAL','2001',deposit='50',balance='121'))
    next_doc=next_doc.replace(row('2026-01-06','APERTURAINVERSION','1002',charge='50',balance='70'),row('2026-02-05','APERTURAINVERSION','2002',charge='50',balance='71'))
    next_doc=next_doc.replace(row('2026-01-30','PAGORENDIMIENTO CTA.GRAVADO','1003',deposit='1',balance='71'),row('2026-02-27','PAGORENDIMIENTO CTA.GRAVADO','2003',deposit='1',balance='72'))
    next_doc=next_doc.replace('Saldo Inicial 100.00','Saldo Inicial 71.00').replace('Saldo Final 71.00','Saldo Final 72.00')
    next_doc=next_doc.replace('(+) Abonos 21.00','(+) Abonos 51.00')
    next_doc=next_doc.replace('2026-01-06 2027-01-05','2026-02-05 2027-02-04').replace('5.00 .00 5.00 55.00','5.00 .00 5.00 50.00')
    return content(previous),content(next_doc)


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'inbox.sqlite3';first,second=documents()
        with Inbox(path) as inbox:
            old=inbox.upload(first,'SuperTasas vencimiento FICTICIO.pdf')
            new=inbox.upload(second,'SuperTasas siguiente FICTICIO.pdf')
        with FinancialBook(path) as book:
            plan=book.preview(old['id'])
            book.confirm(old['id'],revision=plan['revision'],plan_hash=plan['plan_hash'])
        with make_server(path) as server:
            print('SUPERTASAS_REINVESTMENT_TEST_URL=http://127.0.0.1:'+str(server.server_port),flush=True)
            print('SUPERTASAS_REINVESTMENT_NEXT_ID='+new['id'],flush=True)
            server.serve_forever()
