"""Servidor local aislado para probar la ficha histórica sin documentos financieros."""
from pathlib import Path
import tempfile

from finanzas.app import make_server

work = tempfile.TemporaryDirectory(prefix="rate-conditions-fixture-")
server = make_server(Path(work.name) / "rate-conditions.sqlite3", 0)
print("TEST_URL=http://127.0.0.1:%s" % server.server_port, flush=True)
try:
    server.serve_forever()
finally:
    server.server_close()
    work.cleanup()

