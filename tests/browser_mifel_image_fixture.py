"""Servidor Chrome con un estado Mifel de imagen enteramente ficticio."""
from pathlib import Path
import json
import tempfile
from unittest.mock import patch

from finanzas.app import make_server
from finanzas.intake import Inbox
from tests.test_book_mifel import image_content


if __name__=='__main__':
    temp=tempfile.TemporaryDirectory(prefix='mifel-image-fixture-')
    path=Path(temp.name)/'inbox.sqlite3'
    data,engine=image_content()
    with patch('finanzas.imaging.LocalOcr',return_value=engine):
        with Inbox(path) as inbox:
            doc=inbox.upload(data,'Mifel estado completo ficticio.png',institution='mifel')
    with make_server(path) as server:
        print('MIFEL_IMAGE_DOC='+json.dumps(doc['id']),flush=True)
        print('MIFEL_IMAGE_URL=http://127.0.0.1:'+str(server.server_port),flush=True)
        try:server.serve_forever()
        finally:temp.cleanup()
