"""Servidor local temporal para la vista de cobertura con datos sintéticos."""
from pathlib import Path
import tempfile

from finanzas.app import make_server

work = tempfile.TemporaryDirectory(prefix="coverage-fixture-")
server = make_server(Path(work.name) / "coverage.sqlite3", 0)
print("TEST_URL=http://127.0.0.1:%s" % server.server_port, flush=True)
try:
    server.serve_forever()
finally:
    server.server_close()
    work.cleanup()
