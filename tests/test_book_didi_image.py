"""Importación DiDi desde una sola imagen completa y fixtures ficticios."""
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
from finanzas.imaging import ImageEvidence, LocalOcr, OcrLine
from finanzas.intake import Inbox
from tests.test_didi import fixture
from tests.test_images import FixedEngine


def rendered_statement(*, new=True):
    pages, _ = fixture(new=new)
    lines = [re.sub(r"\s{2,}", " ", line).strip()
             for page in pages for line in page.splitlines() if line.strip()]
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 44)
    except OSError:
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 44)
    image = Image.new("RGB", (5000, 82 * len(lines) + 80), "white")
    draw = ImageDraw.Draw(image)
    for index, line in enumerate(lines):
        draw.text((35, 24 + index * 82), line, font=font, fill="black")
    data = BytesIO()
    image.save(data, format="PNG")
    return data.getvalue()


def fixed_image(*, confidence=Decimal("99"), new=True):
    pages, _ = fixture(new=new)
    texts = [line for page in pages for line in page.splitlines() if line.strip()]
    data = rendered_statement(new=new)
    identifier = sha256(data).hexdigest()
    with Image.open(BytesIO(data)) as image:
        size = image.size
    lines = tuple(OcrLine(f"ocr-{index}", text, confidence, (10, index * 30, 1200, 24))
                  for index, text in enumerate(texts, 1))
    evidence = ImageEvidence(identifier, size, size, False,
                             "PNG", "spa+eng", lines, ())
    return data, evidence


class DidiImageBookTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "inbox.sqlite3"
        self.book = FinancialBook(self.path)
        self.addCleanup(self.book.close)

    def upload(self, *, confidence=Decimal("99")):
        data, evidence = fixed_image(confidence=confidence)
        with patch("finanzas.imaging.LocalOcr", return_value=FixedEngine(evidence)):
            with Inbox(self.path) as inbox:
                return inbox.upload(data, "DiDi estado ficticio.png")

    def test_legacy_summary_layout_is_reviewable_from_complete_image(self):
        data, evidence = fixed_image(new=False)
        with patch("finanzas.imaging.LocalOcr", return_value=FixedEngine(evidence)):
            with Inbox(self.path) as inbox:
                doc = inbox.upload(data, "DiDi formato anterior ficticio.png")
        plan = self.book.preview(doc["id"])
        self.assertTrue(plan["can_confirm"], plan["issues"])
        self.assertEqual(plan["periods"][0]["final"], "131.00")
        self.assertTrue(plan["summary_ocr_evidence"])

    def test_complete_image_plan_confirms_once_and_persists_ocr_audit(self):
        doc = self.upload()
        self.assertEqual(doc["result"]["institution"], "didi")
        self.assertEqual({view["mode"] for view in doc["result"]["views"].values()}, {"ocr"})
        plan = self.book.preview(doc["id"])
        self.assertTrue(plan["can_confirm"], plan["issues"])
        self.assertEqual(plan["source_format"], "image_ocr")
        self.assertEqual(len(plan["periods"]), 1)
        self.assertTrue(plan["periods"][0]["shared_account"])
        self.assertTrue(all(movement.get("ocr_evidence", {}).get("id")
                            for movement in plan["movements"]))
        self.assertTrue(any("Rendimiento" in line["text"]
                            for line in plan["summary_ocr_evidence"]))
        digest = plan["plan_hash"]
        confirmed = self.book.confirm(doc["id"], revision=doc["revision"], plan_hash=digest)
        self.assertEqual(confirmed["plan_hash"], digest)
        audit = self.book.confirmed_plan(doc["id"])
        self.assertEqual(audit["ocr_evidence"], plan["ocr_evidence"])
        self.assertEqual(audit["summary_ocr_evidence"], plan["summary_ocr_evidence"])
        self.assertTrue(self.book.confirm(doc["id"], revision=doc["revision"],
                                          plan_hash=digest)["duplicate"])
        self.assertEqual(self.book.summary()["documents"], 1)

    def test_low_confidence_image_stays_pending_without_writes(self):
        doc = self.upload(confidence=Decimal("70"))
        plan = self.book.preview(doc["id"])
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("Baja confianza OCR" in issue for issue in plan["issues"]))
        with self.assertRaises(ValueError):
            self.book.confirm(doc["id"], revision=doc["revision"], plan_hash=plan.get("plan_hash", ""))
        self.assertEqual(self.book.summary()["movements"], 0)

    def test_real_local_tesseract_reads_complete_fictional_didi_image(self):
        result = LocalOcr(languages="spa+eng").read(rendered_statement())
        self.assertGreater(len(result.lines), 20)
        text = "\n".join(line.text for line in result.lines)
        self.assertIn("DiDi Cuenta", text)
        self.assertIn("Impuesto retenido", text)
        # La lectura real debe reconocer el estado completo; cualquier pérdida
        # relevante bloquea reconciliación e importación.
        from finanzas.didi import DidiReader
        preview = DidiReader().read_ocr_lines(result.lines, result.document_id)
        self.assertTrue(preview.reconciled, (preview.issues, preview.detail_issues, text))
        with Inbox(self.path) as inbox:
            doc = inbox.upload(rendered_statement(), "DiDi estado OCR ficticio.png")
        self.assertEqual(doc["result"]["institution"], "didi")
        plan = self.book.preview(doc["id"])
        # La confianza real cambia entre versiones de Tesseract y fuentes del
        # runner. Con OCR suficiente se confirma; con confianza baja debe
        # permanecer pendiente, sin convertir una lectura incierta en datos.
        if plan["can_confirm"]:
            self.book.confirm(doc["id"], revision=doc["revision"], plan_hash=plan["plan_hash"])
            self.assertTrue(self.book.confirmed_plan(doc["id"])["ocr_evidence"]["lines"])
        else:
            self.assertTrue(any("Baja confianza OCR" in issue for issue in plan["issues"]))
            self.assertEqual(self.book.summary()["movements"], 0)


if __name__ == "__main__":
    unittest.main()

