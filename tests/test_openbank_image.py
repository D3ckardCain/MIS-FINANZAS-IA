"""Fixtures Openbank-imagen totalmente sintéticos y coordenadas OCR verificables."""
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch
from dataclasses import replace

from finanzas.book import FinancialBook
from finanzas.imaging import ImageEvidence, OcrLine
from finanzas.intake import Inbox
from finanzas.openbank import FormatError, OpenbankDebitReader, OpenbankInvestmentReader
from tests.test_openbank import page, table_row
from tests import test_intake


def image_fixture(*, lane="debit", low_confidence=False, final="110.00", broken_columns=False,
                  include_identity=True, both_lanes=False, empty=False, counterpart_movement=False):
    if lane=="debit":
        statement=page("Cuenta Débito Open Light", [
            table_row("10/01/26", "Transferencia SPEI recibida", "$ 200.00", "", "$ 210.00"),
            table_row("11/01/26", "Retiro a Apartado Open" if counterpart_movement else "Compra comercio", "", "$ 100.00", "$ "+final),
        ], initial="10.00", deposits="200.00", other="100.00", final=final)
    else:
        if counterpart_movement:
            statement=page("Apartado Open", [
                table_row("10/01/26", "Retiro a Cuenta Débito Open Light", "", "$ 3.00", "$ 100.00"),
            ], initial="103.00", deposits="0.00", other="3.00", final="100.00")
        else:
            statement=page("Apartado Open", [
                *([] if empty else [table_row("10/01/26", "Abono de intereses", "$ 3.00", "", "$ 103.00")]),
            ], initial="0.00" if empty else "100.00", deposits="0.00",
                final="0.00" if empty else "103.00", interest="0.00" if empty else "3.00")
    if empty:
        statement=statement.split("Detalle de tus transacciones")[0]+"\nFecha Comisiones"
    statement=statement.replace("Periodo 01/01/26 - 31/01/26","Periodo 10/01/26 - 31/01/26")
    if both_lanes:
        other = page("Apartado Open", [
            table_row("10/01/26", "Abono de intereses", "$ 3.00", "", "$ 103.00"),
        ], initial="100.00", deposits="0.00", final="103.00", interest="3.00")
        statement += "\n" + other
    text="\n".join(("Emitido por Openbank Mexico",*(("Número de cuenta 0001234567",) if include_identity else ()),*statement.splitlines()))
    source_lines=text.splitlines();font=None
    for candidate in ("DejaVuSansMono.ttf","C:/Windows/Fonts/consola.ttf","C:/Windows/Fonts/arial.ttf"):
        try:font=ImageFont.truetype(candidate,30);break
        except OSError:continue
    if font is None:font=ImageFont.load_default()
    line_height=50;char_width=max(8,round(font.getlength("M")))
    image=Image.new("RGB",(2600,90+line_height*len(source_lines)),"white");draw=ImageDraw.Draw(image)
    for index,line in enumerate(source_lines):draw.text((20,12+index*line_height),line,font=font,fill="black")
    output=BytesIO();image.save(output,format="PNG");raw=output.getvalue()
    identifier=sha256(raw).hexdigest()
    lines=[]
    for index,line in enumerate(text.splitlines(),1):
        words=[]
        for match in re.finditer(r"\S+",line):
            x=20+match.start()*char_width
            if broken_columns and line.startswith("Fecha") and match.group(0).casefold().startswith("dep"):
                x=0
            words.append(dict(text=match.group(0),confidence=Decimal("40") if low_confidence and index==3 else Decimal("99"),box=(x,index*line_height+12,max(1,round(font.getlength(match.group(0)))),32)))
        confidence=min((word["confidence"] for word in words),default=Decimal("99"))
        lines.append(OcrLine(f"{identifier}:{index}",line,confidence,(20,index*line_height+12,2500,32),tuple(words)))
    evidence=ImageEvidence(identifier,image.size,image.size,False,"PNG","eng",tuple(lines),
        ("Baja confianza OCR: sintética",) if low_confidence else ())
    class FixedEngine:
        def read(self,content):
            if sha256(content).hexdigest()!=identifier:raise AssertionError("Cambió el original sintético")
            return evidence
    return raw,FixedEngine()


def multipage_tiff_fixture(*, lane="debit", missing_second_header=False, repeat_title=False, info_page=False):
    """Original TIFF de varias páginas con OCR sintético ligado a página y línea."""
    from dataclasses import replace
    data,engine=image_fixture(lane=lane);base=engine.read(data);source=list(base.lines)
    header_index=next(i for i,line in enumerate(source) if line.text.startswith("Fecha"))
    movement_indices=[i for i,line in enumerate(source) if re.match(r"^\s*\d{2}/\d{2}/\d{2}\s",line.text)]
    if len(movement_indices)<2: raise AssertionError("La fixture requiere dos movimientos")
    split=movement_indices[1];first=source[:split];second=source[header_index:header_index+1]+source[split:]
    if missing_second_header: second=second[1:]
    if repeat_title:
        title=next(line for line in source if line.text.strip() in ("Cuenta Débito Open Light","Apartado Open"))
        second=[title]+second
    def physical(lines,page_number):
        result=[]
        for local,line in enumerate(lines,1):
            words=tuple(dict(word,box=(word["box"][0],24+local*50,word["box"][2],word["box"][3])) for word in line.words)
            result.append(replace(line,id=f"{base.document_id}:p{page_number}:l{local}",page_number=page_number,
                box=(20,24+local*50,2500,32),words=words))
        return result
    third=[]
    if info_page:
        third=[OcrLine(f"{base.document_id}:info", "Aviso informativo Openbank", Decimal("99"),
            (20,74,700,30), (dict(text="Aviso",confidence=Decimal("99"),box=(20,74,60,30)),), 3)]
    lines=tuple(physical(first,1)+physical(second,2)+physical(third,3))
    font=None
    for candidate in ("DejaVuSansMono.ttf","C:/Windows/Fonts/consola.ttf","C:/Windows/Fonts/arial.ttf"):
        try: font=ImageFont.truetype(candidate,20);break
        except OSError: continue
    if font is None: font=ImageFont.load_default()
    def render(lines):
        image=Image.new("RGB",(2600,1400),"white");draw=ImageDraw.Draw(image)
        for index,line in enumerate(lines):draw.text((20,20+index*28),line.text,font=font,fill="black")
        return image
    page1=render(first);page2=render(second);frames=[page1,page2]
    if info_page: frames.append(render(third))
    output=BytesIO();page1.save(output,format="TIFF",save_all=True,append_images=frames[1:])
    raw=output.getvalue();identifier=sha256(raw).hexdigest()
    evidence=replace(base,document_id=identifier,original_size=page1.size,working_size=page1.size,image_format="TIFF",lines=lines,page_count=len(frames))
    class FixedEngine:
        def read(self,content):
            if sha256(content).hexdigest()!=identifier:raise AssertionError("Cambió el original TIFF sintético")
            return evidence
    return raw,FixedEngine()


class OpenbankImageTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/"inbox.sqlite3"

    def prepare(self,**options):
        data,engine=image_fixture(**options)
        with Inbox(self.path) as inbox:
            doc=inbox.upload(data,"Openbank estado ficticio.png",institution="openbank",engine=engine)
        book=FinancialBook(self.path);self.addCleanup(book.close)
        return book,doc

    def test_complete_debit_image_reconciles_and_keeps_word_positioned_evidence(self):
        book,doc=self.prepare()
        view=doc["result"]["views"]["debit"]
        self.assertTrue(view["reconciled"],view["issues"])
        self.assertEqual(view["data"]["document_preview"]["period_start"],"2026-01-10")
        plan=book.preview(doc["id"])
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.assertEqual(plan["source_format"],"image_ocr")
        self.assertTrue(plan["warnings"],"La vista inversiones ausente debe ser explícita")
        self.assertTrue(all(m["ocr_evidence"]["words"] for m in plan["movements"]))
        self.assertEqual(book.store.load_ledger().movements,())
        result=book.confirm(doc["id"],revision=plan["revision"],plan_hash=plan["plan_hash"])
        self.assertEqual(result["status"],"imported")
        self.assertEqual(len(book.store.load_ledger().movements),3)
        self.assertTrue(all(m["ocr_evidence"]["id"] for m in result["movements"]))
        self.assertTrue(book.confirm(doc["id"],revision=plan["revision"],plan_hash=plan["plan_hash"])["duplicate"])
        with FinancialBook(self.path) as reopened:
            saved=reopened.preview(doc["id"])
            self.assertEqual(saved["status"],"imported")
            self.assertEqual(saved["ocr_evidence"],plan["ocr_evidence"])

    def test_openbank_multipage_tiff_retains_physical_page_evidence_and_confirms(self):
        data,engine=multipage_tiff_fixture()
        with Inbox(self.path) as inbox: doc=inbox.upload(data,"Openbank TIFF ficticio.tiff",institution="openbank",engine=engine)
        with FinancialBook(self.path) as book:
            plan=book.preview(doc["id"]);self.assertTrue(plan["can_confirm"],plan["issues"])
            self.assertEqual(plan["ocr_evidence"]["page_count"],2)
            self.assertEqual({move["ocr_evidence"]["page_number"] for move in plan["movements"]},{1,2})
            citations=[(move["ocr_evidence"]["page_number"],move["evidence"]["locator"]) for move in plan["movements"]
                       if move["evidence"]["locator"].startswith("imagen OCR,")]
            self.assertEqual(len(citations),2)
            self.assertEqual({page for page,_ in citations},{1,2})
            self.assertTrue(all("página "+str(page) in locator for page,locator in citations),repr(citations))
            confirmed=book.confirm(doc["id"],revision=plan["revision"],plan_hash=plan["plan_hash"])
            self.assertEqual(confirmed["status"],"imported")
            with FinancialBook(self.path) as reopened:
                self.assertEqual(reopened.preview(doc["id"])["ocr_evidence"],plan["ocr_evidence"])

    def test_multipage_repeated_account_title_closes_previous_table(self):
        data,engine=multipage_tiff_fixture(repeat_title=True)
        with Inbox(self.path) as inbox:
            doc=inbox.upload(data,"Openbank TIFF con título repetido ficticio.tiff",institution="openbank",engine=engine)
        with FinancialBook(self.path) as book:
            plan=book.preview(doc["id"])
            self.assertTrue(plan["can_confirm"],plan["issues"])
            self.assertEqual({move["ocr_evidence"]["page_number"] for move in plan["movements"]},{1,2})

    def test_multipage_informational_tail_page_does_not_corrupt_table(self):
        data,engine=multipage_tiff_fixture(repeat_title=True,info_page=True)
        with Inbox(self.path) as inbox:
            doc=inbox.upload(data,"Openbank TIFF informativo ficticio.tiff",institution="openbank",engine=engine)
        with FinancialBook(self.path) as book:
            plan=book.preview(doc["id"])
            self.assertTrue(plan["can_confirm"],plan["issues"])
            self.assertEqual(plan["ocr_evidence"]["page_count"],3)
            self.assertEqual({move["ocr_evidence"]["page_number"] for move in plan["movements"]},{1,2})

    def test_multipage_balance_error_points_to_physical_page_and_line(self):
        data,engine=multipage_tiff_fixture()
        evidence=engine.read(data);lines=list(evidence.lines)
        index=next(i for i,line in enumerate(lines) if line.page_number==2 and line.text.startswith("11/01/26"))
        line=lines[index];money=[word for word in line.words if word["text"].replace(".","").replace(",","").isdigit()]
        self.assertTrue(money)
        old_amount=money[-1]["text"];new_amount="111.00"
        words=list(line.words);word_index=max(i for i,word in enumerate(words) if word["text"]==old_amount)
        words[word_index]=dict(words[word_index],text=new_amount)
        lines[index]=replace(line,text=line.text.rsplit(old_amount,1)[0]+new_amount,words=tuple(words))
        preview=OpenbankDebitReader().read_ocr_lines(lines,sha256(data).hexdigest())
        issues=" ".join(preview.issues)
        self.assertIn("Saldo por movimiento no conciliado: pagina 2, linea 2",issues)
        self.assertNotIn("pagina 1, linea 17",issues)

    def test_multipage_openbank_tiff_without_header_on_movement_page_stays_pending(self):
        data,engine=multipage_tiff_fixture(missing_second_header=True)
        with Inbox(self.path) as inbox: doc=inbox.upload(data,"Openbank TIFF incompleto ficticio.tiff",institution="openbank",engine=engine)
        with FinancialBook(self.path) as book:
            plan=book.preview(doc["id"]);self.assertFalse(plan["can_confirm"])
            self.assertTrue(any("Falta encabezado" in issue for issue in plan["issues"]))
            self.assertEqual(book.store.load_ledger().movements,())

    def test_complete_investment_image_uses_the_same_identity_and_reconciliation(self):
        book,doc=self.prepare(lane="investments")
        plan=book.preview(doc["id"])
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.assertEqual(len(plan["periods"]),1)
        self.assertTrue(any("debit" in warning for warning in plan["warnings"]))
        result=book.confirm(doc["id"],revision=plan["revision"],plan_hash=plan["plan_hash"])
        self.assertEqual(result["status"],"imported")
        self.assertFalse(result["can_confirm"])
        self.assertEqual(len(book.store.load_ledger().movements),2)

    def test_explicit_zero_summary_image_can_omit_the_transaction_table(self):
        data,engine=image_fixture(lane="investments",empty=True)
        preview=OpenbankInvestmentReader().read_ocr_lines(engine.read(data).lines,sha256(data).hexdigest())
        self.assertTrue(preview.reconciled,preview.issues)
        self.assertEqual(preview.rows,())

    def test_counterpart_product_names_in_movements_do_not_create_a_second_view(self):
        for lane in ("debit", "investments"):
            with self.subTest(lane=lane):
                data,engine=image_fixture(lane=lane,counterpart_movement=True)
                lines=engine.read(data).lines
                reader=OpenbankDebitReader() if lane=="debit" else OpenbankInvestmentReader()
                counterpart=OpenbankInvestmentReader() if lane=="debit" else OpenbankDebitReader()
                self.assertTrue(reader.image_section_present(lines))
                self.assertFalse(counterpart.image_section_present(lines))
                book,doc=self.prepare(lane=lane,counterpart_movement=True)
                plan=book.preview(doc["id"])
                self.assertFalse(any("La imagen contiene ambas vistas" in issue for issue in plan["issues"]))
                expected="investments" if lane=="debit" else "debit"
                self.assertTrue(any(expected in warning for warning in plan["warnings"]))

    def test_real_local_tesseract_reconstructs_a_synthetic_openbank_statement(self):
        data,_=image_fixture()
        with Inbox(self.path) as inbox:
            doc=inbox.upload(data,"Openbank OCR local ficticio.png",institution="openbank")
        with FinancialBook(self.path) as book:
            plan=book.preview(doc["id"])
            self.assertTrue(plan["can_confirm"],plan["issues"])
            self.assertTrue(plan["ocr_evidence"]["languages"])
            self.assertTrue(all(move["ocr_evidence"]["words"] for move in plan["movements"]))


    def test_unreconciled_image_balance_remains_pending(self):
        book,doc=self.prepare(final="99.00")
        plan=book.preview(doc["id"])
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("saldo" in issue.casefold() for issue in plan["issues"]))
        self.assertEqual(book.store.load_ledger().movements,())

    def test_low_confidence_ocr_blocks_without_ledger_writes(self):
        book,doc=self.prepare(low_confidence=True)
        plan=book.preview(doc["id"])
        self.assertFalse(plan["can_confirm"])
        with self.assertRaisesRegex(ValueError,"problemas pendientes"):
            book.confirm(doc["id"],revision=plan["revision"],plan_hash=plan.get("plan_hash",""))
        self.assertEqual(book.store.load_ledger().movements,())

    def test_ocr_column_identity_ambiguity_blocks_instead_of_guessing(self):
        book,doc=self.prepare(broken_columns=True)
        plan=book.preview(doc["id"])
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("columnas" in issue.casefold() or "encabezado" in issue.casefold() for issue in plan["issues"]))
        self.assertEqual(book.store.load_ledger().movements,())

    def test_missing_header_word_coordinates_raise_a_format_error(self):
        data,engine=image_fixture()
        lines=list(engine.read(data).lines)
        header_index=next(i for i,line in enumerate(lines) if line.text.startswith("Fecha"))
        header=lines[header_index]
        words=list(header.words)
        word_index=next(i for i,word in enumerate(words) if word["text"].casefold().startswith(("deposito","depósito")))
        words[word_index]=dict(words[word_index],box=None)
        lines[header_index]=replace(header,words=tuple(words))
        with self.assertRaisesRegex(FormatError,"Coordenadas OCR Openbank incompletas"):
            OpenbankDebitReader().read_ocr_lines(lines,"a"*64)

    def test_missing_account_identity_remains_pending(self):
        book,doc=self.prepare(include_identity=False)
        plan=book.preview(doc["id"])
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("identidad" in issue.casefold() for issue in plan["issues"]))
        self.assertEqual(book.store.load_ledger().movements,())

    def test_one_original_with_both_views_is_blocked(self):
        book,doc=self.prepare(both_lanes=True)
        plan=book.preview(doc["id"])
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("ambas vistas" in issue.casefold() for issue in plan["issues"]))
        self.assertEqual(book.store.load_ledger().movements,())

    def test_rollback_keeps_image_unconfirmed_after_storage_failure(self):
        book,doc=self.prepare()
        plan=book.preview(doc["id"])
        with patch.object(book.store,"record_many",side_effect=RuntimeError("falla sintética")):
            with self.assertRaisesRegex(RuntimeError,"falla sintética"):
                book.confirm(doc["id"],revision=plan["revision"],plan_hash=plan["plan_hash"])
        self.assertEqual(book.store.load_ledger().movements,())
        self.assertEqual(book.preview(doc["id"])["status"],"ready")


class OpenbankImageHttpTests(unittest.TestCase):
    setUp=test_intake.LocalHttpTests.setUp
    tearDown=test_intake.LocalHttpTests.tearDown
    request=test_intake.LocalHttpTests.request

    def test_http_plan_confirm_and_audit_keep_ocr_evidence(self):
        data,engine=image_fixture()
        with patch("finanzas.imaging.LocalOcr",return_value=engine):
            doc=self.request("/api/upload",data,raw=True,headers={"X-Filename":"Openbank imagen ficticia.png"})
        self.assertEqual(doc["result"]["format"],"image")
        plan=self.request("/api/documents/"+doc["id"]+"/plan")
        self.assertTrue(plan["can_confirm"],plan["issues"])
        confirmed=self.request("/api/documents/"+doc["id"]+"/confirm",{"revision":plan["revision"],"plan_hash":plan["plan_hash"]})
        self.assertEqual(confirmed["status"],"imported")
        audit=self.request("/api/documents/"+doc["id"]+"/confirmed")
        self.assertTrue(audit["audit_only"])
        self.assertTrue(audit["ocr_evidence"]["lines"])
        self.assertTrue(all(move["ocr_evidence"]["words"] for move in audit["movements"]))


if __name__=="__main__":unittest.main()
