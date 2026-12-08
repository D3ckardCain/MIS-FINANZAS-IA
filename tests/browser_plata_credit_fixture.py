"""Servidor efímero con un estado de tarjeta totalmente sintético para Chrome."""
from pathlib import Path
import json
import tempfile
from datetime import date
from decimal import Decimal

from finanzas.app import make_server
from finanzas.book import FinancialBook
from finanzas.intake import Inbox
from finanzas.ledger import Evidence, Kind, Movement, Origin
from finanzas.storage import movement_id
from tests.test_plata_credit import multi_payment_content, multi_payment_review, make_review
from tests.test_openbank import synthetic_pdf


if __name__ == '__main__':
    tmp=tempfile.TemporaryDirectory();path=Path(tmp.name)/'inbox.sqlite3';data=multi_payment_content();review=multi_payment_review(data)
    with Inbox(path) as inbox:doc=inbox.upload(data,'Plata crédito ficticio.pdf')
    secondary_data=synthetic_pdf(["""Banco Plata
Estado de cuenta mensual · Tarjeta de Crédito
Identificador sintético · tarjeta secundaria
Periodo 01 ene 2026 al 31 ene 2026
Fecha de corte 31 ene 2026
Fecha límite de pago 10 feb 2026
Saldo anterior $100.00
Compras y cargos $60.00
Pagos y abonos $10.00
Saldo actual $150.00
Fecha Fecha MXN
01/01/2026 02/01/2026 Compra ficticia $60.00
03/01/2026 04/01/2026 Pago recibido ficticio $10.00
"""])
    secondary_review=make_review(secondary_data);secondary_review['card_account']='secundaria'
    with Inbox(path) as inbox:secondary_doc=inbox.upload(secondary_data,'Plata crédito secundaria sintética.pdf')
    unmapped_data=synthetic_pdf(["""Banco Plata
Estado de cuenta mensual · Tarjeta de Crédito
Periodo 01 ene 2026 al 31 ene 2026
Fecha de corte 31 ene 2026
Fecha límite de pago 10 feb 2026
Saldo anterior $0.00
Saldo actual $10.00
Fecha Fecha MXN
01/01/2026 02/01/2026 Servicio local ficticio $10.00
"""])
    with Inbox(path) as inbox:unmapped_doc=inbox.upload(unmapped_data,'Plata crédito sin clasificar ficticio.pdf')
    cash_data=synthetic_pdf(['Banco Plata','Periodo 01 feb 2026 al 28 feb 2026',
        'Pago parcial ficticio uno $4.25','Pago parcial ficticio dos $5.75'])
    with Inbox(path) as inbox:cash_doc=inbox.upload(cash_data,'Retiro bancario ficticio.pdf')
    with FinancialBook(path) as book:
        source_id=book.store.register_document(cash_data,'plata',date(2026,2,1),date(2026,2,28))
        book.store.review_document(source_id,'approved','Fixture sintetica local')
        amounts=('4.25','5.75');movements=[];records=[]
        for index,amount in enumerate(amounts,1):
            locator=f'página 1, línea {index+2}'
            movement=Movement(movement_id('plata','plata:debit:fixture','payment-'+str(index)), 'plata:debit:fixture','MXN',
                date(2026,2,index+1),Kind.WITHDRAWAL,Decimal(amount),Evidence(source_id,locator),Origin.UNKNOWN)
            movements.append(movement)
            records.append(dict(id=movement.id,kind=movement.kind.value,account=movement.account,unit=movement.unit,amount=amount,
                effective_date=movement.effective_date.isoformat(),lane='debit',description='Pago tarjeta parcial ficticio',category='payment',
                evidence=dict(document_id=source_id,locator=locator)))
        book.store.record_many(movements)
        book.db.execute('INSERT INTO book_batches(document_id,source_revision,plan_hash,plan_json) VALUES(?,?,?,?)',
            (source_id,1,'fixture',json.dumps(dict(movements=records))))
    with make_server(path) as server:
        print('PLATA_CREDIT_UNMAPPED_DOC='+json.dumps(unmapped_doc['id']),flush=True)
        print('PLATA_CREDIT_DOC='+json.dumps(doc['id']),flush=True)
        print('PLATA_CREDIT_REVIEW='+json.dumps(review,ensure_ascii=False),flush=True)
        print('PLATA_CREDIT_SECOND_DOC='+json.dumps(secondary_doc['id']),flush=True)
        print('PLATA_CREDIT_SECOND_REVIEW='+json.dumps(secondary_review,ensure_ascii=False),flush=True)
        print('PLATA_CASH_IDS='+json.dumps([movement.id for movement in movements]),flush=True)
        print('PLATA_CREDIT_URL=http://127.0.0.1:'+str(server.server_port),flush=True)
        try:server.serve_forever()
        finally:tmp.cleanup()
