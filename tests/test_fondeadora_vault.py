"""Importación revisada por producto Fondeadora con citas locales exactas."""
from pathlib import Path
from decimal import Decimal
import json
import tempfile
import unittest
from unittest.mock import patch

from finanzas.book import FinancialBook
from finanzas.fondeadora_vault import _source_lines, product_key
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

    def test_reference_must_match_full_source_and_canonical_identity_ignores_case(self):
        review=review_for(self.doc,self.data)
        canonical=self.book.preview(self.doc["id"],fondeadora_investment_review=review)
        case_variant=review|{"account_reference":"ref-boveda-001"}
        normalized=self.book.preview(self.doc["id"],fondeadora_investment_review=case_variant)
        self.assertTrue(canonical["can_confirm"],canonical["issues"])
        self.assertTrue(normalized["can_confirm"],normalized["issues"])
        self.assertEqual(canonical["periods"][0]["account"],normalized["periods"][0]["account"])
        self.book.confirm(self.doc["id"],revision=1,plan_hash=canonical["plan_hash"],fondeadora_investment_review=review)

        abbreviated=review|{"account_reference":"REF-BOVEDA"}
        blocked=self.book.preview(self.doc["id"],fondeadora_investment_review=abbreviated)
        self.assertFalse(blocked.get("duplicate",False))
        self.assertFalse(blocked["can_confirm"])
        self.assertTrue(any("referencia completa" in issue for issue in blocked["issues"]))
        with self.assertRaisesRegex(ValueError,"plan contiene problemas"):
            self.book.confirm(self.doc["id"],revision=1,plan_hash=blocked.get("plan_hash",""),
                fondeadora_investment_review=abbreviated)
        self.assertEqual(self.book.summary()["movements"],4)

    def test_product_reference_cannot_be_substituted_by_a_full_account_reference(self):
        data=synthetic_pdf(["""Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversión Apartado a 30 dias
Enero 1-Enero 31, 2026 (31 días)
CLABE interbancaria 111111111111111111
Referencia de Cuenta REF-CUENTA-001
Referencia de Producto REF-BOVEDA-001
MXN
Saldo inicial $100.00
Rendimiento bruto total $5.00
ISR retenido total $1.00
Saldo final $104.00
05/01/2026 Capital aportado $20.00
15/01/2026 Capital retirado $20.00
31/01/2026 Rendimiento bruto $5.00
31/01/2026 ISR retenido $1.00
"""])
        doc=upload(self.path,data)
        product_review=review_for(doc,data)
        account_ref=self.book.preview(doc["id"],expected_revision=1,
            fondeadora_investment_review=product_review|{"account_reference":"REF-CUENTA-001"})
        self.assertFalse(account_ref["can_confirm"],account_ref)
        self.assertTrue(any("referencia completa" in issue for issue in account_ref["issues"]),account_ref["issues"])
        correct=self.book.preview(doc["id"],expected_revision=1,fondeadora_investment_review=product_review)
        self.assertTrue(correct["can_confirm"],correct["issues"])

    def test_amount_precision_beyond_two_decimals_is_never_truncated(self):
        data=synthetic_pdf(["""Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversión Apartado a 30 dias
Enero 1-Enero 31, 2026 (31 días)
CLABE interbancaria 111111111111111111
Referencia de producto REF-BOVEDA-001
MXN
Saldo inicial $100.00
Rendimiento bruto total $5.009
ISR retenido total $1.009
Saldo final $104.00
""", """Fecha Descripción Importe
31/01/2026 Rendimiento bruto $5.009
31/01/2026 ISR retenido $1.009
"""])
        doc=upload(self.path,data);source=_source_lines(doc,data)
        def evidence(fragment,amount):
            for p,page in enumerate(source,1):
                for n,line in enumerate(page,1):
                    if fragment.casefold() in line.casefold():
                        return dict(amount=amount,quote=line.strip(),locator=f"pagina {p}, linea {n}")
            raise AssertionError("falta importe de precisión extendida: "+fragment)
        review=dict(intent="investment_statement",product_name="Apartado a 30 dias",account_reference="REF-BOVEDA-001",
            period_start="2026-01-01",period_end="2026-01-31",ownership_confirmed=True,complete_review=True,
            opening=evidence("Saldo inicial","100.00"),closing=evidence("Saldo final","104.00"),
            interest_total=evidence("Rendimiento bruto total","5.00"),withholding_total=evidence("ISR retenido total","1.00"),
            rows=[dict(kind="interest",effective_date="2026-01-31",**evidence("31/01/2026 Rendimiento bruto","5.00")),
                  dict(kind="withholding",effective_date="2026-01-31",**evidence("31/01/2026 ISR retenido","1.00"))])
        plan=self.book.preview(doc["id"],expected_revision=1,fondeadora_investment_review=review)
        self.assertFalse(plan["can_confirm"],plan)
        self.assertTrue(any("no aparece en la evidencia" in issue for issue in plan["issues"]),plan["issues"])
        self.assertEqual(self.book.summary()["movements"],0)

    def test_same_term_apartados_keep_published_discriminators_in_identity(self):
        source=[("Referencia de producto REF-COMUN-01", "Producto Apartado a 30 dias A",
                 "Producto Apartado a 30 dias B")]
        base=dict(account_reference="REF-COMUN-01",period_start="2026-01-01",period_end="2026-01-31")
        account_a,key_a=product_key(base|{"product_name":"Apartado a 30 dias A"},source)
        account_b,key_b=product_key(base|{"product_name":"Apartado a 30 dias B"},source)
        self.assertNotEqual(account_a,account_b)
        self.assertNotEqual(key_a,key_b)

    def test_projected_or_uncollected_balances_and_movements_stay_pending(self):
        head="""Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversión Apartado a 30 dias
Enero 1-Enero 31, 2026 (31 días)
CLABE interbancaria 111111111111111111
Referencia de producto REF-BOVEDA-001
MXN
Saldo inicial $100.00
Rendimiento bruto total estimado al vencimiento $5.00
ISR retenido total estimado al vencimiento $1.00
Saldo final estimado al vencimiento $104.00
"""
        rows="""Fecha Descripción Importe
05/01/2026 Capital aportado $20.00
15/01/2026 Capital retirado $20.00
31/01/2026 Rendimiento bruto estimado al vencimiento $5.00
31/01/2026 ISR retenido estimado al vencimiento $1.00
"""
        data=synthetic_pdf([head,rows]);doc=upload(self.path,data);source=_source_lines(doc,data)
        def evidence(fragment,amount):
            for p,page in enumerate(source,1):
                for n,line in enumerate(page,1):
                    if fragment.casefold() in line.casefold():
                        return dict(amount=amount,quote=line.strip(),locator=f"pagina {p}, linea {n}")
            raise AssertionError("falta línea proyectada: "+fragment)
        review=dict(intent="investment_statement",product_name="Apartado a 30 dias",account_reference="REF-BOVEDA-001",
            period_start="2026-01-01",period_end="2026-01-31",ownership_confirmed=True,complete_review=True,
            opening=evidence("Saldo inicial","100.00"),closing=evidence("Saldo final","104.00"),
            interest_total=evidence("Rendimiento bruto total","5.00"),withholding_total=evidence("ISR retenido total","1.00"),
            rows=[dict(kind="principal_in",effective_date="2026-01-05",**evidence("Capital aportado","20.00")),
                  dict(kind="principal_out",effective_date="2026-01-15",**evidence("Capital retirado","20.00")),
                  dict(kind="interest",effective_date="2026-01-31",**evidence("Rendimiento bruto estimado","5.00")),
                  dict(kind="withholding",effective_date="2026-01-31",**evidence("ISR retenido estimado","1.00"))])
        plan=self.book.preview(doc["id"],expected_revision=1,fondeadora_investment_review=review)
        self.assertFalse(plan["can_confirm"],plan)
        self.assertTrue(any("estimado" in issue for issue in plan["issues"]),plan["issues"])
        self.assertEqual(self.book.summary()["movements"],0)

    def test_plural_gross_interest_terms_are_accepted_with_exact_source_evidence(self):
        variants=(("Rendimientos brutos totales", "Rendimientos brutos"),
                  ("Intereses brutos totales", "Intereses brutos"),
                  ("Interés bruto total", "Interés bruto"))
        for total_label,row_label in variants:
            with self.subTest(total_label=total_label):
                head=f"""Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversión Apartado a 30 dias
Enero 1-Enero 31, 2026 (31 días)
CLABE interbancaria 111111111111111111
Referencia de producto REF-BOVEDA-001
MXN
Saldo inicial $100.00
{total_label} $5.00
ISR retenido total $1.00
Saldo final $104.00
"""
                rows=f"""Fecha Descripción Importe
05/01/2026 Capital aportado $20.00
15/01/2026 Capital retirado $20.00
31/01/2026 {row_label} $5.00
31/01/2026 ISR retenido $1.00
"""
                data=synthetic_pdf([head,rows]);doc=upload(self.path,data);source=_source_lines(doc,data)
                def evidence(fragment,amount):
                    for p,page in enumerate(source,1):
                        for n,line in enumerate(page,1):
                            if fragment.casefold() in line.casefold():
                                return dict(amount=amount,quote=line.strip(),locator=f"pagina {p}, linea {n}")
                    raise AssertionError("falta línea bruta: "+fragment)
                review=dict(intent="investment_statement",product_name="Apartado a 30 dias",account_reference="REF-BOVEDA-001",
                    period_start="2026-01-01",period_end="2026-01-31",ownership_confirmed=True,complete_review=True,
                    opening=evidence("Saldo inicial","100.00"),closing=evidence("Saldo final","104.00"),
                    interest_total=evidence(total_label,"5.00"),withholding_total=evidence("ISR retenido total","1.00"),
                    rows=[dict(kind="principal_in",effective_date="2026-01-05",**evidence("Capital aportado","20.00")),
                          dict(kind="principal_out",effective_date="2026-01-15",**evidence("Capital retirado","20.00")),
                          dict(kind="interest",effective_date="2026-01-31",**evidence("31/01/2026 "+row_label,"5.00")),
                          dict(kind="withholding",effective_date="2026-01-31",**evidence("31/01/2026 ISR retenido","1.00"))])
                plan=self.book.preview(doc["id"],expected_revision=1,fondeadora_investment_review=review)
                self.assertTrue(plan["can_confirm"],plan["issues"])

    def test_same_product_across_two_months_keeps_one_account_and_distinct_evolution_periods(self):
        january=review_for(self.doc,self.data)
        jan_plan=self.book.preview(self.doc["id"],fondeadora_investment_review=january)
        self.assertTrue(jan_plan["can_confirm"],jan_plan["issues"])
        self.book.confirm(self.doc["id"],revision=1,plan_hash=jan_plan["plan_hash"],fondeadora_investment_review=january)
        february=synthetic_pdf(["""Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversión Apartado a 30 dias
Febrero 1-Febrero 28, 2026 (28 días)
CLABE interbancaria 111111111111111111
Referencia de producto REF-BOVEDA-001
MXN
Capital inicial $104.00
Rendimiento bruto total $5.00
ISR retenido total $1.00
Capital final $108.00
""", """Fecha Descripción Importe
28/02/2026 Rendimiento bruto $5.00
28/02/2026 ISR retenido $1.00
"""])
        doc=upload(self.path,february)
        source=_source_lines(doc,february)
        def evidence(fragment,amount):
            for page_no,page in enumerate(source,1):
                for line_no,line in enumerate(page,1):
                    if fragment.casefold() in line.casefold():
                        return dict(amount=amount,quote=line.strip(),locator=f"pagina {page_no}, linea {line_no}")
            raise AssertionError("fixture de febrero incompleto: "+fragment)
        review=dict(intent="investment_statement",product_name="Apartado a 30 dias",account_reference="REF-BOVEDA-001",
            period_start="2026-02-01",period_end="2026-02-28",ownership_confirmed=True,complete_review=True,
            opening=evidence("Capital inicial","104.00"),closing=evidence("Capital final","108.00"),
            interest_total=evidence("Rendimiento bruto total","5.00"),withholding_total=evidence("ISR retenido total","1.00"),
            rows=[dict(kind="interest",effective_date="2026-02-28",**evidence("28/02/2026 Rendimiento bruto","5.00")),
                  dict(kind="withholding",effective_date="2026-02-28",**evidence("28/02/2026 ISR retenido","1.00"))])
        feb_plan=self.book.preview(doc["id"],fondeadora_investment_review=review)
        self.assertTrue(feb_plan["can_confirm"],feb_plan["issues"])
        self.book.confirm(doc["id"],revision=1,plan_hash=feb_plan["plan_hash"],fondeadora_investment_review=review)
        summary=self.book.summary()
        accounts=[account for account in summary["accounts"] if account["institution"]=="fondeadora"]
        self.assertEqual(len(accounts),1)
        account=accounts[0]
        self.assertEqual(account["periods"],2)
        self.assertEqual(account["interest"],"10.00")
        self.assertEqual(account["withholding_documented"],"2.00")
        evolution=[account for account in self.book.evolution()["accounts"] if account["institution"]=="fondeadora"]
        self.assertEqual(len(evolution),1)
        self.assertEqual(len(evolution[0]["history"]),2)
        self.assertEqual({item["document_id"] for item in evolution[0]["history"]},{self.doc["id"],doc["id"]})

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

    def test_individual_interest_row_cannot_substitute_for_published_total_when_omissions_cancel(self):
        head="""Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversión Apartado a 30 dias
Enero 1-Enero 31, 2026 (31 días)
CLABE interbancaria 111111111111111111
Referencia de producto REF-BOVEDA-001
MXN
Saldo inicial $100.00
Rendimiento bruto total $10.00
ISR retenido total $1.00
Saldo final $104.00
"""
        rows="""Fecha Descripción Importe
05/01/2026 Capital aportado $20.00
10/01/2026 Capital retirado $20.00
20/01/2026 Rendimiento bruto $5.00
25/01/2026 Rendimiento bruto $5.00
28/01/2026 Capital retirado $5.00
31/01/2026 ISR retenido $1.00
"""
        data=synthetic_pdf([head,rows]);doc=upload(self.path,data)
        review=review_for(doc,data,interest_total="5.00")
        source=_source_lines(doc,data)
        for page_index,page_lines in enumerate(source,1):
            for line_index,line in enumerate(page_lines,1):
                if "20/01/2026 Rendimiento bruto $5.00" in line:
                    review["interest_total"] = dict(amount="5.00",quote=line.strip(),
                        locator=f"pagina {page_index}, linea {line_index}")
        plan=self.book.preview(doc["id"],expected_revision=1,fondeadora_investment_review=review)
        self.assertFalse(plan["can_confirm"],plan)
        self.assertTrue(any("movimiento individual" in issue for issue in plan["issues"]),plan["issues"])
        # 100 + 20 - 20 + 5 - 1 = 104; the missing 5 interest and 5 withdrawal cancel.
        initial=Decimal("100")+Decimal("20")-Decimal("20")+Decimal("5")-Decimal("1")
        self.assertEqual(initial,Decimal("104"))
        self.assertEqual(self.book.summary()["movements"],0)

    def test_individual_withholding_row_cannot_substitute_for_published_tax_total(self):
        review=review_for(self.doc,self.data)
        source=_source_lines(self.doc,self.data)
        page_no,line_no,line=next((page_no,line_no,line) for page_no,page in enumerate(source,1)
            for line_no,line in enumerate(page,1) if "31/01/2026 ISR retenido $1.00" in line)
        review["withholding_total"]=dict(amount="1.00",quote=line.strip(),
            locator=f"pagina {page_no}, linea {line_no}")
        plan=self.book.preview(self.doc["id"],fondeadora_investment_review=review)
        self.assertFalse(plan["can_confirm"],plan)
        self.assertTrue(any("movimiento individual" in issue for issue in plan["issues"]),plan["issues"])

    def test_net_or_ambiguous_yield_cannot_be_imported_as_gross_when_balance_still_matches(self):
        for reported,row_label in (("Rendimiento neto total","Rendimiento neto"),
                                   ("Rendimiento total","Rendimiento")):
            with self.subTest(reported=reported):
                head=f"""Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversión Apartado a 30 dias
Enero 1-Enero 31, 2026 (31 días)
CLABE interbancaria 111111111111111111
Referencia de producto REF-BOVEDA-001
MXN
Saldo inicial $100.00
{reported} $5.00
ISR retenido total $1.00
Saldo final $104.00
"""
                rows=f"""Fecha Descripción Importe
30/01/2026 {row_label} $5.00
31/01/2026 ISR retenido $1.00
31/01/2026 Capital retirado $1.00
"""
                data=synthetic_pdf([head,rows]);doc=upload(self.path,data);source=_source_lines(doc,data)
                def evidence(fragment,amount):
                    page_no,line_no,line=next((page_no,line_no,line) for page_no,page in enumerate(source,1)
                        for line_no,line in enumerate(page,1) if fragment.casefold() in line.casefold())
                    return dict(amount=amount,quote=line.strip(),locator=f"pagina {page_no}, linea {line_no}")
                review=dict(intent="investment_statement",product_name="Apartado a 30 dias",
                    account_reference="REF-BOVEDA-001",period_start="2026-01-01",period_end="2026-01-31",
                    ownership_confirmed=True,complete_review=True,opening=evidence("Saldo inicial","100.00"),
                    closing=evidence("Saldo final","104.00"),interest_total=evidence(reported,"5.00"),
                    withholding_total=evidence("ISR retenido total","1.00"),
                    rows=[dict(kind="interest",effective_date="2026-01-30",**evidence("30/01/2026 "+row_label,"5.00")),
                          dict(kind="withholding",effective_date="2026-01-31",**evidence("ISR retenido $1.00","1.00"))])
                plan=self.book.preview(doc["id"],fondeadora_investment_review=review)
                self.assertFalse(plan["can_confirm"],plan)
                self.assertTrue(any("bruto" in issue for issue in plan["issues"]),plan["issues"])
                # The incorrect net-as-gross choice plus omitted withdrawal still reconstructs 104.
                self.assertEqual(Decimal("100")+Decimal("5")-Decimal("1"),Decimal("104"))
                self.assertEqual(self.book.summary()["movements"],0)

    def test_gross_interest_reversal_cannot_be_recorded_as_a_positive_collection(self):
        data=synthetic_pdf(["""Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversión Apartado a 30 dias
Enero 1-Enero 31, 2026 (31 días)
CLABE interbancaria 111111111111111111
Referencia de producto REF-BOVEDA-001
MXN
Saldo inicial $100.00
Reverso de rendimiento bruto total $5.00
ISR retenido total $0.00
Saldo final $105.00
""", """Fecha Descripción Importe
05/01/2026 Capital aportado $10.00
31/01/2026 Reverso de rendimiento bruto $5.00
"""])
        doc=upload(self.path,data);source=_source_lines(doc,data)
        def evidence(fragment,amount):
            for p,page in enumerate(source,1):
                for n,line in enumerate(page,1):
                    if fragment.casefold() in line.casefold():
                        return dict(amount=amount,quote=line.strip(),locator=f"pagina {p}, linea {n}")
            raise AssertionError("falta evidencia del reverso: "+fragment)
        review=dict(intent="investment_statement",product_name="Apartado a 30 dias",account_reference="REF-BOVEDA-001",
            period_start="2026-01-01",period_end="2026-01-31",ownership_confirmed=True,complete_review=True,
            opening=evidence("Saldo inicial","100.00"),closing=evidence("Saldo final","105.00"),
            interest_total=evidence("Reverso de rendimiento bruto total","5.00"),
            withholding_total=evidence("ISR retenido total","0.00"),
            rows=[dict(kind="interest",effective_date="2026-01-31",**evidence("31/01/2026 Reverso de rendimiento bruto","5.00"))])
        plan=self.book.preview(doc["id"],expected_revision=1,fondeadora_investment_review=review)
        self.assertFalse(plan["can_confirm"],plan)
        self.assertTrue(any("reverso" in issue for issue in plan["issues"]),plan["issues"])
        self.assertEqual(self.book.summary()["movements"],0)

    def test_capital_cancellation_cannot_be_reclassified_as_a_contribution_when_omissions_compensate(self):
        data=synthetic_pdf(["""Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversión Apartado a 30 dias
Enero 1-Enero 31, 2026 (31 días)
CLABE interbancaria 111111111111111111
Referencia de producto REF-BOVEDA-001
MXN
Saldo inicial $100.00
Rendimiento bruto total $5.00
ISR retenido total $1.00
Saldo final $114.00
""", """Fecha Descripción Importe
05/01/2026 Capital aportado $20.00
10/01/2026 Cancelación de capital aportado $10.00
31/01/2026 Rendimiento bruto $5.00
31/01/2026 ISR retenido $1.00
"""])
        doc=upload(self.path,data);source=_source_lines(doc,data)
        def evidence(fragment,amount):
            for page_no,page in enumerate(source,1):
                for line_no,line in enumerate(page,1):
                    if fragment.casefold() in line.casefold():
                        return dict(amount=amount,quote=line.strip(),locator=f"pagina {page_no}, linea {line_no}")
            raise AssertionError("falta evidencia de capital: "+fragment)
        review=dict(intent="investment_statement",product_name="Apartado a 30 dias",account_reference="REF-BOVEDA-001",
            period_start="2026-01-01",period_end="2026-01-31",ownership_confirmed=True,complete_review=True,
            opening=evidence("Saldo inicial","100.00"),closing=evidence("Saldo final","114.00"),
            interest_total=evidence("Rendimiento bruto total","5.00"),withholding_total=evidence("ISR retenido total","1.00"),
            rows=[dict(kind="principal_in",effective_date="2026-01-10",**evidence("Cancelación de capital aportado","10.00")),
                dict(kind="interest",effective_date="2026-01-31",**evidence("Rendimiento bruto $","5.00")),
                dict(kind="withholding",effective_date="2026-01-31",**evidence("ISR retenido $","1.00"))])
        plan=self.book.preview(doc["id"],expected_revision=1,fondeadora_investment_review=review)
        self.assertFalse(plan["can_confirm"],plan)
        self.assertTrue(any("capital no soportado" in issue for issue in plan["issues"]),plan["issues"])
        self.assertEqual(self.book.summary()["movements"],0)
        # La igualdad aritmética por sí sola no acredita la semántica de la línea cancelada.
        self.assertEqual(Decimal("100")+Decimal("10")+Decimal("5")-Decimal("1"),Decimal("114"))

    def test_isr_refund_or_cancellation_cannot_be_retention_even_with_abbreviated_quote(self):
        variants=(
            ("Devolución de ISR total", "31/01/2026 Devolución de ISR $1.00", "de ISR total", "de ISR"),
            ("ISR retenido total", "31/01/2026 Cancelación de ISR retenido $1.00", "ISR retenido total $1.00", "ISR retenido"),
            ("ISR devuelto total", "31/01/2026 ISR devuelto $1.00", "ISR devuelto total $1.00", "ISR"),
            ("ISR retenido total", "31/01/2026 ISR retenido $1.00", "ISR total", "ISR"),
            ("Retención total de IVA", "31/01/2026 Retención de IVA $1.00", "Retención total de IVA $1.00", "Retención de IVA"),
        )
        for total_line,row_line,total_quote,row_quote in variants:
            with self.subTest(row=row_line):
                head=f"""Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversión Apartado a 30 dias
Enero 1-Enero 31, 2026 (31 días)
CLABE interbancaria 111111111111111111
Referencia de producto REF-BOVEDA-001
MXN
Saldo inicial $100.00
Rendimiento bruto total $5.00
{total_line} $1.00
Saldo final $104.00
"""
                rows=f"""Fecha Descripción Importe
31/01/2026 Rendimiento bruto $5.00
{row_line}
"""
                data=synthetic_pdf([head,rows]);doc=upload(self.path,data);source=_source_lines(doc,data)
                def cited(fragment,amount,quote=None):
                    page_no,line_no,line=next((page_no,line_no,line) for page_no,page in enumerate(source,1)
                        for line_no,line in enumerate(page,1) if fragment.casefold() in line.casefold())
                    return dict(amount=amount,quote=quote or line.strip(),locator=f"pagina {page_no}, linea {line_no}")
                review=dict(intent="investment_statement",product_name="Apartado a 30 dias",
                    account_reference="REF-BOVEDA-001",period_start="2026-01-01",period_end="2026-01-31",
                    ownership_confirmed=True,complete_review=True,opening=cited("Saldo inicial","100.00"),
                    closing=cited("Saldo final","104.00"),interest_total=cited("Rendimiento bruto total","5.00"),
                    withholding_total=cited(total_line,"1.00",total_quote),
                    rows=[dict(kind="interest",effective_date="2026-01-31",**cited("Rendimiento bruto $5.00","5.00")),
                          dict(kind="withholding",effective_date="2026-01-31",**cited(row_line,"1.00",row_quote))])
                plan=self.book.preview(doc["id"],fondeadora_investment_review=review)
                self.assertFalse(plan["can_confirm"],plan)
                self.assertTrue(any(any(term in issue for term in
                    ("devolución", "retención", "abreviada", "no coincide con el original", "ISR"))
                    for issue in plan["issues"]),plan["issues"])
                self.assertEqual(self.book.summary()["movements"],0)
                self.assertEqual(Decimal("100")+Decimal("5")-Decimal("1"),Decimal("104"))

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

    def test_one_original_can_atomically_add_vault_and_apartado_without_skipping_second_product(self):
        data=synthetic_pdf(["""Fondea Technologies S.A. de C.V. S.F.P.
Estado de inversión Fondeadora
Enero 1-Enero 31, 2026 (31 días)
Referencia de producto REF-MULTI-001
MXN
Producto Bóveda Metal
Saldo inicial $100.00
Rendimiento bruto total $5.00
ISR retenido total $1.00
Saldo final $104.00
03/01/2026 Capital aportado $20.00
04/01/2026 Capital retirado $20.00
30/01/2026 Rendimiento bruto $5.00
30/01/2026 ISR retenido $1.00
Producto Apartado a 30 dias
Saldo inicial $200.00
Rendimiento bruto total $8.00
ISR retenido total $2.00
Saldo final $206.00
05/01/2026 Capital aportado $10.00
06/01/2026 Capital retirado $10.00
30/01/2026 Rendimiento bruto $8.00
30/01/2026 ISR retenido $2.00
"""])
        doc=upload(self.path,data)
        source=_source_lines(doc,data)
        lines=[(page_no,line_no,line) for page_no,page in enumerate(source,1)
               for line_no,line in enumerate(page,1)]
        def make_review(product,opening,closing,interest,tax):
            product_index=next(i for i,(_,_,line) in enumerate(lines) if product.casefold() in line.casefold())
            next_product=next((i for i in range(product_index+1,len(lines))
                if lines[i][2].casefold().startswith("producto ")),len(lines))
            section=lines[product_index:next_product]
            def evidence(fragment,amount):
                page_no,line_no,line=next(row for row in section if fragment.casefold() in row[2].casefold())
                return dict(amount=amount,quote=line.strip(),locator=f"pagina {page_no}, linea {line_no}")
            return dict(intent="investment_statement",product_name=product,account_reference="REF-MULTI-001",
                period_start="2026-01-01",period_end="2026-01-31",ownership_confirmed=True,complete_review=True,
                opening=evidence("Saldo inicial",opening),closing=evidence("Saldo final",closing),
                interest_total=evidence("Rendimiento bruto total",interest),
                withholding_total=evidence("ISR retenido total",tax),
                rows=[dict(kind="principal_in",effective_date="2026-01-03" if opening=="100.00" else "2026-01-05",**evidence("Capital aportado", "20.00" if opening=="100.00" else "10.00")),
                      dict(kind="principal_out",effective_date="2026-01-04" if opening=="100.00" else "2026-01-06",**evidence("Capital retirado", "20.00" if opening=="100.00" else "10.00")),
                      dict(kind="interest",effective_date="2026-01-30",**evidence("Rendimiento bruto $",interest)),
                      dict(kind="withholding",effective_date="2026-01-30",**evidence("ISR retenido $",tax))])
        vault=make_review("Bóveda Metal","100.00","104.00","5.00","1.00")
        apartado=make_review("Apartado a 30 dias","200.00","206.00","8.00","2.00")
        reused_vault_lines = vault | {"product_name": "Apartado a 30 dias"}
        rejected = self.book.preview(doc["id"], expected_revision=1,
            fondeadora_investment_review=reused_vault_lines)
        self.assertFalse(rejected["can_confirm"], rejected)
        self.assertTrue(any("sección del producto" in issue for issue in rejected["issues"]), rejected["issues"])
        first=self.book.preview(doc["id"],expected_revision=1,fondeadora_investment_review=vault)
        self.assertTrue(first["can_confirm"],first["issues"])
        self.book.confirm(doc["id"],revision=1,plan_hash=first["plan_hash"],fondeadora_investment_review=vault)
        reused_existing = self.book.preview(doc["id"], expected_revision=1,
            fondeadora_investment_review=apartado | {"product_name": "Bóveda Metal"})
        self.assertFalse(reused_existing["can_confirm"], reused_existing)
        self.assertTrue(any("sección del producto" in issue for issue in reused_existing["issues"]), reused_existing["issues"])
        second=self.book.preview(doc["id"],expected_revision=1,fondeadora_investment_review=apartado)
        self.assertTrue(second["can_confirm"],second)
        self.assertNotEqual(first["periods"][0]["account"],second["periods"][0]["account"])
        original_record_many=self.book.store.record_many
        def fail_after_product_write(rows):
            original_record_many(rows)
            raise ValueError("rollback segundo producto")
        with patch.object(self.book.store,"record_many",side_effect=fail_after_product_write):
            with self.assertRaisesRegex(ValueError,"rollback segundo producto"):
                self.book.confirm(doc["id"],revision=1,plan_hash=second["plan_hash"],fondeadora_investment_review=apartado)
        after_rollback=self.book.summary()
        self.assertEqual(after_rollback["documents"],1)
        self.assertEqual(after_rollback["movements"],4)
        self.book.confirm(doc["id"],revision=1,plan_hash=second["plan_hash"],fondeadora_investment_review=apartado)
        retry=self.book.confirm(doc["id"],revision=1,plan_hash="stale",fondeadora_investment_review=vault)
        second_retry=self.book.confirm(doc["id"],revision=1,plan_hash="stale",fondeadora_investment_review=apartado)
        self.assertTrue(retry["duplicate"])
        self.assertTrue(second_retry["duplicate"])
        summary=self.book.summary()
        self.assertEqual(summary["documents"],1)
        self.assertEqual(summary["movements"],8)
        self.assertEqual({account["portfolio"] for account in summary["accounts"]},{"Bóveda Metal","Apartado a 30 dias"})
        import json
        saved=json.loads(self.book.db.execute("SELECT plan_json FROM book_batches WHERE document_id=?",(doc["id"],)).fetchone()[0])
        self.assertEqual(len(saved["vault_products"]),2)
        self.assertEqual({product["product_name"] for product in saved["vault_products"]},{"Bóveda Metal","Apartado a 30 dias"})
        self.assertTrue(all(product["evidence_review"]["components"] for product in saved["vault_products"]))

    def test_operational_and_vault_components_import_from_one_original_in_either_order(self):
        from tests.test_fondeadora import statement as operational_statement
        pages=operational_statement(explained=True)
        pages[0]+="""\nMXN
Referencia de producto REF-BOVEDA-001
Producto Bóveda Metal
Capital inicial $100.00
Rendimiento bruto total $5.00
ISR retenido total $1.00
Capital final $104.00
05/01/2026 Capital aportado $20.00
15/01/2026 Capital retirado $20.00
31/01/2026 Rendimiento bruto $5.00
31/01/2026 ISR retenido $1.00
"""
        data=synthetic_pdf(pages)
        for order in (("operational","vault"),("vault","operational")):
            with self.subTest(order=order),tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/"inbox.sqlite3"
                doc=upload(path,data)
                book=FinancialBook(path)
                try:
                    source=_source_lines(doc,data)
                    def evidence(fragment,amount):
                        for page_no,page in enumerate(source,1):
                            for line_no,line in enumerate(page,1):
                                if fragment.casefold() in line.casefold():
                                    return dict(amount=amount,quote=line.strip(),locator=f"pagina {page_no}, linea {line_no}")
                        raise AssertionError("fixture combinado incompleto: "+fragment)
                    review=dict(intent="investment_statement",product_name="Bóveda Metal",account_reference="REF-BOVEDA-001",
                        period_start="2026-01-01",period_end="2026-01-31",ownership_confirmed=True,complete_review=True,
                        opening=evidence("Capital inicial","100.00"),closing=evidence("Capital final","104.00"),
                        interest_total=evidence("Rendimiento bruto total","5.00"),
                        withholding_total=evidence("ISR retenido total","1.00"),
                        rows=[dict(kind="principal_in",effective_date="2026-01-05",**evidence("05/01/2026 Capital aportado","20.00")),
                              dict(kind="principal_out",effective_date="2026-01-15",**evidence("15/01/2026 Capital retirado","20.00")),
                              dict(kind="interest",effective_date="2026-01-31",**evidence("31/01/2026 Rendimiento bruto","5.00")),
                              dict(kind="withholding",effective_date="2026-01-31",**evidence("31/01/2026 ISR retenido","1.00"))])
                    def prepare(component):
                        return book.preview(doc["id"],expected_revision=1,
                            fondeadora_investment_review=review if component=="vault" else None)
                    def confirm(component,plan):
                        return book.confirm(doc["id"],revision=1,plan_hash=plan["plan_hash"],
                            fondeadora_investment_review=review if component=="vault" else None)
                    first,second=order
                    first_plan=prepare(first)
                    self.assertTrue(first_plan["can_confirm"],first_plan["issues"])
                    confirm(first,first_plan)
                    second_plan=prepare(second)
                    self.assertTrue(second_plan["can_confirm"],second_plan)
                    before=book.summary()["movements"]
                    original=book.store.record_many
                    def fail_after_write(rows):
                        original(rows)
                        raise ValueError("rollback segundo componente")
                    with patch.object(book.store,"record_many",side_effect=fail_after_write):
                        with self.assertRaisesRegex(ValueError,"rollback segundo componente"):
                            confirm(second,second_plan)
                    self.assertEqual(book.summary()["documents"],1)
                    self.assertEqual(book.summary()["movements"],before)
                    second_plan=prepare(second)
                    self.assertTrue(second_plan["can_confirm"],second_plan)
                    confirm(second,second_plan)
                    summary=book.summary()
                    self.assertEqual(summary["documents"],1)
                    self.assertEqual(summary["movements"],7)
                    self.assertEqual(len(summary["accounts"]),2)
                    self.assertEqual(book.store.load_ledger().external_contributions("MXN"),0)
                    self.assertTrue(confirm(first,{"plan_hash":"stale"})["duplicate"])
                    self.assertTrue(confirm(second,{"plan_hash":"stale"})["duplicate"])
                    self.assertEqual(book.summary()["movements"],7)
                    saved=json.loads(book.db.execute("SELECT plan_json FROM book_batches WHERE document_id=?",(doc["id"],)).fetchone()[0])
                    self.assertEqual({item["key"] for item in saved["components"]},
                        {first_plan["component_key"],second_plan["component_key"]})
                    self.assertEqual(len(saved["vault_products"]),1)
                    persisted={item["key"]:item for item in saved["components"]}
                    expected={first_plan["component_key"]:first_plan,second_plan["component_key"]:second_plan}
                    for key,expected_plan in expected.items():
                        self.assertEqual(persisted[key]["plan"],expected_plan)
                        unhashed=dict(persisted[key]["plan"]);stored_hash=unhashed.pop("plan_hash")
                        self.assertEqual(stored_hash,persisted[key]["plan_hash"])
                        from finanzas.book import _hash
                        self.assertEqual(_hash(unhashed),stored_hash)
                    operational=persisted["fondeadora:operational"]["plan"]
                    for field in ("currency_source","currency_confirmation","issuer_printed","reported_terms"):
                        self.assertIn(field,operational)
                    product=saved["vault_products"][0]
                    self.assertEqual(product["plan"],persisted["fondeadora:"+product["product_key"]]["plan"])
                finally:
                    book.close()

    def test_reviewed_principal_rows_join_existing_manual_own_transfer_flow(self):
        from tests.test_fondeadora import statement as operational_statement
        from tests.test_openbank import synthetic_pdf
        pages=operational_statement(explained=True)
        pages[0]+="""\nMXN
Referencia de producto REF-BOVEDA-001
Producto Bóveda Metal
Capital inicial $100.00
Rendimiento bruto total $5.00
ISR retenido total $1.00
Capital final $104.00
05/01/2026 Capital aportado $100.00
15/01/2026 Capital retirado $100.00
31/01/2026 Rendimiento bruto $5.00
31/01/2026 ISR retenido $1.00
"""
        data=synthetic_pdf(pages)
        doc=upload(self.path,data)
        operational=self.book.preview(doc["id"],expected_revision=1)
        self.assertTrue(operational["can_confirm"],operational["issues"])
        self.book.confirm(doc["id"],revision=1,plan_hash=operational["plan_hash"])
        source=_source_lines(doc,data)
        def evidence(fragment,amount):
            for page_no,page in enumerate(source,1):
                for line_no,line in enumerate(page,1):
                    if fragment.casefold() in line.casefold():
                        return dict(amount=amount,quote=line.strip(),locator=f"pagina {page_no}, linea {line_no}")
            raise AssertionError("fixture de capital no contiene "+fragment)
        review=review_for(doc,data)|{"product_name":"Bóveda Metal"}
        review["opening"]=evidence("Capital inicial $100.00","100.00")
        review["closing"]=evidence("Capital final $104.00","104.00")
        review["rows"][0].update(evidence("05/01/2026 Capital aportado","100.00"))
        review["rows"][1].update(evidence("15/01/2026 Capital retirado","100.00"))
        abbreviated=self.book.preview(doc["id"],fondeadora_investment_review=review|{"account_reference":"REF-BOVEDA"})
        self.assertFalse(abbreviated["can_confirm"],abbreviated)
        vault=self.book.preview(doc["id"],fondeadora_investment_review=review)
        self.assertTrue(vault["can_confirm"],vault["issues"])
        self.book.confirm(doc["id"],revision=1,plan_hash=vault["plan_hash"],fondeadora_investment_review=review)

        saved=json.loads(self.book.db.execute("SELECT plan_json FROM book_batches WHERE document_id=?",(doc["id"],)).fetchone()[0])
        rows=saved["movements"]
        op_out=next(row["id"] for row in rows if row.get("lane")=="debit" and row["kind"]==Kind.WITHDRAWAL.value and row["amount"]=="100.00")
        op_in=next(row["id"] for row in rows if row.get("lane")=="debit" and row["kind"]==Kind.CONTRIBUTION.value and row["amount"]=="100.00")
        vault_in=next(row["id"] for row in rows if row.get("category")=="principal_in")
        vault_out=next(row["id"] for row in rows if row.get("category")=="principal_out")
        # Fixture adicional para la dirección entrante: una línea operativa clasificada como traspaso interno.
        op_in_document=self.book.store._current()[op_in][1].evidence.document_id
        (payload,)=self.book.db.execute("SELECT plan_json FROM book_batches WHERE document_id=?",(op_in_document,)).fetchone()
        batch=json.loads(payload)
        next(row for row in batch["movements"] if row["id"]==op_in).update(category="internal_transfer",description="Traspaso entre cuentas FONDEA")
        self.book.db.execute("UPDATE book_batches SET plan_json=? WHERE document_id=?",(json.dumps(batch,ensure_ascii=False),op_in_document))
        overview=self.book.transfer_overview()
        self.assertIn({"outgoing_id":op_out,"incoming_id":vault_in},overview["matches"])
        self.assertIn({"outgoing_id":vault_out,"incoming_id":op_in},overview["matches"])
        self.assertTrue(any(row["id"]==op_out for row in overview["outgoing"]))
        self.assertTrue(any(row["id"]==vault_in for row in overview["incoming"]))
        for out_id,in_id in ((op_out,vault_in),(vault_out,op_in)):
            self.assertFalse(self.book.transfer_plan(out_id,in_id,ownership_confirmed=False)["can_confirm"])
            plan=self.book.transfer_plan(out_id,in_id,ownership_confirmed=True)
            self.assertTrue(plan["can_confirm"],plan["issues"])
            linked=self.book.confirm_transfer(out_id,in_id,ownership_confirmed=True,plan_hash=plan["plan_hash"])
            self.assertEqual(linked["status"],"linked")
        ledger=self.book.store.load_ledger()
        linked_ids={op_out,op_in,vault_in,vault_out}
        linked=[movement for movement in ledger.movements if movement.id in linked_ids]
        self.assertEqual(len(linked),4)
        self.assertTrue(all(movement.origin==Origin.OWN_TRANSFER for movement in linked))
        self.assertEqual(ledger.external_contributions("MXN"),Decimal("0"))
        self.assertEqual(ledger.interest_received("MXN"),Decimal("5.00"))
        self.assertEqual(ledger.withholding_recorded("MXN"),Decimal("1.00"))
        self.assertEqual(len(self.book.transfer_overview()["links"]),2)
        final_plan=json.loads(self.book.db.execute("SELECT plan_json FROM book_batches WHERE document_id=?",(doc["id"],)).fetchone()[0])
        for component in final_plan["components"]:
            stored=dict(component["plan"]);component_hash=stored.pop("plan_hash")
            from finanzas.book import _hash
            self.assertEqual(_hash(stored),component_hash)
            self.assertEqual(component["plan_hash"],component_hash)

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
        audit=self.request('/api/documents/'+doc["id"]+'/confirmed')
        self.assertTrue(audit["audit_only"])
        self.assertFalse(audit["can_confirm"])
        self.assertEqual(audit["plan_hash"],result["plan_hash"])
        product=next(item for item in audit["vault_products"] if item["product_name"]=="Apartado a 30 dias")
        self.assertEqual(product["plan"]["plan_hash"],product["plan_hash"])
        self.assertTrue(product["plan"]["evidence_review"]["components"])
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
