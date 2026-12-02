"""Servidor de prueba visual local, con renovación y PDF Hey ficticios."""
from pathlib import Path
import tempfile

from finanzas.app import make_server
from finanzas.intake import Inbox
from tests.test_book_hey import content


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'bandeja.sqlite3'
        with Inbox(path) as inbox:
            doc=inbox.upload(content(),'Hey FICTICIO.pdf')
        with make_server(path) as server:
            print('HEY_TEST_URL=http://127.0.0.1:'+str(server.server_port),flush=True)
            server.serve_forever()
