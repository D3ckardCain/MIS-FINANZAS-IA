"""Servidor local temporal para cobertura institucional con libros sintéticos confirmados."""
from pathlib import Path
import sys
import tempfile

from finanzas.app import make_server
from finanzas.book import FinancialBook
from finanzas.intake import Inbox
from tests.test_book import content as openbank_content
from tests.test_book_plata import content as plata_content
from tests.test_book_doopla import content as doopla_content
from tests.test_book_fintual import content as fintual_content
from tests.test_book_cetesdirecto import content as cetes_content

work = tempfile.TemporaryDirectory(prefix="coverage-fixture-")
path = Path(work.name) / "coverage.sqlite3"
mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode in ("plata", "openbank", "doopla", "fintual", "cetesdirecto"):
    if mode == "plata":
        periods = (
            (plata_content(), "Plata abril 2026 ficticio.pdf"),
            (plata_content(next_period=True), "Plata mayo 2026 ficticio.pdf"),
        )
    elif mode == "openbank":
        # Llegan fuera de orden para comprobar la agrupación documental, no el orden de carga.
        periods = (
            (openbank_content(2, initial="303.00"), "Openbank febrero 2026 ficticio.pdf"),
            (openbank_content(1, initial="100.00"), "Openbank enero 2026 ficticio.pdf"),
        )
    elif mode == "doopla":
        periods = (
            (doopla_content(next_period=True), "Doopla febrero 2026 ficticio.pdf"),
            (doopla_content(), "Doopla enero 2026 ficticio.pdf"),
        )
    elif mode == "fintual":
        periods = (
            (fintual_content(next_period=True), "Fintual febrero 2026 ficticio.pdf"),
            (fintual_content(), "Fintual enero 2026 ficticio.pdf"),
        )
    else:
        periods = (
            (cetes_content(next_period=True), "CETESdirecto febrero 2026 ficticio.pdf"),
            (cetes_content(), "CETESdirecto enero 2026 ficticio.pdf"),
        )
    with Inbox(path) as inbox, FinancialBook(path) as book:
        for data, filename in periods:
            doc = inbox.upload(data, filename)
            plan = book.preview(doc["id"])
            if not plan["can_confirm"]:
                raise RuntimeError("Fixture no confirmable (%s): %r" % (filename, plan["issues"]))
            book.confirm(doc["id"], revision=plan["revision"], plan_hash=plan["plan_hash"])
server = make_server(path, 0)
print("TEST_URL=http://127.0.0.1:%s" % server.server_port, flush=True)
try:
    server.serve_forever()
finally:
    server.server_close()
    work.cleanup()
