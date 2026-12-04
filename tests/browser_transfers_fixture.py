"""Dos instituciones ficticias con un traspaso pendiente para probar la interfaz."""
from pathlib import Path
import tempfile
from finanzas.app import make_server
from finanzas.intake import Inbox
from finanzas.book import FinancialBook
from tests.test_book_transfers import destination
from tests.test_book_bancoppel import content
from tests.test_fondeadora import statement as fondeadora_statement
from tests.test_openbank import synthetic_pdf
import sys

mode=sys.argv[1] if len(sys.argv)>1 else 'bancoppel'
if mode=='didi':
    from tests.test_book_didi import content as didi_content
    documents=(didi_content(),destination())
elif mode=='fondeadora':
    pages=fondeadora_statement(explained=True)
    pages[0]+='\\nMXN\\n'
    pages[1]=pages[1].replace('Traspaso entre cuentas FONDEA','Transferencia SPEI enviada')
    documents=(synthetic_pdf(pages),destination(account='0007654321',amount='100.00'))
else:
    documents=(content(),destination())

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'bandeja.sqlite3'
        with Inbox(path) as inbox,FinancialBook(path) as book:
            for data in documents:
                doc=inbox.upload(data,'Ejemplo FICTICIO.pdf');plan=book.preview(doc['id'])
                book.confirm(doc['id'],revision=1,plan_hash=plan['plan_hash'])
        with make_server(path) as server:
            print('TEST_URL=http://127.0.0.1:'+str(server.server_port),flush=True)
            server.serve_forever()
