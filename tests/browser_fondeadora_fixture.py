"""Servidor local con estado Fondeadora completamente ficticio para Chrome."""
import json
from pathlib import Path
import tempfile

from finanzas.app import make_server
from finanzas.intake import Inbox
from tests.test_fondeadora_vault import review_for, statement


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"inbox.sqlite3"
        content=statement()
        with Inbox(path) as inbox:
            doc=inbox.upload(content,"Fondeadora Apartado FICTICIO.pdf",institution='fondeadora')
            review=review_for(doc,content)
        with make_server(path) as server:
            print("FONDEADORA_REVIEW="+json.dumps(review,ensure_ascii=False),flush=True)
            print("FONDEADORA_TEST_URL=http://127.0.0.1:"+str(server.server_port),flush=True)
            server.serve_forever()
