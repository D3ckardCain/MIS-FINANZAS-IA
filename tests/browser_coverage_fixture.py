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
from tests.test_book_yotepresto import content as yotepresto_content
from tests.test_book_kapital import content as kapital_content
from tests.test_book_alpaca import content as alpaca_content
from tests.test_book_nu import content as nu_content, review as nu_review
from tests.test_book_hey import content as hey_content
from tests.test_book_mifel import content as mifel_content

work = tempfile.TemporaryDirectory(prefix="coverage-fixture-")
path = Path(work.name) / "coverage.sqlite3"
mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode in ("plata", "openbank", "doopla", "fintual", "cetesdirecto", "yotepresto", "kapital", "alpaca", "nu", "hey", "mifel"):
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
    elif mode == "cetesdirecto":
        periods = (
            (cetes_content(next_period=True), "CETESdirecto febrero 2026 ficticio.pdf"),
            (cetes_content(), "CETESdirecto enero 2026 ficticio.pdf"),
        )
    elif mode == "yotepresto":
        periods = (
            (yotepresto_content(next_period=True), "YoTePresto febrero 2026 ficticio.pdf"),
            (yotepresto_content(), "YoTePresto enero 2026 ficticio.pdf"),
        )
    elif mode == "kapital":
        periods = (
            (kapital_content(month=8), "Kapital agosto 2026 ficticio.pdf"),
            (kapital_content(month=7), "Kapital julio 2026 ficticio.pdf"),
        )
    elif mode == "mifel":
        periods = (
            (mifel_content(august=True), "Mifel agosto 2026 ficticio.pdf"),
            (mifel_content(), "Mifel julio 2026 ficticio.pdf"),
        )
    elif mode == "hey":
        periods = (
            (hey_content(next_period=True), "Hey diciembre 2024 ficticio.pdf"),
            (hey_content(), "Hey noviembre 2024 ficticio.pdf"),
        )
    elif mode == "nu":
        periods = (
            (nu_content(next_period=True), "Nu febrero 2026 ficticio.pdf"),
            (nu_content(), "Nu enero 2026 ficticio.pdf"),
        )
    else:
        periods = (
            (alpaca_content(next_period=True), "Fintual USD Alpaca febrero 2026 ficticio.pdf"),
            (alpaca_content(), "Fintual USD Alpaca enero 2026 ficticio.pdf"),
        )
    with Inbox(path) as inbox, FinancialBook(path) as book:
        for data, filename in periods:
            doc = inbox.upload(data, filename)
            opening = ("29.84" if "febrero" in filename else "10.00") if mode == "yotepresto" else None
            options = {"cash_opening_confirmation": opening} if opening is not None else {}
            nu_allocation = nu_review(doc, next_period="febrero" in filename) if mode == "nu" else None
            if nu_allocation is not None:
                options["operation_review"] = nu_allocation
            plan = book.preview(doc["id"], **options)
            if not plan["can_confirm"]:
                raise RuntimeError("Fixture no confirmable (%s): %r" % (filename, plan["issues"]))
            confirm_options = {"cash_opening_confirmation": plan.get("cash_opening_confirmation")} if mode == "yotepresto" else {}
            if nu_allocation is not None:
                confirm_options["operation_review"] = nu_allocation
            book.confirm(doc["id"], revision=plan["revision"], plan_hash=plan["plan_hash"], **confirm_options)
server = make_server(path, 0)
print("TEST_URL=http://127.0.0.1:%s" % server.server_port, flush=True)
try:
    server.serve_forever()
finally:
    server.server_close()
    work.cleanup()
