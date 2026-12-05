"""Servidor HTTP temporal con un estado BanCoppel completamente ficticio."""
from pathlib import Path
import tempfile

from finanzas.app import make_server
from finanzas.intake import Inbox
from tests.test_bancoppel import statement
from tests.test_book_bancoppel_image import rendered_image


if __name__=='__main__':
    text=statement().replace('111111111111111111','032180000118359719')
    text=text.replace('12/DIC./2025 AL 11/ENE./2026','12/DIC/2025 AL 11/ENE/2026')
    content=rendered_image(('BanCoppel, S.A.','Moneda Nacional $',*text.splitlines()))
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'inbox.sqlite3'
        with Inbox(path) as inbox:doc=inbox.upload(content,'BanCoppel fixture ficticio.png')
        print('BANCOPPEL_IMAGE_DOC='+doc['id'],flush=True)
        with make_server(path) as server:
            print('BANCOPPEL_IMAGE_URL=http://127.0.0.1:'+str(server.server_port),flush=True)
            server.serve_forever()
