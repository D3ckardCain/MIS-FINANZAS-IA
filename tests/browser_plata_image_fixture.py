"""Servidor para Chrome con un estado Plata-imagen estrictamente ficticio."""
from pathlib import Path
import json
import tempfile
from unittest.mock import patch

from finanzas.app import make_server
from finanzas.intake import Inbox
from tests.test_book_plata_image import image_fixture
from tests.test_images import FixedEngine


if __name__=='__main__':
    tmp=tempfile.TemporaryDirectory();path=Path(tmp.name)/'inbox.sqlite3'
    data,evidence=image_fixture()
    with patch('finanzas.imaging.LocalOcr',return_value=FixedEngine(evidence)):
        with Inbox(path) as inbox:doc=inbox.upload(data,'Plata estado completo ficticio.png')
    with make_server(path) as server:
        print('PLATA_IMAGE_DOC='+json.dumps(doc['id']),flush=True)
        print('PLATA_IMAGE_URL=http://127.0.0.1:'+str(server.server_port),flush=True)
        try:server.serve_forever()
        finally:tmp.cleanup()
