"""Servidor local con imagen sintética Hey y OCR real."""
from pathlib import Path
import tempfile

from finanzas.app import make_server
from finanzas.intake import Inbox
from tests.test_book_hey_image import rendered_statement


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'bandeja.sqlite3'
        with Inbox(path) as inbox:
            doc = inbox.upload(rendered_statement(), 'Hey estado ficticio.png')
        print('HEY_IMAGE_DOC=' + doc['id'], flush=True)
        with make_server(path) as server:
            print('HEY_IMAGE_URL=http://127.0.0.1:' + str(server.server_port), flush=True)
            server.serve_forever()
