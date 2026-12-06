"""Dos instituciones ficticias con un traspaso pendiente para probar la interfaz."""
from pathlib import Path
import tempfile
from finanzas.app import make_server
from finanzas.intake import Inbox
from finanzas.book import FinancialBook
from tests.test_book_transfers import destination
from tests.test_book_bancoppel import content
from tests.test_book_mifel import content as mifel_content
from tests.test_fondeadora import statement as fondeadora_statement
from tests.test_book_plata import content as plata_content, pages_with_ambiguous_transfer
from tests.test_openbank import synthetic_pdf
import sys

mode=sys.argv[1] if len(sys.argv)>1 else 'bancoppel'
if mode=='plata':
    documents=((plata_content(pages_with_ambiguous_transfer()),'Plata ficticio.pdf'),)
elif mode=='didi':
    from tests.test_book_didi import content as didi_content
    documents=((didi_content(),'DiDi ficticio.pdf'),(destination(),'Openbank destino ficticio.pdf'))
elif mode=='fondeadora':
    pages=fondeadora_statement(explained=True)
    pages[0]+='\nMXN\n'
    pages[1]=pages[1].replace('Traspaso entre cuentas FONDEA','Transferencia SPEI enviada')
    documents=((synthetic_pdf(pages),'Fondeadora SPEI ficticio.pdf'),(destination(account='0007654321',amount='100.00'),'Openbank destino ficticio.pdf'))
elif mode=='mifel':
    documents=((mifel_content(transfers=True),'Mifel SPEI ficticio.pdf'),(destination(account='0007654321',amount='50.00'),'Openbank destino ficticio.pdf'))
else:
    documents=((content(),'BanCoppel ficticio.pdf'),(destination(),'Openbank destino ficticio.pdf'))

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'bandeja.sqlite3'
        with Inbox(path) as inbox,FinancialBook(path) as book:
            for data,filename in documents:
                doc=inbox.upload(data,filename);plan=book.preview(doc['id'])
                book.confirm(doc['id'],revision=1,plan_hash=plan['plan_hash'])
        with make_server(path) as server:
            print('TEST_URL=http://127.0.0.1:'+str(server.server_port),flush=True)
            server.serve_forever()
