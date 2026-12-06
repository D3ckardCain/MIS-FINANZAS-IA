"""Servidor Chrome con un extracto Openbank-imagen ficticio y OCR inyectado."""
from pathlib import Path
import json
import tempfile
from unittest.mock import patch

from finanzas.app import make_server
from finanzas.intake import Inbox
from tests.test_openbank_image import image_fixture


if __name__=="__main__":
    temp=tempfile.TemporaryDirectory(prefix="openbank-image-fixture-")
    path=Path(temp.name)/"inbox.sqlite3"
    from tests.test_openbank_image import multipage_tiff_fixture
    data,engine=multipage_tiff_fixture(repeat_title=True,info_page=True)
    with patch("finanzas.imaging.LocalOcr",return_value=engine):
        with Inbox(path) as inbox:
            doc=inbox.upload(data,"Openbank estado completo ficticio.tiff",institution="openbank")
    with make_server(path) as server:
        print("OPENBANK_IMAGE_DOC="+json.dumps(doc["id"]),flush=True)
        print("OPENBANK_IMAGE_URL=http://127.0.0.1:"+str(server.server_port),flush=True)
        try:server.serve_forever()
        finally:temp.cleanup()
