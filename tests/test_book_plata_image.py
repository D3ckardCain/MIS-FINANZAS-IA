"""Confirmación OCR de Plata con imagen y evidencia completamente ficticias."""
from decimal import Decimal
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from io import BytesIO
import re
from urllib.error import HTTPError
from urllib.request import urlopen
from PIL import Image,ImageDraw,ImageFont

from finanzas.book import FinancialBook
from finanzas.imaging import ImageEvidence, OcrLine
from finanzas.intake import Inbox
from finanzas.ledger import Kind
from finanzas.plata import PlataReader
from tests.test_images import FixedEngine, picture
from tests import test_intake
from tests.test_plata import source,row
from tests.test_plata import source_multiple_savings
from tests.test_book_plata import pages_with_explicit_fees


def image_fixture(*, confidence=Decimal('99'), pages=None, label='Banco Plata estado completo',multipage_tiff=False,blank_pages=()):
    complete=[page.replace('01 may 2026','30 abr 2026') for page in source()[:3]]
    page_texts=pages if pages is not None else complete
    if multipage_tiff:
        frames=[]
        for page_number in range(len(page_texts)):
            frame=Image.new('RGB',(1200,200),'white')
            if page_number+1 not in blank_pages:
                ImageDraw.Draw(frame).text((12,20),f'{label} página {page_number+1}',fill='black')
            frames.append(frame)
        output=BytesIO()
        frames[0].save(output,format='TIFF',save_all=True,append_images=frames[1:])
        data=output.getvalue()
        lines=tuple(OcrLine(f'ocr-{page_number}-{index}',line,confidence,
            (12,index*20,900,18),(),page_number)
            for page_number,page in enumerate(page_texts,1)
            for index,line in enumerate(page.splitlines(),1)
            if page_number not in blank_pages)
        image_format='TIFF';page_count=len(page_texts)
    else:
        data=picture([label])
        text='\n'.join(page_texts)
        lines=tuple(OcrLine(f'ocr-{index}',line,confidence,(12,index*20,900,18))
            for index,line in enumerate(text.splitlines(),1))
        image_format='PNG';page_count=1
    evidence=ImageEvidence(sha256(data).hexdigest(),(1200,200),(1200,200),False,
        image_format,'spa+eng',lines,(),page_count)
    return data,evidence

def rendered_statement():
    pages=[page.replace('01 may 2026','30 abr 2026') for page in source()[:3]]
    split=row('20 abr 2026','20 abr 2026','Transferencia entre','−')+'\n'+' '*50+f'{"cuentas propias":<87}$10.00'
    pages[2]=pages[2].replace(split,row('20 abr 2026','20 abr 2026','Transferencia entre cuentas propias','-$10.00'))
    lines='\n'.join(pages).replace('—','-').splitlines()
    lines=[re.sub(r'\s{2,}',' ',line).strip() for line in lines]
    try:font=ImageFont.truetype('DejaVuSans-Bold.ttf',44)
    except OSError:
        try:font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',44)
        except OSError:font=ImageFont.load_default(size=44)
    image=Image.new('RGB',(6000,78*len(lines)),'white');draw=ImageDraw.Draw(image)
    for index,line in enumerate(lines):draw.text((20,index*78),line,font=font,fill='black')
    data=BytesIO();image.save(data,format='PNG');return data.getvalue()


class PlataImageBookTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'inbox.sqlite3';self.book=FinancialBook(self.path);self.addCleanup(self.book.close)

    def upload(self,*,confidence=Decimal('99'),pages=None,multipage_tiff=False):
        data,evidence=image_fixture(confidence=confidence,pages=pages,multipage_tiff=multipage_tiff)
        filename='estado-plata-ficticio.tiff' if multipage_tiff else 'estado-plata-ficticio.png'
        with patch('finanzas.imaging.LocalOcr',return_value=FixedEngine(evidence)):
            with Inbox(self.path) as inbox:doc=inbox.upload(data,filename)
        return doc

    def test_missing_ocr_page_keeps_multipage_plan_pending(self):
        from copy import deepcopy
        from finanzas.book_plata import prepare
        data,evidence=image_fixture(multipage_tiff=True)
        with patch('finanzas.imaging.LocalOcr',return_value=FixedEngine(evidence)):
            with Inbox(self.path) as inbox:
                doc=inbox.upload(data,'estado-plata-ficticio.tiff')
        doc=deepcopy(doc)
        doc['result']['ocr']['lines']=[line for line in doc['result']['ocr']['lines'] if line['page_number']!=2]
        plan,movements=prepare(self.book,doc,data)
        self.assertFalse(plan['can_confirm'])
        self.assertTrue(any('página 2' in issue for issue in plan['issues']))
        self.assertEqual(movements,())
        self.assertEqual(self.book.summary()['documents'],0)

    def test_blank_tiff_page_from_ocr_intake_blocks_batch_and_preserves_original(self):
        data,evidence=image_fixture(multipage_tiff=True,blank_pages={2})
        with patch('finanzas.imaging.LocalOcr',return_value=FixedEngine(evidence)):
            with Inbox(self.path) as inbox:
                doc=inbox.upload(data,'plata-pagina-en-blanco-ficticia.tiff')
        self.assertEqual(doc['result']['ocr']['page_count'],3)
        self.assertEqual(doc['id'],sha256(data).hexdigest())
        self.assertEqual({line['page_number'] for line in doc['result']['ocr']['lines']},{1,3})
        plan=self.book.preview(doc['id'])
        self.assertFalse(plan['can_confirm'])
        self.assertTrue(any('página 2' in issue for issue in plan['issues']))
        self.assertEqual(plan['ocr_evidence']['page_count'],3)
        self.assertEqual({line['page_number'] for line in plan['ocr_evidence']['lines']},{1,3})
        self.assertEqual(self.book.summary()['documents'],0)
        self.assertEqual(self.book.store.load_ledger().movements,())

    def test_low_confidence_on_one_tiff_page_blocks_whole_batch_and_keeps_evidence(self):
        data,evidence=image_fixture(multipage_tiff=True)
        lines=list(evidence.lines)
        target=next(i for i,line in enumerate(lines)
            if line.page_number==2 and line.text.startswith('Saldo final $120.80'))
        lines[target]=replace(lines[target],confidence=Decimal('72'))
        evidence=replace(evidence,lines=tuple(lines))
        with patch('finanzas.imaging.LocalOcr',return_value=FixedEngine(evidence)):
            with Inbox(self.path) as inbox:
                doc=inbox.upload(data,'plata-ocr-baja-una-pagina-ficticio.tiff')
        plan=self.book.preview(doc['id'])
        self.assertFalse(plan['can_confirm'])
        self.assertTrue(any('Confianza OCR insuficiente' in issue for issue in plan['issues']))
        self.assertEqual(plan['ocr_evidence']['page_count'],3)
        self.assertEqual({line['page_number'] for line in plan['ocr_evidence']['lines']},{1,2,3})
        weak=next(line for line in plan['ocr_evidence']['lines'] if line['id']==lines[target].id)
        self.assertEqual(weak['confidence'],'72')
        self.assertEqual(self.book.summary()['documents'],0)
        self.assertEqual(self.book.store.load_ledger().movements,())

    def test_multipage_tiff_imports_all_pages_with_page_specific_evidence(self):
        doc=self.upload(multipage_tiff=True)
        self.assertEqual(doc['result']['ocr']['page_count'],3)
        self.assertEqual(doc['result']['ocr']['image_format'],'TIFF')
        plan=self.book.preview(doc['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.assertEqual(plan['ocr_evidence']['page_count'],3)
        self.assertEqual({line['page_number'] for line in plan['ocr_evidence']['lines']},{1,2,3})
        savings=next(period for period in plan['periods'] if period['lane']=='investments')
        self.assertEqual(savings['ocr_summary_evidence']['Saldo final']['page_number'],2)
        savings_lines=[line for line in plan['ocr_evidence']['lines'] if line['page_number']==2]
        expected_line=next(index for index,line in enumerate(savings_lines,1) if line['text'].startswith('Saldo final $120.80'))
        self.assertEqual(savings['ocr_summary_evidence']['Saldo final']['line'],expected_line)
        self.assertTrue(all(m['ocr_evidence']['page_number'] in (1,2,3) for m in plan['movements']))
        self.assertTrue(any(m['ocr_evidence']['page_number']==3 for m in plan['movements']))
        self.assertEqual(len({line['id'] for line in plan['ocr_evidence']['lines']}),len(plan['ocr_evidence']['lines']))
        confirmed=self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan['plan_hash'])
        self.assertEqual(confirmed['plan_hash'],plan['plan_hash'])
        audit=self.book.confirmed_plan(doc['id'])
        self.assertEqual(audit['ocr_evidence']['page_count'],3)
        savings_audit=next(period for period in audit['periods'] if period['lane']=='investments')
        self.assertEqual(savings_audit['ocr_summary_evidence']['Saldo final']['page_number'],2)

    def test_complete_image_reviews_both_products_and_persists_ocr_line_evidence(self):
        doc=self.upload()
        self.assertEqual(doc['result']['format'],'image')
        self.assertEqual({v['mode'] for v in doc['result']['views'].values()},{'ocr'})
        plan=self.book.preview(doc['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.assertEqual(plan['source_format'],'image_ocr')
        self.assertEqual({p['lane'] for p in plan['periods']},{'debit','investments'})
        self.assertTrue(all(m.get('ocr_evidence',{}).get('id') for m in plan['movements']))
        self.assertTrue(any(line['text'].startswith('Rendimientos') for line in plan['ocr_evidence']['lines']))
        self.assertEqual(plan['ocr_evidence']['original_size'],[1200,200])
        plan_hash=plan['plan_hash']
        confirmed=self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan_hash)
        self.assertEqual(confirmed['plan_hash'],plan_hash)
        audit=self.book.confirmed_plan(doc['id'])
        self.assertEqual(audit['plan_hash'],plan_hash)
        self.assertEqual(audit['ocr_evidence'],plan['ocr_evidence'])
        self.assertTrue(self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan_hash)['duplicate'])
        self.assertEqual(self.book.summary()['documents'],1)

    def test_ambiguous_rate_image_confirms_with_unknown_rate_and_money_evidence(self):
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source()[:3]]
        pages[1]=pages[1].replace('Tasa bruta de interés 12%',
            'Tasa bruta de interés 12%\nTasa bruta de interés 11%',1)
        doc=self.upload(pages=pages);plan=self.book.preview(doc['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        savings=next(period for period in plan['periods'] if period['lane']=='investments')
        snapshot=next(item for item in plan['documentary_summaries'] if item['product']=='Ahorro Flexible')
        self.assertIsNone(snapshot['annual_rate_reported'])
        self.assertNotIn('Tasa bruta de interés',savings['ocr_summary_evidence'])
        self.assertTrue(savings['ocr_summary_evidence']['Saldo final']['id'])
        self.assertTrue(any('Tasa Plata ausente/ambigua' in warning for warning in plan['warnings']))
        confirmed=self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan['plan_hash'])
        self.assertEqual(confirmed['plan_hash'],plan['plan_hash'])
        self.assertEqual(self.book.summary()['documents'],1)

    def test_multiple_savings_image_cites_each_account_and_aggregate_atomically(self):
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source_multiple_savings()[:3]]
        doc=self.upload(pages=pages);plan=self.book.preview(doc['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        savings=[period for period in plan['periods'] if period['lane']=='investments']
        self.assertEqual(len(savings),2)
        self.assertEqual({period['final'] for period in savings},{'120.80','61.00'})
        self.assertEqual(len({period['account_fingerprint'] for period in savings}),2)
        for period in savings:
            citations=period['ocr_summary_evidence']
            self.assertEqual(citations['Saldo final']['text'],'Saldo final $'+period['final'])
            self.assertIn(citations['Saldo final']['id'],{line['id'] for line in plan['ocr_evidence']['lines']})
        self.assertEqual(plan['aggregate_ocr_evidence']['Saldo final']['text'],'Saldo final $181.80')
        self.assertTrue(all(m.get('ocr_evidence',{}).get('id') for m in plan['movements']))
        original=self.book.store.record_many
        def fail_after_write(rows):original(rows);raise ValueError('fallo ficticio tras escritura')
        with patch.object(self.book.store,'record_many',side_effect=fail_after_write):
            with self.assertRaises(ValueError):self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan['plan_hash'])
        self.assertEqual(self.book.summary()['documents'],0)
        self.assertEqual(self.book.store.load_ledger().movements,())
        result=self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan['plan_hash'])
        self.assertEqual(len(result['periods']),3)
        self.assertTrue(self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan['plan_hash'])['duplicate'])
        self.assertEqual(self.book.summary()['documents'],1)
        self.assertEqual(len(self.book.summary()['accounts']),3)

    def test_identical_repeated_rate_and_income_keep_one_valid_citation(self):
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source()[:3]]
        pages[1]=pages[1].replace(
            'Tasa bruta de interés 12%\\nRendimientos $2.00',
            'Tasa bruta de interés 12%\\nTasa bruta de interés 12.0%\\n'
            'Rendimientos $2.00\\nRendimientos $2.00',1)
        doc=self.upload(pages=pages);plan=self.book.preview(doc['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        period=next(item for item in plan['periods'] if item['lane']=='investments')
        self.assertEqual(period['ocr_summary_evidence']['Tasa bruta de interés']['text'],
            'Tasa bruta de interés 12%')
        self.assertEqual(period['ocr_summary_evidence']['Rendimientos']['text'],'Rendimientos $2.00')

    def test_conflicting_repeated_rate_blocks_image_even_when_one_line_matches(self):
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source()[:3]]
        pages[1]=pages[1].replace(
            'Tasa bruta de interés 12%',
            'Tasa bruta de interés 12%\\nTasa bruta de interés 11%',1)
        doc=self.upload(pages=pages);plan=self.book.preview(doc['id'])
        self.assertFalse(plan['can_confirm'])
        self.assertTrue(any('Tasa bruta de interés' in issue and 'OCR' in issue
            for issue in plan['issues']))

    def test_low_confidence_in_second_account_summary_blocks_entire_image(self):
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source_multiple_savings()[:3]]
        data,evidence=image_fixture(pages=pages)
        lines=list(evidence.lines);index=next(i for i,line in enumerate(lines) if line.text=='Saldo final $61.00')
        lines[index]=replace(lines[index],confidence=Decimal('72'))
        evidence=replace(evidence,lines=tuple(lines))
        with patch('finanzas.imaging.LocalOcr',return_value=FixedEngine(evidence)):
            with Inbox(self.path) as inbox:doc=inbox.upload(data,'plata-varias-cuentas-ficticio.png')
        plan=self.book.preview(doc['id'])
        self.assertFalse(plan['can_confirm'])
        self.assertTrue(any('Confianza OCR insuficiente' in issue for issue in plan['issues']))
        self.assertEqual(self.book.summary()['documents'],0)
        self.assertEqual(self.book.store.load_ledger().movements,())

    def test_image_import_keeps_explicit_commission_and_vat_separate_once(self):
        doc=self.upload(pages=pages_with_explicit_fees()[:3])
        plan=self.book.preview(doc['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        charges=[m for m in plan['movements'] if m.get('category') in ('commission','vat_paid')]
        self.assertEqual([(m['category'],m['amount']) for m in charges],[('commission','1.00'),('vat_paid','0.16')])
        self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan['plan_hash'])
        ledger=self.book.store.load_ledger()
        self.assertEqual(sum(m.amount for m in ledger.movements if m.kind==Kind.FEE),Decimal('1.00'))
        self.assertEqual(sum(m.amount for m in ledger.movements if m.kind==Kind.VAT_PAID),Decimal('0.16'))
        self.assertEqual(self.book.summary()['movements'],9)

    def test_real_local_ocr_reads_complete_fictional_image(self):
        from finanzas.imaging import LocalOcr
        data=rendered_statement();evidence=LocalOcr(languages='spa+eng').read(data)
        preview=PlataReader('debit').read_image(data,engine=FixedEngine(evidence))
        self.assertTrue(preview.identity_detected,preview.issues)
        self.assertGreater(len(evidence.lines),30)
        if preview.document_preview is None:
            # OCR confidence differs between maintained Tesseract builds. A
            # weaker read is valid only as a pending review, never as a ledger.
            self.assertTrue(any('Baja confianza OCR' in issue or 'Campo Plata ausente/ambiguo' in issue
                for issue in preview.issues),preview.issues)
        else:
            self.assertEqual(len(preview.document_preview.debit.rows),2)
            self.assertEqual(len(preview.document_preview.investments.rows),4)

    def test_partial_or_ambiguous_image_stays_pending(self):
        partial=self.upload(pages=[source()[0]])
        plan=self.book.preview(partial['id'])
        self.assertFalse(plan['can_confirm'])
        self.assertEqual(plan['movements'],[])
        self.assertTrue(plan['issues'])
        ambiguous_pages=source()[:3]
        ambiguous_pages[1]+='\nRendimientos $99.00\n'
        ambiguous=self.upload(pages=ambiguous_pages)
        self.assertFalse(self.book.preview(ambiguous['id'])['can_confirm'])

    def test_low_confidence_ocr_blocks_atomic_confirmation(self):
        doc=self.upload(confidence=Decimal('72'))
        plan=self.book.preview(doc['id'])
        self.assertFalse(plan['can_confirm'])
        self.assertTrue(any('Confianza OCR insuficiente' in issue for issue in plan['issues']))
        with self.assertRaises(ValueError):self.book.confirm(doc['id'],revision=doc['revision'],plan_hash=plan['plan_hash'])
        self.assertEqual(self.book.summary()['documents'],0)
        self.assertEqual(self.book.store.load_ledger().movements,())

    def test_rollback_and_retry_leave_complete_batch_once(self):
        doc=self.upload();plan=self.book.preview(doc['id']);original=self.book.store.record_many
        def fail_after_write(movements):original(movements);raise ValueError('fallo simulado')
        with patch.object(self.book.store,'record_many',side_effect=fail_after_write):
            with self.assertRaises(ValueError):self.book.confirm(doc['id'],revision=1,plan_hash=plan['plan_hash'])
        self.assertEqual(self.book.summary()['documents'],0)
        self.assertEqual(self.book.store.load_ledger().movements,())
        retry=self.book.preview(doc['id'])
        result=self.book.confirm(doc['id'],revision=1,plan_hash=retry['plan_hash'])
        self.assertEqual(len(result['periods']),2)
        self.assertTrue(self.book.confirm(doc['id'],revision=1,plan_hash=retry['plan_hash'])['duplicate'])


class PlataImageHttpTests(unittest.TestCase):
    setUp=test_intake.LocalHttpTests.setUp
    tearDown=test_intake.LocalHttpTests.tearDown
    request=test_intake.LocalHttpTests.request

    def test_multipage_tiff_exposes_browser_viewable_png_per_page(self):
        data,evidence=image_fixture(multipage_tiff=True)
        with patch('finanzas.imaging.LocalOcr',return_value=FixedEngine(evidence)):
            doc=self.request('/api/upload',data,raw=True,headers={'X-Filename':'plata-multipagina-ficticio.tiff'})
        with urlopen(self.url+'/api/documents/'+doc['id']+'/image/page/2') as response:
            rendered=response.read()
            self.assertEqual(response.headers.get_content_type(),'image/png')
        self.assertTrue(rendered.startswith(b'\x89PNG\r\n\x1a\n'))
        with Image.open(BytesIO(rendered)) as page:self.assertEqual(page.size,(1200,200))
        with urlopen(self.url+'/api/documents/'+doc['id']+'/original') as response:
            self.assertEqual(response.read(),data)
        with self.assertRaises(HTTPError):
            urlopen(self.url+'/api/documents/'+doc['id']+'/image/page/4')

    def test_review_and_confirm_complete_image_over_http(self):
        data,evidence=image_fixture()
        with patch('finanzas.imaging.LocalOcr',return_value=FixedEngine(evidence)):
            doc=self.request('/api/upload',data,raw=True,headers={'X-Filename':'plata-completo-ficticio.png'})
        self.assertEqual(doc['result']['format'],'image')
        self.assertEqual(doc['result']['institution'],'plata')
        plan=self.request('/api/documents/'+doc['id']+'/plan',{'revision':doc['revision']})
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.assertEqual(plan['source_format'],'image_ocr')
        self.assertTrue(all(m.get('ocr_evidence') for m in plan['movements']))
        self.request('/api/documents/'+doc['id']+'/confirm',{'revision':doc['revision'],'plan_hash':plan['plan_hash']})
        self.assertEqual(self.request('/api/book')['documents'],1)

    def test_real_local_ocr_image_http_never_confirms_uncertain_result(self):
        data=rendered_statement()
        doc=self.request('/api/upload',data,raw=True,headers={'X-Filename':'plata-ocr-local-ficticio.png'})
        plan=self.request('/api/documents/'+doc['id']+'/plan',{'revision':doc['revision']})
        self.assertEqual(plan.get('source_format'),'image_ocr')
        if plan['can_confirm']:
            self.request('/api/documents/'+doc['id']+'/confirm',{'revision':doc['revision'],'plan_hash':plan['plan_hash']})
            self.assertEqual(self.request('/api/book')['documents'],1)
        else:
            self.assertTrue(plan['issues'])
            self.assertTrue(plan.get('ocr_evidence',{}).get('lines'))
            # A blocked plan may show candidate rows for review; it must reject
            # confirmation and keep all proposed rows out of the ledger.
            with self.assertRaises(HTTPError):
                self.request('/api/documents/'+doc['id']+'/confirm',
                    {'revision':doc['revision'],'plan_hash':plan.get('plan_hash','0'*64)})
            self.assertEqual(self.request('/api/book')['documents'],0)


if __name__=='__main__':unittest.main()

