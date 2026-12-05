"""Servidor local temporal para cobertura institucional con libros sintéticos confirmados."""
from pathlib import Path
import sys
import tempfile

from finanzas.app import make_server
from finanzas.book import FinancialBook
from finanzas.intake import Inbox
from tests.test_book import content as openbank_content
from tests.test_book_plata import content as plata_content
from tests.test_plata import source_multiple_savings
from tests.test_book_doopla import content as doopla_content
from tests.test_book_fintual import content as fintual_content
from tests.test_book_cetesdirecto import content as cetes_content
from tests.test_book_yotepresto import content as yotepresto_content
from tests.test_book_kapital import content as kapital_content
from tests.test_book_alpaca import content as alpaca_content
from tests.test_book_nu import content as nu_content, review as nu_review
from tests.test_book_hey import content as hey_content
from tests.test_book_mifel import content as mifel_content
from tests.test_book_didi import content as didi_content
from tests.test_book_supertasas import content as supertasas_content
from tests.test_book_bancoppel import content as bancoppel_content
from tests.test_fondeadora_vault import statement as fondeadora_statement, review_for as fondeadora_review_for
from finanzas.fondeadora_vault import _source_lines
from tests.test_openbank import synthetic_pdf

def fondeadora_february():
    head = """Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversión Apartado a 30 dias
Febrero 1-Febrero 28, 2026 (28 días)
CLABE interbancaria 111111111111111111
Referencia de producto REF-BOVEDA-001
MXN
Capital inicial $104.00
Rendimiento bruto total $5.00
ISR retenido total $1.00
Capital final $108.00
"""
    rows = """Fecha Descripción Importe
28/02/2026 Rendimiento bruto $5.00
28/02/2026 ISR retenido $1.00
"""
    return synthetic_pdf([head, rows])


def fondeadora_february_review(doc, data):
    source = _source_lines(doc, data)
    def evidence(fragment, amount):
        for page_number, lines in enumerate(source, 1):
            for line_number, line in enumerate(lines, 1):
                if fragment.casefold() in line.casefold():
                    return {"amount": amount, "quote": line.strip(),
                            "locator": f"pagina {page_number}, linea {line_number}"}
        raise AssertionError("Fixture Fondeadora sin evidencia: " + fragment)
    return {
        "intent": "investment_statement", "product_name": "Apartado a 30 dias",
        "account_reference": "REF-BOVEDA-001", "period_start": "2026-02-01",
        "period_end": "2026-02-28", "ownership_confirmed": True, "complete_review": True,
        "opening": evidence("Capital inicial", "104.00"),
        "closing": evidence("Capital final", "108.00"),
        "interest_total": evidence("Rendimiento bruto total", "5.00"),
        "withholding_total": evidence("ISR retenido total", "1.00"),
        "rows": [
            {"kind": "interest", "effective_date": "2026-02-28",
             **evidence("28/02/2026 Rendimiento bruto", "5.00")},
            {"kind": "withholding", "effective_date": "2026-02-28",
             **evidence("28/02/2026 ISR retenido", "1.00")},
        ],
    }


work = tempfile.TemporaryDirectory(prefix="coverage-fixture-")
path = Path(work.name) / "coverage.sqlite3"
mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode in ("plata", "plata-multi", "openbank", "doopla", "fintual", "cetesdirecto", "yotepresto", "kapital", "alpaca", "nu", "hey", "mifel", "fondeadora", "didi", "bancoppel", "supertasas"):
    if mode == "plata":
        periods = (
            (plata_content(), "Plata abril 2026 ficticio.pdf"),
            (plata_content(next_period=True), "Plata mayo 2026 ficticio.pdf"),
        )
    elif mode == "plata-multi":
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source_multiple_savings()]
        periods=((plata_content(pages), "Plata varias cuentas ficticio.pdf"),)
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
    elif mode == "supertasas":
        periods = (
            (supertasas_content(next_period=True), "SuperTasas febrero 2026 ficticio.pdf"),
            (supertasas_content(), "SuperTasas enero 2026 ficticio.pdf"),
        )
    elif mode == "bancoppel":
        periods = (
            (bancoppel_content(next_period=True), "BanCoppel período posterior ficticio.pdf"),
            (bancoppel_content(), "BanCoppel período anterior ficticio.pdf"),
        )
    elif mode == "didi":
        periods = (
            (didi_content(next_period=True), "DiDi febrero 2026 ficticio.pdf"),
            (didi_content(), "DiDi enero 2026 ficticio.pdf"),
        )
    elif mode == "fondeadora":
        periods = (
            (fondeadora_february(), "Fondeadora Apartado febrero 2026 ficticio.pdf"),
            (fondeadora_statement(), "Fondeadora Apartado enero 2026 ficticio.pdf"),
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
            if mode == "fondeadora":
                review = (fondeadora_february_review(doc, data) if "febrero" in filename else
                          fondeadora_review_for(doc, data))
                options["fondeadora_investment_review"] = review
            nu_allocation = nu_review(doc, next_period="febrero" in filename) if mode == "nu" else None
            if nu_allocation is not None:
                options["operation_review"] = nu_allocation
            plan = book.preview(doc["id"], **options)
            if not plan["can_confirm"]:
                raise RuntimeError("Fixture no confirmable (%s): %r" % (filename, plan["issues"]))
            confirm_options = {"cash_opening_confirmation": plan.get("cash_opening_confirmation")} if mode == "yotepresto" else {}
            if nu_allocation is not None:
                confirm_options["operation_review"] = nu_allocation
            if mode == "fondeadora":
                confirm_options["fondeadora_investment_review"] = options["fondeadora_investment_review"]
            if mode == "supertasas":
                confirm_options["currency_confirmation"] = plan.get("currency_confirmation")
            book.confirm(doc["id"], revision=plan["revision"], plan_hash=plan["plan_hash"], **confirm_options)
server = make_server(path, 0)
print("TEST_URL=http://127.0.0.1:%s" % server.server_port, flush=True)
try:
    server.serve_forever()
finally:
    server.server_close()
    work.cleanup()
