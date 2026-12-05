"""Servidor Chrome para revisar una imagen DiDi OCR completamente ficticia."""
from pathlib import Path
import json
import tempfile
from unittest.mock import patch

from finanzas.app import make_server
from finanzas.intake import Inbox
from tests.test_book_didi_image import fixed_image
from tests.test_images import FixedEngine


if __name__ == "__main__":
    temporary = tempfile.TemporaryDirectory()
    path = Path(temporary.name) / "inbox.sqlite3"
    data, evidence = fixed_image()
    with patch("finanzas.imaging.LocalOcr", return_value=FixedEngine(evidence)):
        with Inbox(path) as inbox:
            document = inbox.upload(data, "DiDi estado completo ficticio.png")
    with make_server(path) as server:
        print("DIDI_IMAGE_DOC=" + json.dumps(document["id"]), flush=True)
        print("DIDI_IMAGE_URL=http://127.0.0.1:" + str(server.server_port), flush=True)
        try:
            server.serve_forever()
        finally:
            temporary.cleanup()
