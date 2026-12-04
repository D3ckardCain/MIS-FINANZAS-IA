"""Servidor local temporal para la vista de cobertura con datos sintéticos."""
"""Servidor local para cobertura con datos Plata ficticios."""
from pathlib import Path
import sys
import tempfile

from finanzas.app import make_server
from finanzas.book import FinancialBook
from finanzas.intake import Inbox
from tests.test_book_plata import content as plata_content

work = tempfile.TemporaryDirectory(prefix="coverage-fixture-")
path = Path(work.name) / "coverage.sqlite3"
if len(sys.argv) > 1 and sys.argv[1] == "plata":
    with Inbox(path) as inbox, FinancialBook(path) as book:
        periods = (
            (plata_content(), "Plata abril 2026 ficticio.pdf"),
            (plata_content(next_period=True), "Plata mayo 2026 ficticio.pdf"),
        )
        for data, filename in periods:
            doc = inbox.upload(data, filename)
            plan = book.preview(doc["id"])
            if not plan["can_confirm"]:
                raise RuntimeError("Fixture Plata no confirmable: " + repr(plan["issues"]))
            book.confirm(doc["id"], revision=plan["revision"], plan_hash=plan["plan_hash"])
server = make_server(path, 0)
print("TEST_URL=http://127.0.0.1:%s" % server.server_port, flush=True)
try:
    server.serve_forever()
finally:
    server.server_close()
    work.cleanup()
