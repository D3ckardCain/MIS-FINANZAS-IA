"""Servidor para Chrome con un estado Plata-imagen estrictamente ficticio."""
from pathlib import Path
import json
import tempfile
from unittest.mock import patch

from finanzas.app import make_server
from finanzas.intake import Inbox
from tests.test_book_plata_image import image_fixture
from tests.test_images import FixedEngine
from tests.test_plata import source,source_multiple_savings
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
    with make_server(path) as server:
        print('PLATA_IMAGE_DOC='+json.dumps(doc['id']),flush=True)
        print('PLATA_IMAGE_URL=http://127.0.0.1:'+str(server.server_port),flush=True)
        try:server.serve_forever()
        finally:tmp.cleanup()

