"""Importación revisada por producto Fondeadora con citas locales exactas."""
from pathlib import Path
from decimal import Decimal
import tempfile
import unittest
from unittest.mock import patch

from finanzas.book import FinancialBook
from finanzas.fondeadora_vault import _source_lines
from finanzas.intake import Inbox
from finanzas.ledger import Kind, Origin
from tests.test_openbank import synthetic_pdf


def statement(*, opening="100.00", closing="104.00", interest="5.00", tax="1.00", currency="MXN", signed_debits=False, negative_credit=False):
    head=f"""Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversión Apartado a 30 dias
Enero 1-Enero 31, 2026 (31 días)
CLABE interbancaria 111111111111111111
Referencia de producto REF-BOVEDA-001
{currency}
Saldo inicial ${opening}
Rendimiento bruto total ${interest}
ISR retenido total ${tax}
Saldo final ${closing}
"""
    rows="""Fecha Descripción Importe
05/01/2026 Capital aportado $20.00
15/01/2026 Capital retirado $20.00
31/01/2026 Rendimiento bruto $5.00
31/01/2026 ISR retenido $1.00
"""
    if signed_debits:
        rows=rows.replace("Capital retirado $20.00","Capital retirado -$20.00").replace("ISR retenido $1.00","ISR retenido -$1.00")
    if negative_credit:
        rows=rows.replace("Capital aportado $20.00","Capital aportado -$20.00")
    return synthetic_pdf([head,rows])


def upload(path,data,*,engine=None):
    with Inbox(path) as inbox:
        return inbox.upload(data,"Fondeadora prueba ficticia.pdf",engine=engine)


def review_for(doc,data,*,closing_balance="104.00",interest_total="5.00",withholding_total="1.00"):
    source=_source_lines(doc,data)
    def evidence(fragment,amount):
        for p,page in enumerate(source,1):
            for n,line in enumerate(page,1):
                if fragment.casefold() in line.casefold():
                    return dict(amount=amount,quote=line.strip(),locator=f"pagina {p}, linea {n}")
        raise AssertionError(f"fixture sin línea {fragment}")
    return dict(intent="investment_statement",product_name="Apartado a 30 dias",
        account_reference="REF-BOVEDA-001",period_start="2026-01-01",period_end="2026-01-31",
        ownership_confirmed=True,complete_review=True,
        opening=evidence("Saldo inicial","100.00"),closing=evidence("Saldo final",closing_balance),
        interest_total=evidence("Rendimiento bruto total",interest_total),
        withholding_total=evidence("ISR retenido total",withholding_total),
        rows=[dict(kind="principal_in",effective_date="2026-01-05",**evidence("Capital aportado","20.00")),
              dict(kind="principal_out",effective_date="2026-01-15",**evidence("Capital retirado","20.00")),
              dict(kind="interest",effective_date="2026-01-31",**evidence("Rendimiento bruto $","5.00")),
              dict(kind="withholding",effective_date="2026-01-31",**evidence("31/01/2026 ISR retenido","1.00"))])


class FondeadoraVaultTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"inbox.sqlite3"
        self.data=statement()
        self.doc=upload(self.path,self.data)
        self.book=FinancialBook(self.path);self.addCleanup(self.book.close)

    def test_explicit_product_period_and_separate_components_import_atomically(self):
        review=review_for(self.doc,self.data)
        plan=self.book.preview(self.doc["id"],expected_revision=1,fondeadora_investment_review=review)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.assertEqual(plan["periods"][0]["product_name"],"Apartado a 30 dias")
        result=self.book.confirm(self.doc["id"],revision=1,plan_hash=plan["plan_hash"],fondeadora_investment_review=review)
        self.assertEqual(result["status"],"imported")
        ledger=self.book.store.load_ledger()
        self.assertEqual(sum(m.kind==Kind.INTEREST for m in ledger.movements),1)
        self.assertEqual(sum(m.kind==Kind.WITHHOLDING for m in ledger.movements),1)
        self.assertEqual(ledger.interest_received("MXN"),Decimal("5.00"))
        self.assertEqual(ledger.withholding_recorded("MXN"),Decimal("1.00"))
        principal=[m for m in ledger.movements if m.kind in (Kind.CONTRIBUTION,Kind.WITHDRAWAL)]
        self.assertEqual(len(principal),2)
        self.assertTrue(all(m.origin==Origin.UNKNOWN for m in principal))
        self.assertEqual(ledger.external_contributions("MXN"),0)
        self.assertEqual(sum((m.signed_amount for m in principal),Decimal(0)),0)
        account=self.book.summary()["accounts"][0]
        self.assertEqual(account["portfolio"],"Apartado a 30 dias")
        self.assertEqual(account["closing"],"104.00")

    def test_plan_hash_preserves_the_exact_reviewed_citations_and_decisions(self):
        review=review_for(self.doc,self.data)
        original=self.book.preview(self.doc["id"],expected_revision=1,fondeadora_investment_review=review)
        changed=review|{"closing":review["closing"]|{"quote":"Saldo final"}}
        revised=self.book.preview(self.doc["id"],expected_revision=1,fondeadora_investment_review=changed)
        self.assertTrue(original["can_confirm"],original["issues"])
        self.assertTrue(revised["can_confirm"],revised["issues"])
        self.assertNotEqual(original["plan_hash"],revised["plan_hash"])
        with self.assertRaisesRegex(ValueError,"plan o el libro"):
            self.book.confirm(self.doc["id"],revision=1,plan_hash=original["plan_hash"],fondeadora_investment_review=changed)
        self.book.confirm(self.doc["id"],revision=1,plan_hash=original["plan_hash"],fondeadora_investment_review=review)
        import json
        saved=json.loads(self.book.db.execute("SELECT plan_json FROM book_batches WHERE document_id=?",(self.doc["id"],)).fetchone()[0])
        self.assertEqual(saved["evidence_review"]["components"]["closing"],review["closing"])
        self.assertTrue(saved["evidence_review"]["ownership_confirmed"])

    def test_product_label_scope_does_not_create_a_second_account_identity(self):
        from finanzas.fondeadora_vault import _source_lines
        review=review_for(self.doc,self.data)
        broad=next(line for page in _source_lines(self.doc,self.data) for line in page
                   if "Apartado a 30 dias" in line)
        plan_short=self.book.preview(self.doc["id"],fondeadora_investment_review=review)
        plan_broad=self.book.preview(self.doc["id"],fondeadora_investment_review=review|{"product_name":broad})
        self.assertTrue(plan_short["can_confirm"],plan_short["issues"])
        self.assertTrue(plan_broad["can_confirm"],plan_broad["issues"])
        self.assertEqual(plan_short["periods"][0]["account"],plan_broad["periods"][0]["account"])

    def test_mixed_product_currency_markers_stay_pending(self):
        data=statement(currency="MXN\nMoneda del producto: USD")
        doc=upload(self.path,data)
        plan=self.book.preview(doc["id"],fondeadora_investment_review=review_for(doc,data))
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("moneda" in issue for issue in plan["issues"]))
        self.assertEqual(self.book.summary()["movements"],0)

    def test_explicit_negative_withdrawal_and_withholding_import_as_positive_magnitudes(self):
        data=statement(signed_debits=True)
        doc=upload(self.path,data);review=review_for(doc,data)
        plan=self.book.preview(doc["id"],expected_revision=1,fondeadora_investment_review=review)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.book.confirm(doc["id"],revision=1,plan_hash=plan["plan_hash"],fondeadora_investment_review=review)
        ledger=self.book.store.load_ledger()
        self.assertTrue(all(m.amount>0 for m in ledger.movements))
        self.assertEqual(ledger.external_contributions("MXN"),0)
        self.assertEqual(ledger.withholding_recorded("MXN"),Decimal("1.00"))

    def test_negative_credit_sign_conflict_stays_pending(self):
        data=statement(negative_credit=True)
        doc=upload(self.path,data);review=review_for(doc,data)
        plan=self.book.preview(doc["id"],fondeadora_investment_review=review)
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("signo" in issue for issue in plan["issues"]))

    def test_unknown_currency_unverified_ownership_or_missing_rows_stays_pending(self):
        review=review_for(self.doc,self.data)
        for field,value in (("ownership_confirmed",False),("complete_review",False),("rows",[])):
            candidate=review|{field:value}
            plan=self.book.preview(self.doc["id"],fondeadora_investment_review=candidate)
            self.assertFalse(plan["can_confirm"],plan)
        doc=upload(self.path,statement(currency=""))
        plan=self.book.preview(doc["id"],fondeadora_investment_review=review_for(doc,statement(currency="")))
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("moneda" in issue for issue in plan["issues"]))
        self.assertEqual(self.book.summary()["movements"],0)

    def test_mismatched_component_total_or_unexplained_closing_stays_pending(self):
        data=statement(interest="6.00")
        doc=upload(self.path,data);review=review_for(doc,data,interest_total="6.00")
        plan=self.book.preview(doc["id"],fondeadora_investment_review=review)
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("rendimiento/retención" in issue for issue in plan["issues"]))
        data=statement(closing="105.00")
        doc=upload(self.path,data);review=review_for(doc,data,closing_balance="105.00")
        plan=self.book.preview(doc["id"],fondeadora_investment_review=review)
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("saldo final exacto" in issue for issue in plan["issues"]))

    def test_quotes_must_match_original_and_concept_must_be_explicit(self):
        review=review_for(self.doc,self.data)
        rows=list(review["rows"]);rows[2]=rows[2]|{"quote":"Rendimiento $50.00"}
        plan=self.book.preview(self.doc["id"],fondeadora_investment_review=review|{"rows":rows})
        self.assertFalse(plan["can_confirm"])
        self.assertTrue(any("no coincide con el original" in issue for issue in plan["issues"]))
        rows=list(review["rows"]);rows[2]=rows[2]|{"kind":"withholding"}
        plan=self.book.preview(self.doc["id"],fondeadora_investment_review=review|{"rows":rows})
        self.assertFalse(plan["can_confirm"])

    def test_stale_review_and_retry_are_safe_and_idempotent(self):
        review=review_for(self.doc,self.data)
        plan=self.book.preview(self.doc["id"],fondeadora_investment_review=review)
        altered=review|{"product_name":"Bóveda Metal"}
        with self.assertRaisesRegex(ValueError,"pendientes"):
            self.book.confirm(self.doc["id"],revision=1,plan_hash=plan["plan_hash"],fondeadora_investment_review=altered)
        first=self.book.confirm(self.doc["id"],revision=1,plan_hash=plan["plan_hash"],fondeadora_investment_review=review)
        retry=self.book.confirm(self.doc["id"],revision=1,plan_hash="stale",fondeadora_investment_review=review)
        self.assertEqual(first["status"],"imported");self.assertTrue(retry["duplicate"])
        self.assertEqual(self.book.summary()["movements"],4)

    def test_failure_after_ledger_write_rolls_back_entire_import(self):
        review=review_for(self.doc,self.data);plan=self.book.preview(self.doc["id"],fondeadora_investment_review=review)
        original=self.book.store.record_many
        def fail(rows):original(rows);raise ValueError("rollback de Bóveda")
        with patch.object(self.book.store,"record_many",side_effect=fail):
            with self.assertRaisesRegex(ValueError,"rollback de Bóveda"):
                self.book.confirm(self.doc["id"],revision=1,plan_hash=plan["plan_hash"],fondeadora_investment_review=review)
        self.assertEqual(self.book.summary()["documents"],0)
        self.assertEqual(self.book.summary()["movements"],0)

    def test_uploaded_image_uses_local_ocr_evidence_for_the_same_review_flow(self):
        from hashlib import sha256
        from finanzas.imaging import ImageEvidence,OcrLine
        text_lines=["Fondea Technologies", "Estado Apartado a 30 días", "Enero 1-Enero 31, 2026",
            "CLABE 111111111111111111", "Referencia REF-BOVEDA-001", "MXN",
            "Saldo inicial $100.00", "Rendimiento bruto total $5.00", "ISR retenido total $1.00",
            "Saldo final $104.00", "05/01/2026 Capital aportado $20.00", "15/01/2026 Capital retirado $20.00",
            "31/01/2026 Rendimiento bruto $5.00", "31/01/2026 ISR retenido $1.00"]
        identifier=sha256("\n".join(text_lines).encode()).hexdigest()
        evidence=ImageEvidence(identifier,(800,1200),(800,1200),False,"PNG","spa+eng",
            tuple(OcrLine(str(i),line,Decimal("99"),(0,i*30,500,24)) for i,line in enumerate(text_lines)),())
        class Engine:
            def read(self,_):return evidence
        raw=b"synthetic image input"
        doc=upload(self.path,raw,engine=Engine())
        review=review_for(doc,raw)
        plan=self.book.preview(doc["id"],expected_revision=1,fondeadora_investment_review=review)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.assertEqual(plan["periods"][0]["product_name"],"Apartado a 30 días")

    def test_image_catalog_groups_observed_product_by_period_without_inventing_balance(self):
        from tests.test_images import FixedEngine,evidence
        lines=["Fondea Technologies","Estado de movimientos Apartado a 30 días",
            "Enero 1-Enero 31, 2026","CLABE 111111111111111111","03/01/2026 Apartado a 30 días -$10.00"]
        doc=upload(self.path,b"synthetic catalog image",engine=FixedEngine(evidence(lines)))
        with Inbox(self.path) as inbox:listed=next(row for row in inbox.list() if row["id"]==doc["id"])
        self.assertTrue(any("Apartado a 30 días" in product for product in listed["products"]))
        investment=doc["result"]["views"]["investments"]["data"]
        self.assertNotIn("investment_balance",investment["document_preview"])
        self.assertEqual(investment["investment_products"][0]["status"],"context_only")

    def test_real_local_ocr_image_upload_keeps_product_as_unverified_context(self):
        from tests.test_images import picture
        lines=["Fondea Technologies S A de C V S F P", "Estado de inversión Apartado a 30 días",
            "Enero 1-Enero 31, 2026", "CLABE interbancaria 111111111111111111", "MXN"]
        image=picture(lines)
        with Inbox(self.path) as inbox:doc=inbox.upload(image,"captura FICTICIA.png")
        self.assertEqual(doc["result"]["format"],"image")
        self.assertEqual(doc["result"]["institution"],"fondeadora")
        data=doc["result"]["views"]["investments"]["data"]["document_preview"]
        self.assertEqual(data["status"],"section_missing")
        self.assertFalse(doc["result"]["views"]["investments"]["ready_to_import"])

    def test_real_local_ocr_image_can_be_reviewed_and_confirmed_with_exact_citations(self):
        from tests.test_images import picture
        lines=["Fondea Technologies S.A. de C.V. S.F.P.","Estado de inversion Apartado a 30 dias",
            "Enero 1-Enero 31, 2026 (31 dias)","CLABE interbancaria 111111111111111111",
            "Referencia de producto REF-BOVEDA-001","MXN","Saldo inicial $100.00",
            "Rendimiento bruto total $5.00","ISR retenido total $1.00","Saldo final $104.00",
            "Fecha Descripcion Importe","05/01/2026 Capital aportado $20.00",
            "15/01/2026 Capital retirado $20.00","31/01/2026 Rendimiento bruto $5.00",
            "31/01/2026 ISR retenido $1.00"]
        data=picture(lines);doc=upload(self.path,data);review=review_for(doc,data)
        plan=self.book.preview(doc["id"],expected_revision=1,fondeadora_investment_review=review)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        result=self.book.confirm(doc["id"],revision=1,plan_hash=plan["plan_hash"],fondeadora_investment_review=review)
        self.assertEqual(result["status"],"imported")
        ledger=self.book.store.load_ledger()
        self.assertEqual(ledger.external_contributions("MXN"),0)
        self.assertEqual(ledger.interest_received("MXN"),Decimal("5.00"))
        self.assertEqual(ledger.withholding_recorded("MXN"),Decimal("1.00"))
        self.assertFalse(doc["result"]["views"]["investments"]["ready_to_import"])


class FondeadoraVaultHttpTests(unittest.TestCase):
    from tests.test_intake import LocalHttpTests as _Http
    setUp=_Http.setUp
    tearDown=_Http.tearDown
    request=_Http.request

    def test_pdf_review_and_confirm_http_preserves_components(self):
        data=statement();doc=self.request("/api/upload",data,raw=True,headers={"X-Filename":"Fondeadora FICTICIA.pdf"})
        review=review_for(doc,data)
        plan=self.request('/api/documents/'+doc["id"]+'/plan',dict(revision=1,fondeadora_investment_review=review))
        self.assertTrue(plan["can_confirm"],plan["issues"])
        result=self.request('/api/documents/'+doc["id"]+'/confirm',dict(revision=1,plan_hash=plan["plan_hash"],fondeadora_investment_review=review))
        self.assertEqual(result["status"],"imported")
        book=self.request('/api/book')
        self.assertEqual(book["documents"],1);self.assertEqual(book["movements"],4)

    def test_large_monthly_review_body_over_8kib_can_plan_and_confirm(self):
        head="""Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversion Apartado a 30 dias
Enero 1-Enero 31, 2026 (31 dias)
CLABE interbancaria 111111111111111111
Referencia de producto REF-BOVEDA-001
MXN
Saldo inicial $100.00
Rendimiento bruto total $0.31
ISR retenido total $0.31
Saldo final $100.00
"""
        lines=["Fecha Descripcion Importe"]
        for day in range(1,32):
            lines.append(f"{day:02d}/01/2026 Rendimiento bruto $0.01")
            lines.append(f"{day:02d}/01/2026 ISR retenido $0.01")
        data=synthetic_pdf([head,"\n".join(lines)])
        doc=self.request('/api/upload',data,raw=True,headers={"X-Filename":"Fondeadora mensual FICTICIO.pdf"})
        source=_source_lines(doc,data)
        def cited(fragment,amount):
            for page_no,page in enumerate(source,1):
                for line_no,line in enumerate(page,1):
                    if fragment in line:
                        return dict(amount=amount,quote=line.strip(),locator=f"pagina {page_no}, linea {line_no}")
            raise AssertionError("fixture mensual incompleto: "+fragment)
        review=dict(intent="investment_statement",product_name="Apartado a 30 dias",
            account_reference="REF-BOVEDA-001",period_start="2026-01-01",period_end="2026-01-31",
            ownership_confirmed=True,complete_review=True,
            opening=cited("Saldo inicial", "100.00"),closing=cited("Saldo final", "100.00"),
            interest_total=cited("Rendimiento bruto total", "0.31"),
            withholding_total=cited("ISR retenido total", "0.31"),rows=[])
        for day in range(1,32):
            prefix=f"{day:02d}/01/2026 "
            review["rows"].append(dict(kind="interest",effective_date=f"2026-01-{day:02d}",**cited(prefix+"Rendimiento bruto","0.01")))
            review["rows"].append(dict(kind="withholding",effective_date=f"2026-01-{day:02d}",**cited(prefix+"ISR retenido","0.01")))
        payload=dict(revision=1,fondeadora_investment_review=review)
        self.assertGreater(len(__import__("json").dumps(payload).encode()),8192)
        plan=self.request('/api/documents/'+doc["id"]+'/plan',payload)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        result=self.request('/api/documents/'+doc["id"]+'/confirm',payload|{"plan_hash":plan["plan_hash"]})
        self.assertEqual(result["status"],"imported")
        self.assertEqual(self.request('/api/book')["movements"],62)


if __name__=="__main__":unittest.main()
