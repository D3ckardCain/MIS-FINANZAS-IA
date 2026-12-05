"""Importación Hey desde una imagen completa con OCR local y fixture sintético."""
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image, ImageDraw, ImageFont

from finanzas.book import FinancialBook
from finanzas.imaging import ImageEvidence, LocalOcr
from finanzas.intake import Inbox
from tests.test_hey import pages
from tests.test_images import FixedEngine


def rendered_statement():
    """Una imagen sintética con las tres secciones informativas del fixture Hey."""
    source = list(pages())
    source[0] += "\nMoneda: MXN"
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 42)
    except OSError:
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 42)
    lines = [line for page in source for line in page.splitlines() if line.strip()]
    step = 88
    image = Image.new("RGB", (6500, step * len(lines) + 50), "white")
    draw = ImageDraw.Draw(image)
    for index, line in enumerate(lines):
        y = 15 + index * step
        if "DIA CONCEPTO" in line:
            for x, text in ((35, "DIA CONCEPTO"), (2100, "CARGOS"),
                            (3600, "ABONOS"), (5100, "SALDO")):
                draw.text((x, y), text, font=font, fill="black")
        elif re.match(r"^\s*10\s+(?:DOC|TRA)\s", line):
            draw.text((35, y), line[:100].strip(), font=font, fill="black")
            for x, value in ((2100, line[100:115].strip()),
                             (3600, line[130:145].strip()),
                             (5100, line[160:175].strip())):
                if value:
                    draw.text((x, y), value, font=font, fill="black")
        elif re.match(r"^\d{2}/[A-Z][a-z]{2}/\d{4}", line):
            positions = (35, 800, 1500, 1950, 2400, 3200, 3750, 4300, 5100)
            for x, value in zip(positions, line.split()):
                draw.text((x, y), value, font=font, fill="black")
        elif re.match(r"^\d{7,}\s+\d+\.\d+%", line):
            positions = (35, 800, 1450, 2000, 2500, 2750, 3150, 3800, 4300, 4550, 4950)
            for x, value in zip(positions, line.split()):
                draw.text((x, y), value, font=font, fill="black")
        else:
            draw.text((35, y), line.strip(), font=font, fill="black")
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


class HeyImageBookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image = rendered_statement()
        cls.ocr = LocalOcr(languages="spa+eng").read(cls.image)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "inbox.sqlite3"
        self.book = FinancialBook(self.path)
        self.addCleanup(self.book.close)

    def upload(self, evidence=None):
        evidence = evidence or self.ocr
        with patch("finanzas.imaging.LocalOcr", return_value=FixedEngine(evidence)):
            with Inbox(self.path) as inbox:
                return inbox.upload(self.image, "Hey estado completo ficticio.png")

    def test_real_local_ocr_reconciles_and_confirms_with_audit(self):
        self.assertGreater(len(self.ocr.lines), 20)
        self.assertEqual(self.ocr.issues, ())
        doc = self.upload()
        self.assertEqual(doc["result"]["institution"], "hey")
        self.assertEqual({view["mode"] for view in doc["result"]["views"].values()}, {"ocr"})
        self.assertEqual({view["status"] for view in doc["result"]["views"].values()}, {"extracted"})
        self.assertTrue(all(view["reconciled"] for view in doc["result"]["views"].values()))
        plan = self.book.preview(doc["id"])
        self.assertTrue(plan["can_confirm"], plan["issues"])
        self.assertEqual(plan["source_format"], "image_ocr")
        self.assertEqual(plan["periods"][0]["unit"], "MXN")
        self.assertTrue(plan["ocr_evidence"]["lines"])
        self.assertTrue(all(movement["ocr_evidence"]["id"] for movement in plan["movements"]))
        self.assertTrue(all(contract["ocr_evidence"]["id"] for contract in plan["term_snapshots"]))
        confirmed = self.book.confirm(doc["id"], revision=doc["revision"], plan_hash=plan["plan_hash"])
        audit = self.book.confirmed_plan(doc["id"])
        self.assertEqual(confirmed["plan_hash"], plan["plan_hash"])
        self.assertEqual(audit["ocr_evidence"], plan["ocr_evidence"])
        self.assertTrue(self.book.confirm(doc["id"], revision=doc["revision"],
                                          plan_hash=plan["plan_hash"])["duplicate"])
        self.assertEqual(self.book.summary()["movements"], 4)

    def test_low_confidence_ocr_remains_pending_without_movements(self):
        lines = list(self.ocr.lines)
        lines[0] = replace(lines[0], confidence=Decimal("70"))
        evidence = replace(self.ocr, lines=tuple(lines), issues=("Baja confianza OCR: fixture",))
        doc = self.upload(evidence)
        self.assertTrue(all(not view["reconciled"] for view in doc["result"]["views"].values()))
        plan = self.book.preview(doc["id"])
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("Baja confianza OCR" in issue or "Confianza OCR insuficiente" in issue
                            for issue in plan["issues"]))
        with self.assertRaises(ValueError):
            self.book.confirm(doc["id"], revision=doc["revision"], plan_hash=plan.get("plan_hash", ""))
        self.assertEqual(self.book.summary()["movements"], 0)

    def test_rollback_keeps_original_and_retry_confirms_once(self):
        doc = self.upload()
        plan = self.book.preview(doc["id"])
        with patch.object(self.book.store, "record_many", side_effect=RuntimeError("rollback fixture")):
            with self.assertRaises(RuntimeError):
                self.book.confirm(doc["id"], revision=doc["revision"], plan_hash=plan["plan_hash"])
        with Inbox(self.path) as inbox:
            self.assertEqual(sha256(inbox.original(doc["id"])).hexdigest(), doc["id"])
        self.assertEqual(self.book.summary()["movements"], 0)
        self.assertIsNone(self.book.confirmed_plan(doc["id"]))
        self.book.confirm(doc["id"], revision=doc["revision"], plan_hash=plan["plan_hash"])
        self.assertEqual(self.book.summary()["movements"], 4)


if __name__ == "__main__":
    unittest.main()
