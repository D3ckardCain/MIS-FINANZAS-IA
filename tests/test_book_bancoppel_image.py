"""Importación de un estado BanCoppel ficticio desde imagen OCR local."""
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import tempfile
import shutil
import unittest
from unittest.mock import patch
from PIL import Image, ImageDraw, ImageFont

from finanzas.book import FinancialBook
from finanzas.bancoppel import BanCoppelDebitReader
from finanzas.imaging import ImageEvidence, LocalOcr, OcrLine, read_statement_image
from finanzas.intake import Inbox
from tests.test_bancoppel import statement
from tests.test_images import FixedEngine


def image_fixture(*, confidence=Decimal('99'), text=None):
    text=text or statement()
    lines=('BanCoppel, S.A.','Moneda Nacional $',*text.splitlines())
    data=rendered_image(lines)
    digest=sha256(data).hexdigest()
    with Image.open(BytesIO(data)) as image: size=image.size
    evidence=ImageEvidence(digest,size,size,False,'PNG','spa+eng',
        tuple(OcrLine(f'ocr-{index}',line,confidence,(35,24+(index-1)*105,1800,60))
              for index,line in enumerate(lines,1)),())
    return data,evidence


def rendered_image(lines):
    try:font=ImageFont.truetype('DejaVuSans-Bold.ttf',48)
    except OSError:font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',48)
    image=Image.new('RGB',(5000,105*len(lines)+80),'white');draw=ImageDraw.Draw(image)
    for index,line in enumerate(lines):draw.text((35,24+index*105),line,font=font,fill='black')
    data=BytesIO();image.save(data,format='PNG');return data.getvalue()


class BanCoppelImageBookTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'inbox.sqlite3'
        self.book=FinancialBook(self.path);self.addCleanup(self.book.close)

    def upload(self, *, confidence=Decimal('99'), text=None):
        data,evidence=image_fixture(confidence=confidence,text=text)
        with patch('finanzas.imaging.LocalOcr',return_value=FixedEngine(evidence)):
            with Inbox(self.path) as inbox:return inbox.upload(data,'estado-BanCoppel-ficticio.png')

    def confirm(self,doc):
        plan=self.book.preview(doc['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        return plan,self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan['plan_hash'])

    def test_complete_image_confirms_with_row_summary_and_original_evidence(self):
        doc=self.upload();plan,result=self.confirm(doc)
        self.assertEqual(doc['result']['institution'],'bancoppel')
        self.assertEqual(doc['result']['views']['debit']['mode'],'ocr')
        self.assertEqual(plan['source_format'],'image_ocr')
        self.assertEqual(plan['ocr_evidence']['original_id'],doc['id'])
        self.assertTrue(plan['summary_ocr_evidence'])
        self.assertTrue(all(move.get('ocr_evidence',{}).get('id') for move in plan['movements']))
        self.assertEqual(result['plan_hash'],plan['plan_hash'])
        self.assertEqual(self.book.store.load_ledger().external_contributions('MXN'),0)
        self.book.close();self.book=FinancialBook(self.path);self.addCleanup(self.book.close)
        self.assertTrue(self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan['plan_hash'])['duplicate'])
        audit=self.book.confirmed_plan(doc['id'])
        self.assertEqual(audit['ocr_evidence'],plan['ocr_evidence'])
        self.assertEqual(audit['summary_ocr_evidence'],plan['summary_ocr_evidence'])
        self.assertEqual(self.book.summary()['documents'],1)

    def test_summary_after_detail_does_not_reclassify_oldest_withdrawal(self):
        text=statement()
        changes=(
            ("01/11 0.25 124.70","01/11 0.25 64.70"),
            ("01/05 0.80 124.45","01/05 0.80 64.45"),
            ("01/05 4.75 125.25","01/05 4.75 65.25"),
            ("12/20 20.00 130.00","12/20 20.00 70.00"),
            ("12/15 50.00 150.00\\nDEPOSITO EN EFECTIVO",
             "12/15 10.00 90.00\\nRETIRO SPEI Referencia: BC-20251215-0001"),
            ("100.00\\n50.00\\n20.00\\n0.25\\n4.75\\n0.80\\n124.70",
             "100.00\\n0.00\\n30.00\\n0.25\\n4.75\\n0.80\\n64.70"),
        )
        for old,new in changes:
            self.assertIn(old,text)
            text=text.replace(old,new,1)
        _,evidence=image_fixture(text=text)
        preview=BanCoppelDebitReader().read_ocr_lines(evidence.lines,evidence.document_id)
        self.assertTrue(preview.reconciled,(preview.issues,preview.detail_issues))
        oldest=preview.entries[0]
        self.assertEqual(oldest.direction,"withdrawal")
        self.assertEqual(oldest.category,"transfer")
        self.assertNotIn("Menos IVA Comisiones",oldest.description)
        row_number=next(i for i,line in enumerate(evidence.lines,1)
                        if line.text=="12/15 10.00 90.00")
        self.assertEqual((oldest.page,oldest.line),(1,row_number))

    def test_bancoppel_investment_image_keeps_document_observations(self):
        text="Período: 12/DIC./2025 AL 11/ENE./2026\\nInversiones Vigentes\\nPagaré 123 1,000.00"
        data,evidence=image_fixture(text=text)
        preview=read_statement_image(data,"bancoppel","investments",engine=FixedEngine(evidence))
        document=preview.document_preview
        self.assertEqual(preview.lane,"investments")
        self.assertEqual(document.lane,"investments")
        self.assertEqual(document.status,"review_required")
        self.assertTrue(any(row.section=="inversiones vigentes" for row in document.observations))
        self.assertTrue(any("Pagaré" in " ".join(row.cells) for row in document.observations))
        self.assertFalse(any("BanCoppel completo" in issue for issue in preview.issues))

    def test_low_confidence_ocr_stays_pending_without_movement_writes(self):
        doc=self.upload(confidence=Decimal('70'));plan=self.book.preview(doc['id'])
        self.assertFalse(plan['can_confirm'])
        self.assertTrue(any('Confianza OCR insuficiente' in issue for issue in plan['issues']))
        with self.assertRaises(ValueError):
            self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan.get('plan_hash',''))
        self.assertEqual(self.book.summary()['movements'],0)

    def test_mismatched_summary_or_account_identity_is_rejected(self):
        doc=self.upload(text=statement(commission='5.00'));plan=self.book.preview(doc['id'])
        self.assertFalse(plan['can_confirm'])
        original=self.upload();original_plan=self.book.preview(original['id'])
        self.book.confirm(original['id'],revision=original['revision'],plan_hash=original_plan['plan_hash'])
        conflicting=self.upload(text=statement().replace('111111111111111111','222222222222222222'))
        conflict_plan=self.book.preview(conflicting['id'])
        self.assertFalse(conflict_plan['can_confirm'])
        self.assertTrue(any('CLABE' in issue for issue in conflict_plan['issues']))
        self.assertEqual(self.book.summary()['documents'],1)

    def test_rollback_and_retry_confirm_the_image_once(self):
        doc=self.upload();plan=self.book.preview(doc['id']);self.assertTrue(plan['can_confirm'],plan['issues'])
        original=self.book.store.record_many
        def fail_after_write(rows):original(rows);raise RuntimeError('rollback fixture')
        with patch.object(self.book.store,'record_many',side_effect=fail_after_write):
            with self.assertRaises(RuntimeError):self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan['plan_hash'])
        self.assertEqual(self.book.summary()['documents'],0)
        self.assertEqual(self.book.summary()['movements'],0)
        self.assertIsNone(self.book.confirmed_plan(doc['id']))
        self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan['plan_hash'])
        self.assertEqual(self.book.summary()['documents'],1)

    @unittest.skipUnless(shutil.which('tesseract'),'Tesseract local no está disponible en este entorno')
    def test_real_local_tesseract_reads_or_safely_blocks_complete_fictional_image(self):
        text=statement().replace('111111111111111111','032180000118359719')
        text=text.replace('12/DIC./2025 AL 11/ENE./2026','12/DIC/2025 AL 11/ENE/2026')
        data=rendered_image(('BanCoppel, S.A.','Moneda Nacional $',*text.splitlines()))
        with Inbox(self.path) as inbox:doc=inbox.upload(data,'BanCoppel fixture ficticio.png')
        self.assertEqual(doc['result']['institution'],'bancoppel',doc['result']['issues'])
        plan=self.book.preview(doc['id'])
        lows=[(line['text'],line['confidence']) for line in doc['result']['ocr']['lines']
              if Decimal(str(line['confidence']))<Decimal('85')]
        if plan['can_confirm']:
            self.assertFalse(lows)
            self.assertTrue(self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan['plan_hash'])['movements'])
        else:
            self.assertTrue(lows,(plan['issues'],doc['result']['ocr']['issues']))
            self.assertTrue(any('Confianza OCR insuficiente' in issue or 'Baja confianza OCR' in issue
                                for issue in plan['issues']))
            self.assertEqual(self.book.summary()['movements'],0)


if __name__=='__main__':unittest.main()
