"""App local con PDF sintéticos para probar la carga múltiple en Chrome."""
import json
from pathlib import Path
import tempfile

from finanzas.app import make_server
from tests.test_intake import pdf
from tests.test_openbank import synthetic_pdf
from tests.test_plata import source


work = tempfile.TemporaryDirectory(prefix="batch-upload-fixture-")
root = Path(work.name)
first = pdf()
second_pages = [page.replace("−", "-") for page in source()]
second_pages[0] = second_pages[0].replace(
    "Periodo 01 abr 2026 al 30 abr 2026", "Periodo 01 may 2026 al 31 may 2026")
second = synthetic_pdf(second_pages)
paths = []
for filename, content in (("Plata A ficticio.pdf", first),
                          ("Plata B ficticio.pdf", second),
                          ("Copia repetida ficticia.pdf", first)):
    path = root / filename
    path.write_bytes(content)
    paths.append(str(path))

server = make_server(root / "finanzas.sqlite3", 0)
print("TEST_URL=http://127.0.0.1:%s" % server.server_port, flush=True)
print("TEST_FILES=" + json.dumps(paths), flush=True)
try:
    server.serve_forever()
finally:
    server.server_close()
    work.cleanup()
