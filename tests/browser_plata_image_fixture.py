"""Servidor para Chrome con un estado Plata-imagen estrictamente ficticio."""
from pathlib import Path
import json
import tempfile
from unittest.mock import patch

from finanzas.app import make_server
from finanzas.intake import Inbox
from tests.test_book_plata_image import image_fixture
from tests.test_images import FixedEngine
from tests.test_plata import row,source,source_multiple_savings
from tests.test_openbank import synthetic_pdf


if __name__=='__main__':
    tmp=tempfile.TemporaryDirectory();path=Path(tmp.name)/'inbox.sqlite3'
    pages=[page.replace('01 may 2026','30 abr 2026') for page in source_multiple_savings()[:3]]
    data,evidence=image_fixture(pages=pages,label='Banco Plata multipágina varias cuentas Ahorro Flexible',multipage_tiff=True)
    with Inbox(path) as inbox:
        with patch('finanzas.imaging.LocalOcr',return_value=FixedEngine(evidence)):
            doc=inbox.upload(data,'Plata varias cuentas ficticio.png')
        pending_pages=[page.replace('01 may 2026','30 abr 2026') for page in source()]
        pending_pages=[page.replace('2026','2025') for page in pending_pages]
        pending_pages[1]=pending_pages[1].replace(
            'Tasa bruta de interés 12%',
            'Tasa bruta de interés 12%\nTasa bruta de interés 11%',
            1,
        )
        pending_pdf=synthetic_pdf([page.replace('−','-') for page in pending_pages])
        inbox.upload(pending_pdf,'Plata tasa ambigua ficticio.pdf')
        income_pages=[page.replace('01 may 2026','30 abr 2026') for page in source()]
        income_pages=[page.replace('2026','2024') for page in income_pages]
        income_pages[1]=income_pages[1].replace('Rendimientos $2.00\n','',1)
        missing_income_pdf=synthetic_pdf([page.replace('−','-') for page in income_pages])
        inbox.upload(missing_income_pdf,'Plata rendimiento faltante ficticio.pdf')
        dated_pages=[page.replace('01 abr 2026 al 30 abr 2026','01 jun 2026 al 30 jun 2026')
            .replace('15 abr 2026','31 may 2026').replace('20 abr 2026','20 jun 2026')
            .replace('01 may 2026','30 jun 2026') for page in source()]
        dated_pages[2]=dated_pages[2].replace(f"{'31 may 2026':<25}{'31 may 2026':<25}",
            f"{'31 may 2026':<25}{'15 jun 2026':<25}",1)
        dated_pages[2]=dated_pages[2].replace('Pago por','Concepto nuevo')
        inbox.upload(synthetic_pdf([page.replace('−','-') for page in dated_pages]),
            'Plata fechas y concepto pendiente ficticio.pdf')
        empty_pages=[page.replace('01 abr 2026 al 30 abr 2026','01 jul 2026 al 31 jul 2026')
            .replace('15 abr 2026','15 jul 2026').replace('20 abr 2026','20 jul 2026')
            .replace('01 may 2026','30 jul 2026') for page in source()]
        empty_pages[0]=(empty_pages[0].replace('Depósitos y rendimientos $10.00','Depósitos y rendimientos $0.00')
            .replace('Otros cargos −$10.00','Otros cargos $0.00'))
        empty_pages[1]=(empty_pages[1].replace('Otros cargos −$10.20','Otros cargos −$0.20')
            .replace('Depósitos y rendimientos $31.00','Depósitos y rendimientos $21.00'))
        empty_pages[1]=(empty_pages[1].replace('Saldo anterior $100.00','Saldo anterior $120.80')
            .replace('Saldo final $120.80','Saldo final $141.60'))
        start=empty_pages[2].index(f'Movimientos de Plata Cuenta CLABE:')
        end=empty_pages[2].index(f'Movimientos de Ahorro Flexible CLABE:')
        empty_pages[2]=empty_pages[2][:start]+empty_pages[2][end:]
        transfer=(row('20 jul 2026','20 jul 2026','Depósito desde','$10.00')+'\n'+' '*50+'cuenta propia\n')
        empty_pages[2]=empty_pages[2].replace(transfer,row('20 jul 2026','20 jul 2026','Pago por transferencia SPEI','$10.00')+'\n')
        empty_pages[2]=empty_pages[2].replace('15 abr 2026','15 jul 2026').replace('20 abr 2026','20 jul 2026')
        inbox.upload(synthetic_pdf([page.replace('−','-') for page in empty_pages]),
            'Plata sin movimientos explícitos ficticio.pdf')
    with make_server(path) as server:
        print('PLATA_IMAGE_DOC='+json.dumps(doc['id']),flush=True)
        print('PLATA_IMAGE_URL=http://127.0.0.1:'+str(server.server_port),flush=True)
        try:server.serve_forever()
        finally:tmp.cleanup()

