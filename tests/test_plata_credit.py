"""Plata Crédito: fixtures completamente ficticias."""
from datetime import date
from pathlib import Path
import tempfile
import unittest
import json
from datetime import date
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
from unittest.mock import patch
from PIL import Image, ImageDraw, ImageFont

from finanzas.intake import Inbox, analyze
from finanzas.book import FinancialBook
from finanzas.ledger import Evidence, Kind, Movement, Origin
from finanzas.imaging import ImageEvidence, OcrLine
from finanzas.plata_credit import PlataCreditBook, PlataCreditReader
from finanzas.storage import movement_id
from tests.test_openbank import synthetic_pdf
from tests import test_intake
from tests.test_images import FixedEngine


def content():
    return synthetic_pdf(["""Banco Plata
Estado de cuenta mensual · Tarjeta de Crédito
Periodo 01 ene 2026 al 31 ene 2026
Fecha de corte 31 ene 2026
Fecha límite de pago 10 feb 2026
Saldo anterior $100.00
Compras y cargos $60.00
Pagos y abonos $10.00
Saldo actual $150.00
Fecha Fecha MXN
01/01/2026 02/01/2026 Compra ficticia $60.00
03/01/2026 04/01/2026 Pago recibido ficticio $10.00
"""])


def make_review(source_content):
    from io import BytesIO
    from pypdf import PdfReader
    lines = (PdfReader(BytesIO(source_content)).pages[0].extract_text(extraction_mode="layout") or "").splitlines()
    def cite(prefix):
        for i, line in enumerate(lines, 1):
            if line.strip().startswith(prefix): return dict(page=1, line=i, quote=line.strip())
        raise AssertionError("Cita sintética no generada")
    rows = [
        dict(kind="purchase", amount="60.00", operation_date="2026-01-01", posting_date="2026-01-02", description="Compra ficticia", **cite("01/01/2026")),
        dict(kind="payment", amount="10.00", operation_date="2026-01-03", posting_date="2026-01-04", description="Pago recibido ficticio", **cite("03/01/2026")),
    ]
    totals = {kind: dict(amount=value, **cite(prefix)) for kind, prefix, value in (("purchase", "Compras y cargos", "60.00"), ("payment", "Pagos y abonos", "10.00"))}
    return dict(intent="plata_credit_statement", card_account="principal", ownership_confirmed=True, complete_review=True,unit="MXN",
        currency_evidence=cite("Fecha Fecha"),
        opening_balance="100.00", opening_evidence=dict(amount="100.00", **cite("Saldo anterior")), closing_balance="150.00",
        closing_evidence=dict(amount="150.00", **cite("Saldo actual")), rows=rows, published_totals=totals)


def multi_payment_content():
    return synthetic_pdf(["""Banco Plata
Estado de cuenta mensual · Tarjeta de Crédito
Periodo 01 ene 2026 al 31 ene 2026
Fecha de corte 31 ene 2026
Fecha límite de pago 10 feb 2026
Saldo anterior $100.00
Compras y cargos $60.00
Pagos y abonos $10.00
Saldo actual $150.00
Fecha Fecha MXN
01/01/2026 02/01/2026 Compra ficticia $60.00
03/01/2026 04/01/2026 Pago recibido ficticio uno $4.25
05/01/2026 06/01/2026 Pago recibido ficticio dos $5.75
"""])


def multi_payment_review(source_content):
    review=make_review(source_content)
    from io import BytesIO
    from pypdf import PdfReader
    lines=(PdfReader(BytesIO(source_content)).pages[0].extract_text(extraction_mode="layout") or "").splitlines()
    def cite(prefix):
        for index,line in enumerate(lines,1):
            if line.strip().startswith(prefix):return dict(page=1,line=index,quote=line.strip())
        raise AssertionError("Cita sintética no generada")
    review["rows"]=review["rows"][:1]+[
        dict(kind="payment",amount="4.25",operation_date="2026-01-03",posting_date="2026-01-04",description="Pago recibido ficticio uno",**cite("03/01/2026")),
        dict(kind="payment",amount="5.75",operation_date="2026-01-05",posting_date="2026-01-06",description="Pago recibido ficticio dos",**cite("05/01/2026")),
    ]
    return review


def later_card_period_content():
    return synthetic_pdf(["""Banco Plata
Estado de cuenta mensual · Tarjeta de Crédito
Periodo 01 feb 2026 al 28 feb 2026
Fecha de corte 28 feb 2026
Fecha límite de pago 10 mar 2026
Saldo anterior $150.00
Compras y cargos $20.00
Saldo actual $170.00
Fecha Fecha MXN
01/02/2026 02/02/2026 Compra ficticia segundo período $20.00
"""])


def later_card_period_review(source_content, card_account):
    from io import BytesIO
    from pypdf import PdfReader
    lines=(PdfReader(BytesIO(source_content)).pages[0].extract_text(extraction_mode="layout") or "").splitlines()
    def cite(prefix):
        for index,line in enumerate(lines,1):
            if line.strip().startswith(prefix):return dict(page=1,line=index,quote=line.strip())
        raise AssertionError("Cita sintética no generada")
    row_cite=cite("01/02/2026")
    return dict(intent="plata_credit_statement",card_account=card_account,ownership_confirmed=True,complete_review=True,unit="MXN",
        currency_evidence=cite("Fecha Fecha"),opening_balance="150.00",opening_evidence=dict(amount="150.00",**cite("Saldo anterior")),
        closing_balance="170.00",closing_evidence=dict(amount="170.00",**cite("Saldo actual")),
        rows=[dict(kind="purchase",amount="20.00",operation_date="2026-02-01",posting_date="2026-02-02",description="Compra ficticia segundo período",**row_cite)],
        published_totals={"purchase":dict(amount="20.00",**cite("Compras y cargos"))})


class PlataCreditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.cash_counter=0
        self.path = Path(self.tmp.name) / "inbox.sqlite3"
        self.content = content()
        with Inbox(self.path) as inbox:
            self.doc = inbox.upload(self.content, "estado-ficticio.pdf")
        self.book = PlataCreditBook(self.path); self.addCleanup(self.book.close)
        self.financial = FinancialBook(self.path); self.addCleanup(self.financial.close)

    def review(self):
        return make_review(self.content)

    def test_document_routes_to_credit_lane_only(self):
        result = analyze(self.content)
        self.assertTrue(result["credit_statement"])
        self.assertEqual(set(result["views"]), {"credit"})

    def test_pdf_reader_recovers_period_and_reviewable_rows(self):
        preview = PlataCreditReader().read_pdf(self.content)
        self.assertEqual((preview["period_start"], preview["period_end"]), ("2026-01-01", "2026-01-31"))
        self.assertEqual([row["kind"] for row in preview["rows"]], ["purchase", "payment"])

    def test_image_ocr_credit_review_uses_local_original_lines_and_blocks_low_confidence(self):
        image=Image.new("RGB",(240,120),"white");output=BytesIO();image.save(output,format="PNG");data=output.getvalue()
        from pypdf import PdfReader
        source_lines=(PdfReader(BytesIO(self.content)).pages[0].extract_text(extraction_mode="layout") or "").splitlines()
        evidence=ImageEvidence(sha256(data).hexdigest(),(240,120),(240,120),False,"PNG","eng+spa",
            tuple(OcrLine(f"fixture-{n}",line,Decimal("99"),(0,n*2,10,2),(),1) for n,line in enumerate(source_lines,1)),())
        with patch("finanzas.imaging.LocalOcr",return_value=FixedEngine(evidence)):
            with Inbox(self.path) as inbox:doc=inbox.upload(data,"imagen-ficticia.png")
        self.assertTrue(doc["result"]["credit_statement"])
        self.assertEqual(doc["result"]["views"]["credit"]["mode"],"ocr")
        plan=self.book.preview(doc["id"],revision=1,review=make_review(self.content))
        self.assertTrue(plan["can_confirm"],plan["issues"])
        low_data=data+b"x"
        low=evidence.__class__(sha256(low_data).hexdigest(),evidence.original_size,evidence.working_size,evidence.orientation_applied,evidence.image_format,evidence.languages,
            tuple(OcrLine(line.id,line.text,Decimal("80"),line.box,line.words,line.page_number) for line in evidence.lines),())
        with patch("finanzas.imaging.LocalOcr",return_value=FixedEngine(low)):
            with Inbox(self.path) as inbox:low_doc=inbox.upload(low_data,"imagen-ficticia-baja.png")
        self.assertFalse(low_doc["result"].get("views",{}).get("credit",{}).get("reconciled",False))

    def test_real_local_tesseract_reads_synthetic_credit_statement_image(self):
        lines=["Banco Plata", "Estado de cuenta mensual Tarjeta de Credito",
            "Periodo 01 ene 2026 al 31 ene 2026", "Fecha de corte 31 ene 2026",
            "Fecha limite de pago 10 feb 2026", "Saldo anterior $100.00", "Saldo actual $100.00"]
        image=Image.new("RGB",(3000,1100),"white");draw=ImageDraw.Draw(image);font=None
        for candidate in ("DejaVuSans.ttf","C:/Windows/Fonts/arial.ttf","C:/Windows/Fonts/consola.ttf"):
            try:font=ImageFont.truetype(candidate,48);break
            except OSError:continue
        if font is None:font=ImageFont.load_default(size=48)
        for index,line in enumerate(lines):draw.text((80,60+index*125),line,font=font,fill="black")
        output=BytesIO();image.save(output,format="PNG");data=output.getvalue()
        from finanzas.imaging import LocalOcr
        result=analyze(data,institution="plata",engine=LocalOcr(languages="spa+eng"))
        self.assertTrue(result.get("credit_statement"),result.get("issues"))
        self.assertEqual(result["views"]["credit"]["mode"],"ocr")
        self.assertEqual(result["views"]["credit"]["data"]["pages"],1)
        self.assertEqual(result["views"]["credit"]["data"]["rows"],[])

    def test_plan_requires_exact_balance_and_published_totals_then_confirms_once(self):
        review = self.review()
        plan = self.book.preview(self.doc["id"], revision=1, review=review)
        self.assertTrue(plan["can_confirm"], plan["issues"])
        imported = self.book.confirm(self.doc["id"], revision=1, plan_hash=plan["plan_hash"], review=review)
        self.assertFalse(imported["duplicate"])
        duplicate = self.book.confirm(self.doc["id"], revision=1, plan_hash=plan["plan_hash"], review=review)
        self.assertTrue(duplicate["duplicate"])
        summary = self.book.summary()
        self.assertEqual(summary["documents"], 1)
        self.assertEqual(summary["accounts"][0]["liability"], "150.00")
        self.assertEqual(summary["accounts"][0]["purchases"], "60.00")
        self.assertEqual(summary["accounts"][0]["payments"], "10.00")

    def test_multiple_cards_keep_same_periods_and_liabilities_separate(self):
        second_content=synthetic_pdf(["""Banco Plata
Estado de cuenta mensual · Tarjeta de Crédito
Identificador ficticio de documento · tarjeta secundaria
Periodo 01 ene 2026 al 31 ene 2026
Fecha de corte 31 ene 2026
Fecha límite de pago 10 feb 2026
Saldo anterior $100.00
Compras y cargos $60.00
Pagos y abonos $10.00
Saldo actual $150.00
Fecha Fecha MXN
01/01/2026 02/01/2026 Compra ficticia $60.00
03/01/2026 04/01/2026 Pago recibido ficticio $10.00
"""])
        with Inbox(self.path) as inbox:second=inbox.upload(second_content,"documento-sintetico-distinto.pdf")
        first_review=self.review();first_review["card_account"]="principal"
        second_review=make_review(second_content);second_review["card_account"]="secundaria"
        for doc,review in ((self.doc,first_review),(second,second_review)):
            plan=self.book.preview(doc["id"],revision=1,review=review)
            self.assertTrue(plan["can_confirm"],plan["issues"])
            self.book.confirm(doc["id"],revision=1,plan_hash=plan["plan_hash"],review=review)
        accounts={account["card_account"]:account["liability"] for account in self.book.summary()["accounts"]}
        self.assertEqual(accounts,{"principal":"150.00","secundaria":"150.00"})
        payments=self.book.payment_overview()["payments"]
        self.assertEqual({item["card_account"] for item in payments},{"principal","secundaria"})
        with self.assertRaisesRegex(ValueError,"No mezcles pagos"):
            self.book.payment_plan(payment_ids=[item["id"] for item in payments],cash_movement_ids=["synthetic-no-cash"],
                ownership_confirmed=True,relationship_confirmed=True)

    def test_same_alias_keeps_consecutive_periods_in_one_card_history(self):
        review=self.review();review["card_account"]="principal"
        first=self.book.preview(self.doc["id"],revision=1,review=review)
        self.book.confirm(self.doc["id"],revision=1,plan_hash=first["plan_hash"],review=review)
        second_content=later_card_period_content()
        with Inbox(self.path) as inbox:second=inbox.upload(second_content,"estado-ficticio-periodo-siguiente.pdf")
        second_review=later_card_period_review(second_content,"principal")
        second_plan=self.book.preview(second["id"],revision=1,review=second_review)
        self.assertTrue(second_plan["can_confirm"],second_plan["issues"])
        self.book.confirm(second["id"],revision=1,plan_hash=second_plan["plan_hash"],review=second_review)
        summary=self.book.summary()
        self.assertEqual(len(summary["accounts"]),1)
        self.assertEqual(summary["accounts"][0]["card_account"],"principal")
        self.assertEqual(summary["accounts"][0]["through"],"2026-02-28")
        self.assertEqual(summary["accounts"][0]["liability"],"170.00")
        self.assertEqual(summary["accounts"][0]["purchases"],"80.00")

    def test_same_card_alias_rejects_overlapping_statement_and_plan_hash_binds_alias(self):
        second_content=synthetic_pdf(["""Banco Plata
Estado de cuenta mensual · Tarjeta de Crédito
Documento ficticio repetido con nueva huella
Periodo 01 ene 2026 al 31 ene 2026
Fecha de corte 31 ene 2026
Fecha límite de pago 10 feb 2026
Saldo anterior $100.00
Compras y cargos $60.00
Pagos y abonos $10.00
Saldo actual $150.00
Fecha Fecha MXN
01/01/2026 02/01/2026 Compra ficticia $60.00
03/01/2026 04/01/2026 Pago recibido ficticio $10.00
"""])
        with Inbox(self.path) as inbox:second=inbox.upload(second_content,"segundo-documento-sintetico.pdf")
        review=self.review();review["card_account"]="principal"
        first=self.book.preview(self.doc["id"],revision=1,review=review)
        changed_alias=dict(review,card_account="secundaria")
        with self.assertRaisesRegex(ValueError,"plan cambió"):
            self.book.confirm(self.doc["id"],revision=1,plan_hash=first["plan_hash"],review=changed_alias)
        self.book.confirm(self.doc["id"],revision=1,plan_hash=first["plan_hash"],review=review)
        duplicate_review=make_review(second_content);duplicate_review["card_account"]="principal"
        duplicate=self.book.preview(second["id"],revision=1,review=duplicate_review)
        self.assertFalse(duplicate["can_confirm"])
        self.assertTrue(any("superpuesto" in issue for issue in duplicate["issues"]))
        with self.assertRaisesRegex(ValueError,"superpuesto"):
            self.book.confirm(second["id"],revision=1,plan_hash=duplicate["plan_hash"],review=duplicate_review)

    def test_adjacent_period_balance_mismatch_blocks_preview_for_that_card_only(self):
        review=self.review();review["card_account"]="principal"
        first=self.book.preview(self.doc["id"],revision=1,review=review)
        self.book.confirm(self.doc["id"],revision=1,plan_hash=first["plan_hash"],review=review)
        bad_content=later_card_period_content().replace(b"Saldo anterior $150.00",b"Saldo anterior $151.00").replace(b"Saldo actual $170.00",b"Saldo actual $171.00")
        with Inbox(self.path) as inbox:bad_doc=inbox.upload(bad_content,"estado-sintetico-saldo-inicial-incompatible.pdf")
        bad_review=later_card_period_review(bad_content,"principal")
        bad_review["opening_balance"]="151.00";bad_review["opening_evidence"]["amount"]="151.00"
        bad_review["closing_balance"]="171.00";bad_review["closing_evidence"]["amount"]="171.00"
        blocked=self.book.preview(bad_doc["id"],revision=1,review=bad_review)
        self.assertFalse(blocked["can_confirm"])
        self.assertTrue(any("Saldo inicial no coincide" in issue for issue in blocked["issues"]))

    def test_card_alias_is_required_and_rejects_full_card_number(self):
        for alias in ("", "1" * 16, "tarjeta personal"):
            with self.subTest(alias=alias):
                review=self.review();review["card_account"]=alias
                plan=self.book.preview(self.doc["id"],revision=1,review=review)
                self.assertFalse(plan["can_confirm"])
                self.assertTrue(any("alias estable" in issue for issue in plan["issues"]))

    def test_legacy_primary_card_identity_is_migrated_to_principal(self):
        review=self.review();plan=self.book.preview(self.doc["id"],revision=1,review=review)
        self.book.confirm(self.doc["id"],revision=1,plan_hash=plan["plan_hash"],review=review)
        self.book.db.execute("DROP TABLE plata_credit_schema_migrations")
        self.book.db.execute("UPDATE plata_credit_periods SET account='plata:credit:primary'")
        self.book.close()
        self.book=PlataCreditBook(self.path);self.addCleanup(self.book.close)
        self.assertEqual(self.book.summary()["accounts"][0]["card_account"],"principal")

    def test_new_primary_alias_is_not_rewritten_on_reopen(self):
        review=self.review();review["card_account"]="primary"
        plan=self.book.preview(self.doc["id"],revision=1,review=review)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.book.confirm(self.doc["id"],revision=1,plan_hash=plan["plan_hash"],review=review)
        self.book.close()
        self.book=PlataCreditBook(self.path);self.addCleanup(self.book.close)
        self.assertEqual(self.book.summary()["accounts"][0]["card_account"],"primary")
        self.assertEqual(self.book.db.execute("SELECT account FROM plata_credit_periods").fetchone()[0],"plata:credit:primary")

    def test_compensating_omission_in_category_total_remains_pending(self):
        review = self.review(); review["published_totals"]["purchase"]["amount"] = "59.99"
        plan = self.book.preview(self.doc["id"], revision=1, review=review)
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("total publicado" in issue for issue in plan["issues"]))

    def test_row_fields_must_match_cited_source_and_one_line_cannot_be_reused(self):
        for field,value in (("amount","30.00"),("operation_date","2026-01-09"),("posting_date","2026-01-10"),("description","Compra alterada")):
            with self.subTest(field=field):
                review=self.review();review["rows"][0][field]=value
                plan=self.book.preview(self.doc["id"],revision=1,review=review)
                self.assertFalse(plan["can_confirm"])
                self.assertTrue(any("no coinciden" in issue for issue in plan["issues"]))
        review=self.review();review["rows"].append(dict(review["rows"][0]))
        plan=self.book.preview(self.doc["id"],revision=1,review=review)
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("reutilizarse" in issue or "omite o duplica" in issue for issue in plan["issues"]))

    def test_compensating_omitted_interest_and_refund_are_blocked_even_when_balance_matches(self):
        data=synthetic_pdf(["""Banco Plata
Estado de cuenta mensual · Tarjeta de Crédito
Periodo 01 ene 2026 al 31 ene 2026
Fecha de corte 31 ene 2026
Fecha límite de pago 10 feb 2026
Saldo anterior $100.00
Compras y cargos $60.00
Pagos y abonos $10.00
Intereses $20.00
Devoluciones $20.00
Saldo actual $150.00
Fecha Fecha MXN
01/01/2026 02/01/2026 Compra ficticia $60.00
03/01/2026 04/01/2026 Pago recibido ficticio $10.00
05/01/2026 06/01/2026 Interes ordinario $20.00
07/01/2026 08/01/2026 Devolucion comercio $20.00
"""])
        with Inbox(self.path) as inbox: doc=inbox.upload(data,"estado-sintetico.pdf")
        review=make_review(data)
        from io import BytesIO
        from pypdf import PdfReader
        lines=(PdfReader(BytesIO(data)).pages[0].extract_text(extraction_mode="layout") or "").splitlines()
        def cite(prefix):
            return next(dict(page=1,line=i,quote=line.strip()) for i,line in enumerate(lines,1) if line.strip().startswith(prefix))
        review["published_totals"]["interest"]=dict(amount="20.00",**cite("Intereses"))
        review["published_totals"]["refund"]=dict(amount="20.00",**cite("Devoluciones"))
        plan=self.book.preview(doc["id"],revision=1,review=review)
        self.assertFalse(plan["can_confirm"],plan)
        self.assertTrue(any("omite o duplica" in issue for issue in plan["issues"]))

    def test_row_quote_must_match_page_and_line_and_unknown_stays_blocked(self):
        review = self.review(); review["rows"][0]["quote"] = "línea distinta"
        plan = self.book.preview(self.doc["id"], revision=1, review=review)
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("cita" in issue for issue in plan["issues"]))

    def test_currency_conversion_or_missing_mxn_evidence_blocks_import(self):
        review=self.review();review["unit"]="USD"
        plan=self.book.preview(self.doc["id"],revision=1,review=review)
        self.assertFalse(plan["can_confirm"]);self.assertTrue(any("no se convierte" in issue for issue in plan["issues"]))
        review=self.review();review["currency_evidence"]["quote"]="Moneda sin unidad"
        plan=self.book.preview(self.doc["id"],revision=1,review=review)
        self.assertFalse(plan["can_confirm"]);self.assertTrue(any("evidencia publicada" in issue for issue in plan["issues"]))

    def test_unknown_direction_blocks_even_when_global_balance_could_match(self):
        review=self.review();review["rows"][0]["kind"]="unmapped"
        plan=self.book.preview(self.doc["id"],revision=1,review=review)
        self.assertFalse(plan["can_confirm"]);self.assertTrue(any("sin tratamiento" in issue for issue in plan["issues"]))

    def test_rollback_on_storage_failure_preserves_retry(self):
        review = self.review(); plan = self.book.preview(self.doc["id"], revision=1, review=review)
        self.book.db.execute("CREATE TRIGGER reject_credit_row BEFORE INSERT ON plata_credit_rows BEGIN SELECT RAISE(ABORT,'synthetic rollback'); END")
        with self.assertRaises(Exception):
            self.book.confirm(self.doc["id"], revision=1, plan_hash=plan["plan_hash"], review=review)
        self.assertEqual(self.book.summary()["documents"], 0)
        self.assertEqual(self.book.db.execute("SELECT COUNT(*) FROM plata_credit_periods").fetchone()[0], 0)
        self.book.db.execute("DROP TRIGGER reject_credit_row")
        self.assertFalse(self.book.confirm(self.doc["id"], revision=1, plan_hash=plan["plan_hash"], review=review)["duplicate"])

    def cash_withdrawal(self, amount="10.00", description="Pago tarjeta de crédito", unit="MXN"):
        self.cash_counter+=1
        source=b"fixture bancario ficticio"+str(self.cash_counter).encode()
        identifier=self.book.store.register_document(source,"plata",date(2026,1,1),date(2026,2,28))
        self.book.store.review_document(identifier,"approved","fixture local")
        account="plata:debit:synthetic-"+unit.lower()
        movement=Movement(movement_id("plata",account,"cash-payment-"+str(self.cash_counter)),account,unit,
            date(2026,2,self.cash_counter),Kind.WITHDRAWAL,Decimal(amount),Evidence(identifier,"página 1, línea 7"),Origin.UNKNOWN)
        self.book.store.record_many([movement])
        record=dict(id=movement.id,kind=movement.kind.value,account=movement.account,unit=movement.unit,amount=str(movement.amount),
            effective_date=movement.effective_date.isoformat(),lane="debit",description=description,category="payment",
            evidence=dict(document_id=identifier,locator=movement.evidence.locator))
        self.book.db.execute("INSERT INTO book_batches(document_id,source_revision,plan_hash,plan_json) VALUES(?,?,?,?)",
            (identifier,1,"synthetic",json.dumps(dict(movements=[record]))))
        return movement

    def import_credit_payment(self):
        review=self.review();plan=self.book.preview(self.doc["id"],revision=1,review=review)
        self.book.confirm(self.doc["id"],revision=1,plan_hash=plan["plan_hash"],review=review)
        return self.book.db.execute("SELECT row_id FROM plata_credit_rows WHERE kind='payment'").fetchone()[0]

    def test_manual_payment_link_is_explicit_audited_and_does_not_change_balances(self):
        payment_id=self.import_credit_payment();cash=self.cash_withdrawal()
        overview=self.book.payment_overview()
        self.assertEqual(len(overview["payments"]),1);self.assertEqual(len(overview["cash_withdrawals"]),1);self.assertEqual(overview["links"],[])
        blocked=self.book.payment_plan(payment_id,cash.id,ownership_confirmed=False)
        self.assertFalse(blocked["can_confirm"])
        plan=self.book.payment_plan(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        before_cash=self.book.store.load_ledger().balances()
        confirmed=self.book.confirm_payment_link(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])
        self.assertEqual(confirmed["status"],"linked")
        self.assertEqual(self.book.store.load_ledger().balances(),before_cash)
        self.assertEqual(self.book.payment_overview()["links"][0]["payment"]["evidence"]["quote"],self.review()["rows"][1]["quote"])
        duplicate=self.book.confirm_payment_link(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True,plan_hash=confirmed["plan_hash"])
        self.assertTrue(duplicate["duplicate"])
        with self.assertRaisesRegex(ValueError,"idempotencia"):
            self.book.confirm_payment_link(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True,plan_hash="stale-retry")
        self.assertEqual(self.book.summary()["payments_linked"],1)

    def test_partial_bank_withdrawals_group_exactly_one_card_payment_atomically(self):
        payment_id=self.import_credit_payment()
        first=self.cash_withdrawal("4.25","Pago parcial ficticio 1")
        second=self.cash_withdrawal("5.75","Pago parcial ficticio 2")
        before=self.book.store.load_ledger().balances()
        plan=self.book.payment_plan(payment_id,cash_movement_ids=[second.id,first.id],
            ownership_confirmed=True,relationship_confirmed=True)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.assertEqual({item["amount"] for item in plan["cash_withdrawals"]},{"4.25","5.75"})
        confirmed=self.book.confirm_payment_link(payment_id,cash_movement_ids=[first.id,second.id],
            ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])
        self.assertEqual(confirmed["status"],"linked")
        self.assertEqual(self.book.store.load_ledger().balances(),before)
        overview=self.book.payment_overview()
        self.assertEqual(len(overview["links"]),1)
        self.assertEqual(overview["links"][0]["status"],"linked")
        self.assertEqual(len(overview["links"][0]["current_cash_withdrawals"]),2)
        self.assertEqual(overview["cash_withdrawals"],[])
        self.assertEqual(self.book.summary()["payments_linked"],1)
        self.assertEqual(self.book.summary()["payments_unlinked"],0)
        retry=self.book.confirm_payment_link(payment_id,cash_movement_ids=[first.id,second.id],
            ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])
        self.assertTrue(retry["duplicate"])
        self.assertEqual(self.book.db.execute("SELECT COUNT(*) FROM plata_credit_payment_group_legs").fetchone()[0],2)

    def test_multiple_card_payments_group_with_selected_withdrawals_exactly_and_idempotently(self):
        source=multi_payment_content()
        with Inbox(self.path) as inbox:doc=inbox.upload(source,"estado-con-pagos-ficticio.pdf")
        review=multi_payment_review(source)
        imported_plan=self.book.preview(doc["id"],revision=1,review=review)
        self.assertTrue(imported_plan["can_confirm"],imported_plan["issues"])
        self.book.confirm(doc["id"],revision=1,plan_hash=imported_plan["plan_hash"],review=review)
        payment_ids=[row[0] for row in self.book.db.execute("SELECT row_id FROM plata_credit_rows WHERE document_id=? AND kind='payment' ORDER BY row_id",(doc["id"],))]
        self.assertEqual(len(payment_ids),2)
        first=self.cash_withdrawal("4.25","Pago bancario ficticio uno")
        second=self.cash_withdrawal("5.75","Pago bancario ficticio dos")
        before=self.book.store.load_ledger().balances()
        incompatible=self.book.payment_plan(payment_ids=payment_ids[:1],cash_movement_ids=[first.id,second.id],
            ownership_confirmed=True,relationship_confirmed=True)
        self.assertFalse(incompatible["can_confirm"])
        plan=self.book.payment_plan(payment_ids=payment_ids,cash_movement_ids=[second.id,first.id],
            ownership_confirmed=True,relationship_confirmed=True)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.assertEqual(plan["payment_total"],"10.00")
        confirmed=self.book.confirm_payment_link(payment_ids=payment_ids,cash_movement_ids=[first.id,second.id],
            ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])
        self.assertEqual(confirmed["status"],"linked")
        self.assertEqual(self.book.store.load_ledger().balances(),before)
        overview=self.book.payment_overview()
        self.assertEqual(len(overview["links"]),1)
        self.assertEqual(len(overview["links"][0]["payments"]),2)
        self.assertEqual(len(overview["links"][0]["current_cash_withdrawals"]),2)
        self.assertEqual(self.book.summary()["payments_linked"],2)
        self.assertEqual(self.book.summary()["payments_unlinked"],0)
        retry=self.book.confirm_payment_link(payment_ids=payment_ids,cash_movement_ids=[first.id,second.id],
            ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])
        self.assertTrue(retry["duplicate"])
        mismatch=self.book.payment_plan(payment_ids=[payment_ids[0]],cash_movement_ids=[first.id],
            ownership_confirmed=True,relationship_confirmed=True)
        self.assertFalse(mismatch["can_confirm"])
        self.assertFalse(mismatch.get("duplicate",False))
        version=self.book.store._current()[first.id][0]
        replacement=Movement(first.id,first.account,"MXN",first.effective_date,Kind.WITHDRAWAL,
            Decimal("4.24"),first.evidence,Origin.UNKNOWN)
        self.book.store.record_many([replacement],corrections={first.id:(version,"fixture corrige retiro agrupado")})
        self.assertEqual(self.book.payment_overview()["links"][0]["status"],"pending")
        self.assertEqual(self.book.summary()["payments_linked"],0)
        self.assertEqual(self.book.summary()["payments_unlinked"],2)

    def test_multiple_payment_selection_cannot_mix_statement_documents(self):
        payment_id=self.import_credit_payment()
        other_content=synthetic_pdf(["""Banco Plata
Estado de cuenta mensual · Tarjeta de Crédito
Documento sintético distinto
Periodo 01 ene 2026 al 31 ene 2026
Fecha de corte 31 ene 2026
Fecha límite de pago 10 feb 2026
Saldo anterior $100.00
Compras y cargos $60.00
Pagos y abonos $10.00
Saldo actual $150.00
Fecha Fecha MXN
01/01/2026 02/01/2026 Compra ficticia $60.00
03/01/2026 04/01/2026 Pago recibido ficticio $10.00
"""])
        with Inbox(self.path) as inbox:other_doc=inbox.upload(other_content,"otro-estado-sintetico.pdf")
        other_review=make_review(other_content);other_review["card_account"]="secundaria"
        other_plan=self.book.preview(other_doc["id"],revision=1,review=other_review)
        self.book.confirm(other_doc["id"],revision=1,plan_hash=other_plan["plan_hash"],review=other_review)
        other_id=self.book.db.execute("SELECT row_id FROM plata_credit_rows WHERE document_id=? AND kind='payment'",(other_doc["id"],)).fetchone()[0]
        cash=self.cash_withdrawal("20.00")
        with self.assertRaisesRegex(ValueError,"estados de cuenta o cortes distintos"):
            self.book.payment_plan(payment_ids=[payment_id,other_id],cash_movement_ids=[cash.id],
                ownership_confirmed=True,relationship_confirmed=True)

    def test_multi_payment_group_rollback_keeps_all_selected_legs_available_for_retry(self):
        source=multi_payment_content()
        with Inbox(self.path) as inbox:doc=inbox.upload(source,"estado-con-pagos-ficticio.pdf")
        review=multi_payment_review(source);imported=self.book.preview(doc["id"],revision=1,review=review)
        self.book.confirm(doc["id"],revision=1,plan_hash=imported["plan_hash"],review=review)
        ids=[r[0] for r in self.book.db.execute("SELECT row_id FROM plata_credit_rows WHERE document_id=? AND kind='payment' ORDER BY row_id",(doc["id"],))]
        cash=self.cash_withdrawal("10.00")
        plan=self.book.payment_plan(payment_ids=ids,cash_movement_ids=[cash.id],ownership_confirmed=True,relationship_confirmed=True)
        self.book.db.execute("CREATE TRIGGER reject_payment_group_payment BEFORE INSERT ON plata_credit_payment_group_payments BEGIN SELECT RAISE(ABORT,'synthetic rollback'); END")
        with self.assertRaises(Exception):
            self.book.confirm_payment_link(payment_ids=ids,cash_movement_ids=[cash.id],ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])
        self.assertEqual(self.book.db.execute("SELECT COUNT(*) FROM plata_credit_payment_groups").fetchone()[0],0)
        self.assertEqual(self.book.db.execute("SELECT COUNT(*) FROM plata_credit_payment_group_legs").fetchone()[0],0)
        self.assertEqual(self.book.summary()["payments_linked"],0)
        self.book.db.execute("DROP TRIGGER reject_payment_group_payment")
        self.assertEqual(self.book.confirm_payment_link(payment_ids=ids,cash_movement_ids=[cash.id],ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])["status"],"linked")

    def test_partial_group_rejects_wrong_sum_duplicate_or_reused_legs(self):
        payment_id=self.import_credit_payment()
        first=self.cash_withdrawal("4.00")
        second=self.cash_withdrawal("5.99")
        wrong=self.book.payment_plan(payment_id,cash_movement_ids=[first.id,second.id],
            ownership_confirmed=True,relationship_confirmed=True)
        self.assertFalse(wrong["can_confirm"])
        with self.assertRaisesRegex(ValueError,"lista válida|distintos"):
            self.book.payment_plan(payment_id,cash_movement_ids=[first.id,first.id],
                ownership_confirmed=True,relationship_confirmed=True)
        second=self.cash_withdrawal("6.00")
        plan=self.book.payment_plan(payment_id,cash_movement_ids=[first.id,second.id],
            ownership_confirmed=True,relationship_confirmed=True)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.book.confirm_payment_link(payment_id,cash_movement_ids=[first.id,second.id],
            ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])
        another_payment="synthetic-other-card-payment"
        source=self.book.db.execute("SELECT document_id,operation_date,posting_date,amount,description,locator,quote FROM plata_credit_rows WHERE row_id=?",(payment_id,)).fetchone()
        self.book.db.execute("INSERT INTO plata_credit_rows(row_id,document_id,operation_date,posting_date,kind,amount,description,locator,quote) VALUES(?,?,?,?,?,?,?,?,?)",
            (another_payment,source[0],source[1],source[2],"payment",source[3],source[4],source[5],source[6]))
        reused=self.book.payment_plan(another_payment,cash_movement_ids=[first.id,second.id],
            ownership_confirmed=True,relationship_confirmed=True)
        self.assertFalse(reused["can_confirm"])
        self.assertFalse(reused.get("duplicate",False))

    def test_partial_group_rejects_foreign_unit_and_more_than_ten_legs(self):
        payment_id=self.import_credit_payment()
        first=self.cash_withdrawal("4.00")
        second=self.cash_withdrawal("6.00",unit="USD")
        blocked=self.book.payment_plan(payment_id,cash_movement_ids=[first.id,second.id],
            ownership_confirmed=True,relationship_confirmed=True)
        self.assertFalse(blocked["can_confirm"])
        self.assertIn("suma Decimal",blocked["issues"][0])
        with self.assertRaisesRegex(ValueError,"diez retiros"):
            self.book.payment_plan(payment_id,cash_movement_ids=[f"fake-{n}" for n in range(11)],
                ownership_confirmed=True,relationship_confirmed=True)

    def test_partial_group_rolls_back_all_legs_and_correction_invalidates_whole_link(self):
        payment_id=self.import_credit_payment()
        first=self.cash_withdrawal("4.00")
        second=self.cash_withdrawal("6.00")
        plan=self.book.payment_plan(payment_id,cash_movement_ids=[first.id,second.id],
            ownership_confirmed=True,relationship_confirmed=True)
        self.book.db.execute("CREATE TRIGGER reject_payment_group_leg BEFORE INSERT ON plata_credit_payment_group_legs BEGIN SELECT RAISE(ABORT,'synthetic rollback'); END")
        with self.assertRaises(Exception):
            self.book.confirm_payment_link(payment_id,cash_movement_ids=[first.id,second.id],
                ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])
        self.assertEqual(self.book.db.execute("SELECT COUNT(*) FROM plata_credit_payment_groups").fetchone()[0],0)
        self.assertEqual(self.book.db.execute("SELECT COUNT(*) FROM plata_credit_payment_group_legs").fetchone()[0],0)
        self.assertEqual(self.book.summary()["payments_linked"],0)
        self.book.db.execute("DROP TRIGGER reject_payment_group_leg")
        self.book.confirm_payment_link(payment_id,cash_movement_ids=[first.id,second.id],
            ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])
        version=self.book.store._current()[second.id][0]
        replacement=Movement(second.id,second.account,"MXN",second.effective_date,Kind.WITHDRAWAL,
            Decimal("5.00"),second.evidence,Origin.UNKNOWN)
        self.book.store.record_many([replacement],corrections={second.id:(version,"fixture actualiza un pago parcial")})
        overview=self.book.payment_overview()
        self.assertEqual(overview["links"][0]["status"],"pending")
        self.assertEqual(sum(item is not None for item in overview["links"][0]["current_cash_withdrawals"]),1)
        self.assertEqual(self.book.summary()["payments_linked"],0)
        self.assertEqual(self.book.summary()["payments_unlinked"],1)

    def test_payment_link_rollback_is_atomic_and_retryable(self):
        payment_id=self.import_credit_payment();cash=self.cash_withdrawal()
        plan=self.book.payment_plan(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True)
        self.book.db.execute("CREATE TRIGGER reject_payment_link BEFORE INSERT ON plata_credit_payment_links BEGIN SELECT RAISE(ABORT,'synthetic rollback'); END")
        with self.assertRaises(Exception):
            self.book.confirm_payment_link(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])
        self.assertEqual(self.book.summary()["payments_linked"],0)
        self.book.db.execute("DROP TRIGGER reject_payment_link")
        self.assertEqual(self.book.confirm_payment_link(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])["status"],"linked")

    def test_payment_link_rejects_unequal_or_reused_and_requires_manual_relationship_review(self):
        payment_id=self.import_credit_payment();cash=self.cash_withdrawal("9.99")
        self.assertFalse(self.book.payment_plan(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True)["can_confirm"])
        other=self.cash_withdrawal("10.00","Retiro en efectivo")
        self.assertFalse(self.book.payment_plan(payment_id,other.id,ownership_confirmed=True)["can_confirm"])
        plan=self.book.payment_plan(payment_id,other.id,ownership_confirmed=True,relationship_confirmed=True)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.book.confirm_payment_link(payment_id,other.id,ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])
        another=self.cash_withdrawal("10.00")
        self.assertFalse(self.book.payment_plan(payment_id,another.id,ownership_confirmed=True,relationship_confirmed=True)["can_confirm"])

    def test_reused_cash_leg_is_rejected_not_reported_as_duplicate(self):
        payment_id=self.import_credit_payment();cash=self.cash_withdrawal()
        plan=self.book.payment_plan(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True)
        self.book.confirm_payment_link(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])
        other_payment="synthetic-other-card-payment"
        source=self.book.db.execute("SELECT document_id,operation_date,posting_date,amount,description,locator,quote FROM plata_credit_rows WHERE row_id=?",(payment_id,)).fetchone()
        self.book.db.execute("INSERT INTO plata_credit_rows(row_id,document_id,operation_date,posting_date,kind,amount,description,locator,quote) VALUES(?,?,?,?,?,?,?,?,?)",
            (other_payment,source[0],source[1],source[2],"payment",source[3],source[4],source[5],source[6]))
        blocked=self.book.payment_plan(other_payment,cash.id,ownership_confirmed=True,relationship_confirmed=True)
        self.assertFalse(blocked["can_confirm"])
        self.assertFalse(blocked.get("duplicate",False))
        with self.assertRaises(ValueError):
            self.book.confirm_payment_link(other_payment,cash.id,ownership_confirmed=True,relationship_confirmed=True,plan_hash=blocked["plan_hash"])

    def test_changed_linked_withdrawal_is_pending_and_not_counted_reconciled(self):
        payment_id=self.import_credit_payment();cash=self.cash_withdrawal()
        plan=self.book.payment_plan(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True)
        self.book.confirm_payment_link(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])
        replacement=Movement(cash.id,cash.account,"MXN",date(2026,2,self.cash_counter),Kind.WITHDRAWAL,Decimal("20.00"),cash.evidence,Origin.UNKNOWN)
        version=self.book.store._current()[cash.id][0]
        self.book.store.record_many([replacement],corrections={cash.id:(version,"fixture change tests stale link")})
        overview=self.book.payment_overview()
        self.assertEqual(overview["links"][0]["status"],"pending")
        self.assertEqual(self.book.summary()["payments_linked"],0)
        self.assertEqual(self.book.summary()["payments_unlinked"],1)
        with self.assertRaisesRegex(ValueError,"cambió"):
            self.book.confirm_payment_link(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])

    def test_changed_cash_book_invalidates_prepared_payment_link(self):
        payment_id=self.import_credit_payment();cash=self.cash_withdrawal()
        plan=self.book.payment_plan(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True)
        self.cash_withdrawal("1.00","Retiro de prueba")
        with self.assertRaisesRegex(ValueError,"cambió"):
            self.book.confirm_payment_link(payment_id,cash.id,ownership_confirmed=True,relationship_confirmed=True,plan_hash=plan["plan_hash"])


class PlataCreditHttpTests(unittest.TestCase):
    setUp = test_intake.LocalHttpTests.setUp
    tearDown = test_intake.LocalHttpTests.tearDown
    request = test_intake.LocalHttpTests.request

    def test_http_import_and_dashboard_do_not_pollute_investment_ledger(self):
        source=content();doc=self.request('/api/upload',source,raw=True);review=make_review(source)
        plan=self.request('/api/documents/'+doc['id']+'/credit-plan',dict(revision=1,credit_review=review))
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.request('/api/documents/'+doc['id']+'/credit-confirm',dict(revision=1,plan_hash=plan['plan_hash'],credit_review=review))
        summary=self.request('/api/plata-credit')
        self.assertEqual(summary['documents'],1);self.assertEqual(summary['accounts'][0]['liability'],'150.00')
        self.assertEqual(self.request('/api/book')['movements'],0)
        payments=self.request('/api/plata-credit/payments')
        self.assertEqual(len(payments['payments']),1);self.assertEqual(payments['cash_withdrawals'],[])

    def test_http_payment_link_accepts_explicit_split_withdrawals(self):
        source=content();doc=self.request('/api/upload',source,raw=True);review=make_review(source)
        plan=self.request('/api/documents/'+doc['id']+'/credit-plan',dict(revision=1,credit_review=review))
        self.request('/api/documents/'+doc['id']+'/credit-confirm',dict(revision=1,plan_hash=plan['plan_hash'],credit_review=review))
        payment_id=self.request('/api/plata-credit/payments')['payments'][0]['id']
        path=Path(self.tmp.name)/'inbox.db';cash_ids=[]
        with FinancialBook(path) as book:
            for index,amount in enumerate(('4.25','5.75'),1):
                original=synthetic_pdf([f'Banco Plata\nPeriodo feb 2026\nPago parcial ficticio {index} $' + amount])
                identifier=book.store.register_document(original,'plata',date(2026,2,1),date(2026,2,28))
                book.store.review_document(identifier,'approved','fixture local')
                movement=Movement(movement_id('plata','plata:debit:http-fixture','split-'+str(index)),'plata:debit:http-fixture',
                    'MXN',date(2026,2,index),Kind.WITHDRAWAL,Decimal(amount),Evidence(identifier,f'página 1, línea {index+2}'),Origin.UNKNOWN)
                book.store.record_many([movement])
                record=dict(id=movement.id,kind=movement.kind.value,account=movement.account,unit=movement.unit,amount=amount,
                    effective_date=movement.effective_date.isoformat(),lane='debit',description=f'Pago parcial ficticio {index}',category='payment',
                    evidence=dict(document_id=identifier,locator=f'página 1, línea {index+2}'))
                book.db.execute('INSERT INTO book_batches(document_id,source_revision,plan_hash,plan_json) VALUES(?,?,?,?)',
                    (identifier,1,'synthetic-'+str(index),json.dumps(dict(movements=[record]))))
                cash_ids.append(movement.id)
        prepared=self.request('/api/plata-credit/payment-plan',dict(payment_id=payment_id,
            cash_movement_ids=cash_ids,ownership_confirmed=True,relationship_confirmed=True))
        self.assertTrue(prepared['can_confirm'],prepared['issues'])
        confirmed=self.request('/api/plata-credit/payment-confirm',dict(payment_id=payment_id,
            cash_movement_ids=cash_ids,ownership_confirmed=True,
            relationship_confirmed=True,plan_hash=prepared['plan_hash']))
        self.assertEqual(confirmed['status'],'linked')
        self.assertEqual(len(self.request('/api/plata-credit/payments')['links'][0]['cash_withdrawals']),2)


if __name__ == "__main__": unittest.main()
