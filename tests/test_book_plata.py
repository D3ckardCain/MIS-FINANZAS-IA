"""Integración financiera Plata con documentos exclusivamente ficticios."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from decimal import Decimal as D
from datetime import date

from finanzas.book import FinancialBook
from finanzas.intake import Inbox
from finanzas.ledger import Kind, Origin
from tests import test_intake
from tests.test_plata import B, C, HEADER, source, source_multiple_savings, row
from tests.test_openbank import synthetic_pdf


def content(pages=None, *, next_period=False, extra=''):
    pages=pages if pages is not None else [p.replace('01 may 2026','30 abr 2026') for p in source()]
    if next_period:
        pages=[p.replace('01 abr 2026 al 30 abr 2026','01 may 2026 al 31 may 2026')
            .replace('15 abr 2026','15 may 2026').replace('20 abr 2026','20 may 2026')
            .replace('30 abr 2026','31 may 2026').replace('$120.80','$141.60').replace('$100.00','$120.80') for p in pages]
    pages=list(pages);pages[-1]+='\n'+extra
    return synthetic_pdf([p.replace('−','-') for p in pages])


def pages_with_explicit_fees():
    pages=[page.replace('01 may 2026','30 abr 2026') for page in source()]
    pages[1]=(pages[1].replace('Comisiones $0.00','Comisiones −$1.00')
        .replace('IVA retenido $0.00','IVA retenido −$0.16')
        .replace('Saldo final $120.80','Saldo final $119.64'))
    detail=(row('20 abr 2026','20 abr 2026','Comisión por manejo','−$1.00')+'\n'
        +row('20 abr 2026','20 abr 2026','IVA','−$0.16')+'\n')
    anchor=row('20 abr 2026','20 abr 2026','Depósito desde','$10.00')+'\n'+' '*50+'cuenta propia\n'
    pages[2]=pages[2].replace(anchor,anchor+detail)
    return pages


def pages_with_ambiguous_transfer():
    pages=[page.replace('01 may 2026','30 abr 2026') for page in source()]
    line=row('20 abr 2026','20 abr 2026','Depósito desde','$10.00')+'\n'+' '*50+'cuenta propia\n'
    pages[2]=pages[2].replace(line,line+line)
    pages=[page.replace('$21.00','$31.00').replace('$120.80','$130.80') for page in pages]
    pages[1]=pages[1].replace('Otros cargos −$10.20\nDepósitos y rendimientos $31.00',
        'Otros cargos −$10.20\nDepósitos y rendimientos $41.00')
    return pages


class PlataBookTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'bandeja.sqlite3';self.doc=self.upload(content())
        self.book=FinancialBook(self.path);self.addCleanup(self.book.close)

    def upload(self,data):
        with Inbox(self.path) as inbox:return inbox.upload(data,'ejemplo-ficticio.pdf')

    def confirm(self,doc=None):
        doc=doc or self.doc;plan=self.book.preview(doc['id']);self.assertTrue(plan['can_confirm'],plan['issues'])
        return self.book.confirm(doc['id'],revision=plan['revision'],plan_hash=plan['plan_hash'])

    def test_multiple_savings_accounts_confirm_atomically_and_idempotently(self):
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source_multiple_savings()]
        doc=self.upload(content(pages))
        plan=self.book.preview(doc['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        periods=plan['periods']
        self.assertEqual(len(periods),3)
        investment_periods=[p for p in periods if p['lane']=='investments']
        self.assertEqual(len(investment_periods),2)
        self.assertEqual(len({p['account'] for p in investment_periods}),2)
        original=self.book.store.record_many
        def fail_after_write(movements):
            original(movements)
            raise RuntimeError('Fallo simulado al guardar varias cuentas')
        with patch.object(self.book.store,'record_many',side_effect=fail_after_write):
            with self.assertRaisesRegex(RuntimeError,'Fallo simulado'):
                self.book.confirm(doc['id'],revision=plan['revision'],plan_hash=plan['plan_hash'])
        self.assertEqual(self.book.summary()['movements'],0)
        self.assertEqual(self.book.store.load_ledger().movements,())
        result=self.book.confirm(doc['id'],revision=plan['revision'],plan_hash=plan['plan_hash'])
        self.assertEqual(len(result['periods']),3)
        accounts=self.book.summary()['accounts']
        self.assertEqual(len(accounts),3)
        self.assertEqual(sorted(a['portfolio'] for a in accounts),['Ahorro Flexible','Ahorro Flexible','Plata Cuenta'])
        self.assertEqual(len({a['account'] for a in accounts}),3)
        duplicate=self.book.confirm(doc['id'],revision=plan['revision'],plan_hash=plan['plan_hash'])
        self.assertTrue(duplicate['duplicate'])
        self.assertEqual(self.book.summary()['movements'],10)

    def test_ambiguous_rate_keeps_unknown_rate_but_allows_reconciled_import(self):
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source()]
        pages[1]=pages[1].replace(
            'Tasa bruta de interés 12%',
            'Tasa bruta de interés 12%\nTasa bruta de interés 11%',
            1,
        )
        doc=self.upload(content(pages));plan=self.book.preview(doc['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.assertNotIn('Tasa Plata ausente/ambigua',plan['issues'])
        self.assertTrue(any('Tasa Plata ausente/ambigua' in warning for warning in plan['warnings']))
        snapshot=next(item for item in plan['documentary_summaries'] if item['product']=='Ahorro Flexible')
        self.assertEqual(snapshot['closing_balance_reported'],'120.80')
        self.assertEqual(snapshot['gross_income_reported'],'2.00')
        self.assertIsNone(snapshot['annual_rate_reported'])
        self.assertTrue(snapshot['evidence_locator'].startswith('página '))
        result=self.book.confirm(doc['id'],revision=plan['revision'],plan_hash=plan['plan_hash'])
        self.assertEqual(len(result['movements']),7)
        self.assertEqual(self.book.summary()['movements'],7)

    def test_missing_gross_income_still_blocks_import(self):
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source()]
        pages[1]=pages[1].replace('Rendimientos $2.00\n','',1)
        doc=self.upload(content(pages));plan=self.book.preview(doc['id'])
        self.assertFalse(plan['can_confirm'])
        self.assertTrue(any('Rendimiento Plata ausente/ambiguo' in issue for issue in plan['issues']))
        self.assertEqual(self.book.summary()['movements'],0)

    def test_old_period_key_migrates_without_losing_records(self):
        db=self.book.db
        db.execute('DROP TABLE book_periods')
        db.execute('''CREATE TABLE book_periods (
            document_id TEXT NOT NULL REFERENCES documents(id), lane TEXT NOT NULL,
            account TEXT NOT NULL, unit TEXT NOT NULL, start TEXT NOT NULL, end TEXT NOT NULL,
            initial TEXT NOT NULL, final TEXT NOT NULL, PRIMARY KEY(document_id,lane)
        )''')
        document_id=self.book.store.register_document(content(),'plata',date(2026,4,1),date(2026,4,30))
        row=(document_id,'investments','plata:legacy','MXN','2026-04-01','2026-04-30','100.00','120.00')
        db.execute('INSERT INTO book_periods VALUES(?,?,?,?,?,?,?,?)',row)
        self.book._migrate_book_periods_key()
        self.assertEqual(db.execute('SELECT * FROM book_periods').fetchone(),row)
        primary_key=tuple(item[1] for item in sorted((item for item in db.execute('PRAGMA table_info(book_periods)').fetchall()
            if item[5]),key=lambda item:item[5]))
        self.assertEqual(primary_key,('document_id','lane','account'))
        db.execute('INSERT INTO book_periods VALUES(?,?,?,?,?,?,?,?)',
            (document_id,'investments','plata:new','MXN','2026-04-01','2026-04-30','50.00','60.00'))
        self.assertEqual(db.execute('SELECT COUNT(*) FROM book_periods WHERE document_id=? AND lane=?',
            (document_id,'investments')).fetchone()[0],2)

    def test_two_accounts_without_aggregate_or_opening_contribution(self):
        result=self.confirm();ledger=self.book.store.load_ledger()
        self.assertEqual(len(result['periods']),2);self.assertEqual(len(ledger.movements),7)
        self.assertEqual({p['lane'] for p in result['periods']},{'debit','investments'})
        self.assertEqual(len(self.book.summary()['accounts']),2)
        self.assertFalse(any(m.kind==Kind.OPENING for m in ledger.movements))
        self.assertEqual(sum(m.signed_amount for m in ledger.movements),D('20.80'))

    def test_cashback_and_internal_pair_remain_pending_until_manual_link(self):
        result=self.confirm();ledger=self.book.store.load_ledger()
        self.assertEqual(ledger.external_contributions('MXN'),D('10'))
        self.assertEqual(result['transfers'],[])
        self.assertEqual(len(result['transfer_candidates']),1)
        pending_ids={m['id'] for m in result['movements'] if m.get('category') in ('own_transfer_out','own_transfer_in')}
        pair=[m for m in ledger.movements if m.id in pending_ids and m.origin==Origin.UNKNOWN]
        self.assertEqual(len(pair),2);self.assertEqual(sum(m.signed_amount for m in pair),0)
        overview=self.book.transfer_overview()
        source=next(m for m in overview['outgoing'] if m['description']=='Transferencia entre cuentas propias')
        destination=next(m for m in overview['incoming'] if m['description']=='Depósito desde cuenta propia')
        prepared=self.book.transfer_plan(source['id'],destination['id'],ownership_confirmed=True)
        self.assertTrue(prepared['can_confirm'],prepared['issues'])
        self.book.confirm_transfer(source['id'],destination['id'],ownership_confirmed=True,plan_hash=prepared['plan_hash'])
        linked=self.book.store.load_ledger().movements
        linked_pair=[m for m in linked if m.origin==Origin.OWN_TRANSFER]
        self.assertEqual(len(linked_pair),2);self.assertEqual(sum(m.signed_amount for m in linked_pair),0)
        self.assertEqual(self.book.store.load_ledger().external_contributions('MXN'),D('10'))
        self.assertFalse(any(m.origin==Origin.REINVESTMENT for m in linked))

    def test_actual_retention_once_zero_debit_and_no_annex_fee(self):
        result=self.confirm();ledger=self.book.store.load_ledger()
        taxes=[m for m in ledger.movements if m.kind==Kind.WITHHOLDING]
        self.assertEqual(sorted(m.amount for m in taxes),[D('0'),D('.20')])
        self.assertEqual(sum(m.amount for m in ledger.movements if m.kind==Kind.INTEREST),D('2'))
        self.assertFalse(any(m.kind==Kind.FEE for m in ledger.movements))
        self.assertEqual(result['annex_pages'],[4])
        self.assertEqual(result['aggregate_isr_basis'],'arithmetic_included_in_other_charges')

    def test_explicit_commission_and_vat_rows_are_booked_once_and_match_totals(self):
        doc=self.upload(content(pages_with_explicit_fees()))
        plan=self.book.preview(doc['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        rows=[m for m in plan['movements'] if m.get('category') in ('commission','vat_paid')]
        self.assertEqual([(m['category'],m['amount']) for m in rows],[('commission','1.00'),('vat_paid','0.16')])
        original=self.book.store.record_many
        def fail_after_write(movements):original(movements);raise ValueError('Fallo simulado con comisiones')
        with patch.object(self.book.store,'record_many',side_effect=fail_after_write):
            with self.assertRaises(ValueError):self.book.confirm(doc['id'],revision=plan['revision'],plan_hash=plan['plan_hash'])
        self.assertEqual(self.book.summary()['movements'],0)
        self.assertEqual(self.book.store.load_ledger().movements,())
        result=self.book.confirm(doc['id'],revision=plan['revision'],plan_hash=plan['plan_hash'])
        ledger=self.book.store.load_ledger()
        self.assertEqual(sum(m.amount for m in ledger.movements if m.kind==Kind.FEE),D('1.00'))
        self.assertEqual(sum(m.amount for m in ledger.movements if m.kind==Kind.VAT_PAID),D('0.16'))
        self.assertEqual(ledger.external_contributions('MXN'),D('10'))
        self.assertEqual(D(plan['periods'][1]['initial'])+ledger.balances()[(plan['periods'][1]['account'],'MXN')],D('119.64'))
        duplicate=self.book.confirm(doc['id'],revision=plan['revision'],plan_hash=plan['plan_hash'])
        self.assertTrue(duplicate['duplicate'])
        self.assertEqual(sum(m.kind==Kind.FEE for m in self.book.store.load_ledger().movements),1)

    def test_nonzero_totals_need_unambiguous_exact_rows_and_aggregate_agreement(self):
        pages=pages_with_explicit_fees()
        marker=f'Movimientos de Ahorro Flexible CLABE: {B}\n{HEADER}\n'
        missing=pages.copy();missing[2]=missing[2].replace(
            row('20 abr 2026','20 abr 2026','Comisión por manejo','−$1.00')+'\n','')
        plan=self.book.preview(self.upload(content(missing))['id'])
        self.assertFalse(plan['can_confirm'])
        self.assertTrue(any('Comisiones Plata' in issue for issue in plan['issues']))
        duplicated=pages.copy();fee=row('20 abr 2026','20 abr 2026','Comisión por manejo','−$1.00')+'\n'
        duplicated[2]=duplicated[2].replace(marker,marker+fee)
        self.assertFalse(self.book.preview(self.upload(content(duplicated))['id'])['can_confirm'])
        combined=pages.copy();combined[2]=combined[2].replace('Comisión por manejo','Comisión e IVA por manejo')
        self.assertFalse(self.book.preview(self.upload(content(combined))['id'])['can_confirm'])
        administrative=pages.copy();administrative[2]=administrative[2].replace('Comisión por manejo','Comisión administrativa')
        self.assertTrue(self.book.preview(self.upload(content(administrative))['id'])['can_confirm'])
        false_vat=pages.copy();false_vat[2]=false_vat[2].replace(
            row('20 abr 2026','20 abr 2026','IVA','−$0.16'),
            row('20 abr 2026','20 abr 2026','Retiro de inversión privada','−$0.16'))
        self.assertFalse(self.book.preview(self.upload(content(false_vat))['id'])['can_confirm'])
        positive=pages.copy();positive[2]=positive[2].replace(
            row('20 abr 2026','20 abr 2026','Comisión por manejo','−$1.00'),
            row('20 abr 2026','20 abr 2026','Comisión por manejo','$1.00'))
        self.assertFalse(self.book.preview(self.upload(content(positive))['id'])['can_confirm'])
        aggregate_mismatch=pages.copy();aggregate_mismatch[1]=aggregate_mismatch[1].replace('Comisiones −$1.00','Comisiones $0.00',1)
        plan=self.book.preview(self.upload(content(aggregate_mismatch))['id'])
        self.assertFalse(plan['can_confirm'])
        self.assertTrue(any('Total Plata difiere de suma de productos: Comisiones' in issue for issue in plan['issues']))

    def test_cutoff_blocks_entire_batch_without_changing_dates(self):
        doc=self.upload(content(source()));plan=self.book.preview(doc['id'])
        self.assertFalse(plan['can_confirm'])
        outside=[m for m in plan['movements'] if m.get('outside_period')]
        self.assertEqual(len(outside),2)
        self.assertTrue(all(m['posting_date']=='2026-05-01' for m in outside))
        with self.assertRaises(ValueError):self.book.confirm(doc['id'],revision=1,plan_hash=plan['plan_hash'])
        self.assertEqual(self.book.summary()['movements'],0)

    def test_unknown_category_confirms_as_pending_origin_not_external_capital(self):
        pages=[page.replace('01 may 2026','30 abr 2026').replace('Pago por','Concepto nuevo') for page in source()]
        doc=self.upload(content(pages));plan=self.book.preview(doc['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        unknown=next(m for m in plan['movements'] if m.get('category')=='unmapped')
        self.assertEqual(unknown['origin'],Origin.UNKNOWN.value)
        self.assertTrue(any('origen desconocido' in warning for warning in plan['warnings']))
        result=self.book.confirm(doc['id'],revision=plan['revision'],plan_hash=plan['plan_hash'])
        ledger=self.book.store.load_ledger()
        self.assertIn(unknown['id'],ledger.pending_origins())
        self.assertEqual(ledger.external_contributions('MXN'),D('10'))
        self.assertEqual(self.book.summary()['movements'],7)

    def test_empty_product_section_confirms_only_from_explicit_zero_summary(self):
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source()]
        pages[0]=(pages[0].replace('Depósitos y rendimientos $10.00','Depósitos y rendimientos $0.00')
            .replace('Otros cargos −$10.00','Otros cargos $0.00'))
        pages[1]=(pages[1].replace('Otros cargos −$10.20','Otros cargos −$0.20')
            .replace('Depósitos y rendimientos $31.00','Depósitos y rendimientos $21.00'))
        start=pages[2].index('Movimientos de Plata Cuenta CLABE:')
        end=pages[2].index('Movimientos de Ahorro Flexible CLABE:')
        pages[2]=pages[2][:start]+pages[2][end:]
        transfer=row('20 abr 2026','20 abr 2026','Depósito desde','$10.00')+'\n'+' '*50+'cuenta propia\n'
        pages[2]=pages[2].replace(transfer,row('20 abr 2026','20 abr 2026','Pago por transferencia SPEI','$10.00')+'\n')
        doc=self.upload(content(pages));plan=self.book.preview(doc['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.assertTrue(any('todos los flujos en cero' in warning for warning in plan['warnings']))
        result=self.book.confirm(doc['id'],revision=plan['revision'],plan_hash=plan['plan_hash'])
        self.assertEqual(len(result['periods']),2)
        self.assertEqual(self.book.summary()['movements'],5)
        self.assertEqual(self.book.store.load_ledger().external_contributions('MXN'),D('0'))

    def test_operation_and_posting_preserved_effective_date_is_posting(self):
        pages=[p.replace('01 may 2026','30 abr 2026') for p in source()]
        pages[2]=pages[2].replace(f"{'20 abr 2026':<25}{'20 abr 2026':<25}",f"{'20 abr 2026':<25}{'21 abr 2026':<25}")
        doc=self.upload(content(pages));result=self.confirm(doc)
        moved=[m for m in result['movements'] if m.get('operation_date')=='2026-04-20']
        self.assertEqual(len(moved),3)
        self.assertTrue(all(m['posting_date']=='2026-04-21' and m['effective_date']=='2026-04-21' for m in moved))

    def test_preperiod_operation_with_inperiod_posting_is_imported_on_posting_date(self):
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source()]
        pages[2]=pages[2].replace('15 abr 2026','31 mar 2026',1)
        doc=self.upload(content(pages));result=self.confirm(doc)
        moved=next(m for m in result['movements'] if m.get('description','').startswith('Pago por'))
        self.assertEqual(moved['operation_date'],'2026-03-31')
        self.assertEqual(moved['posting_date'],'2026-04-15')
        self.assertEqual(moved['effective_date'],'2026-04-15')
        self.assertTrue(any('cargo dentro' in warning for warning in self.book.preview(doc['id'])['warnings']))

    def test_equal_spei_amounts_preserve_distinct_evidence(self):
        pages=[p.replace('01 may 2026','30 abr 2026') for p in source()]
        line=row('15 abr 2026','15 abr 2026','Pago por','$9.00')+'\n'+' '*50+'transferencia SPEI\n'
        pages[2]=pages[2].replace(line,line+line)
        pages=[p.replace('$21.00','$30.00').replace('$31.00','$40.00').replace('$120.80','$129.80') for p in pages]
        result=self.confirm(self.upload(content(pages)))
        matches=[m for m in result['movements'] if m.get('category')=='spei_in']
        self.assertEqual(len(matches),2);self.assertNotEqual(matches[0]['id'],matches[1]['id'])
        self.assertTrue(all(m['reference'] is None for m in matches))

    def test_ambiguous_transfer_imports_unlinked_and_remains_for_manual_review(self):
        plan=self.book.preview(self.upload(content(pages_with_ambiguous_transfer()))['id'])
        self.assertTrue(plan['can_confirm'],plan['issues']);self.assertEqual(plan['transfers'],[])
        pending=[m for m in plan['movements'] if m.get('category') in ('own_transfer_in','own_transfer_out')]
        self.assertEqual(len(pending),3)
        self.assertTrue(all(m['origin']==Origin.UNKNOWN.value for m in pending))
        self.assertTrue(any('sin vínculo' in warning for warning in plan['warnings']))
        self.book.confirm(plan['document_id'],revision=plan['revision'],plan_hash=plan['plan_hash'])
        review=self.book.transfer_overview()
        self.assertEqual(len(review['matches']),2)
        self.assertEqual(review['links'],[])

    def test_unique_transfer_pair_is_a_candidate_not_an_automatic_link(self):
        plan=self.book.preview(self.doc['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.assertEqual(plan['transfers'],[])
        self.assertEqual(len(plan['transfer_candidates']),1)
        self.assertEqual(plan['transfer_candidates'][0]['status'],'candidate_requires_review')
        self.assertTrue(all(m['origin']=='pendiente' for m in plan['movements']
            if m.get('category','').startswith('own_transfer')))

    def test_foreign_currency_unknown_concept_and_fee_block(self):
        for old,new in [('MXN','USD'),('Comisiones $0.00','Comisiones $1.00')]:
            pages=[p.replace(old,new).replace('01 may 2026','30 abr 2026') for p in source()]
            self.assertFalse(self.book.preview(self.upload(content(pages))['id'])['can_confirm'])
        pages=[p.replace('Pago por','Otro concepto').replace('01 may 2026','30 abr 2026') for p in source()]
        plan=self.book.preview(self.upload(content(pages))['id'])
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.assertTrue(any(m.get('category')=='unmapped' and m['origin']==Origin.UNKNOWN.value for m in plan['movements']))

    def test_zero_retention_keeps_explicit_evidence(self):
        pages=[p.replace('01 may 2026','30 abr 2026').replace('−$0.20','$0.00')
            .replace('−$10.20','−$10.00').replace('$120.80','$121.00') for p in source()]
        self.confirm(self.upload(content(pages)))
        taxes=[m for m in self.book.store.load_ledger().movements if m.kind==Kind.WITHHOLDING]
        self.assertEqual(len(taxes),2);self.assertTrue(all(m.amount==0 for m in taxes))

    def test_retry_reopen_overlap_and_out_of_order_months(self):
        self.confirm(self.upload(content(next_period=True)));self.confirm()
        self.assertTrue(self.book.confirm(self.doc['id'],revision=1,plan_hash='retry')['duplicate'])
        with FinancialBook(self.path) as other:self.assertEqual(other.summary()['documents'],2)
        plan=self.book.preview(self.upload(content(extra='Otra representacion'))['id'])
        self.assertFalse(plan['can_confirm']);self.assertTrue(any('superpuesto' in s for s in plan['issues']))

    def test_adjacent_balance_mismatch_blocks_both_product_batch(self):
        self.confirm()
        pages=[p.replace('01 abr 2026 al 30 abr 2026','01 may 2026 al 31 may 2026')
            .replace('15 abr 2026','15 may 2026').replace('20 abr 2026','20 may 2026') for p in source()]
        plan=self.book.preview(self.upload(content(pages))['id'])
        self.assertFalse(plan['can_confirm']);self.assertTrue(any('cierre anterior' in s for s in plan['issues']))

    def test_stale_review_and_rollback_leave_no_partial_financial_data(self):
        plan=self.book.preview(self.doc['id'])
        with Inbox(self.path) as inbox:inbox.review(self.doc['id'],expected_revision=1,decision='reviewed')
        with self.assertRaises(ValueError):self.book.confirm(self.doc['id'],revision=1,plan_hash=plan['plan_hash'])
        original=self.book.store.record_many
        def fail(rows):original(rows);raise ValueError('Fallo simulado')
        with patch.object(self.book.store,'record_many',side_effect=fail):
            with self.assertRaises(ValueError):self.confirm()
        self.assertEqual(self.book.summary()['documents'],0)
        self.assertEqual(self.book.store.load_ledger().movements,())
        self.assertEqual(self.book.store.review_history(self.doc['id']),())
        self.confirm()

    def test_six_institutions_without_account_collision(self):
        from tests.test_book import content as openbank
        from tests.test_book_mifel import content as mifel
        from tests.test_book_bancoppel import content as bancoppel
        from tests.test_book_didi import content as didi
        from tests.test_book_fondeadora import content as fondeadora
        self.confirm()
        for fixture in (openbank,mifel,bancoppel,didi,fondeadora):self.confirm(self.upload(fixture()))
        self.assertEqual(self.book.summary()['documents'],6)
        self.assertEqual(len(self.book.summary()['accounts']),8)


class PlataFinancialHttpTests(unittest.TestCase):
    setUp=test_intake.LocalHttpTests.setUp
    tearDown=test_intake.LocalHttpTests.tearDown
    request=test_intake.LocalHttpTests.request

    def test_ambiguous_rate_can_confirm_over_http_but_remains_unknown(self):
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source()]
        pages[1]=pages[1].replace('Tasa bruta de interés 12%',
            'Tasa bruta de interés 12%\nTasa bruta de interés 11%',1)
        doc=self.request('/api/upload',content(pages),raw=True)
        plan=self.request('/api/documents/'+doc['id']+'/plan')
        self.assertTrue(plan['can_confirm'],plan['issues'])
        snapshot=next(p for p in plan['documentary_summaries'] if p['product']=='Ahorro Flexible')
        self.assertIsNone(snapshot['annual_rate_reported'])
        self.assertTrue(any('Tasa Plata ausente/ambigua' in warning for warning in plan['warnings']))
        self.request('/api/documents/'+doc['id']+'/confirm',dict(revision=plan['revision'],plan_hash=plan['plan_hash']))
        self.assertEqual(self.request('/api/book')['documents'],1)

    def test_upload_prepare_confirm_http(self):
        doc=self.request('/api/upload',content(),raw=True)
        plan=self.request('/api/documents/'+doc['id']+'/plan');self.assertTrue(plan['can_confirm'],plan['issues'])
        self.request('/api/documents/'+doc['id']+'/confirm',dict(revision=1,plan_hash=plan['plan_hash']))
        summary=self.request('/api/book');self.assertEqual(summary['documents'],1)
        self.assertEqual(len(summary['accounts']),2)

    def test_explicit_commission_and_vat_are_reviewed_and_confirmed_over_http(self):
        doc=self.request('/api/upload',content(pages_with_explicit_fees()),raw=True)
        plan=self.request('/api/documents/'+doc['id']+'/plan')
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.assertEqual([(m['category'],m['amount']) for m in plan['movements'] if m.get('category') in ('commission','vat_paid')],
            [('commission','1.00'),('vat_paid','0.16')])
        self.request('/api/documents/'+doc['id']+'/confirm',dict(revision=plan['revision'],plan_hash=plan['plan_hash']))
        summary=self.request('/api/book');self.assertEqual(summary['documents'],1)
        self.assertEqual(summary['movements'],9)
        savings=next(account for account in summary['accounts'] if account['closing']=='119.64')
        self.assertEqual(savings['charges_fees_and_vat'],'1.16')

    def test_ambiguous_internal_legs_remain_selectable_after_http_import(self):
        doc=self.request('/api/upload',content(pages_with_ambiguous_transfer()),raw=True)
        plan=self.request('/api/documents/'+doc['id']+'/plan')
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.assertEqual(plan['transfers'],[])
        self.request('/api/documents/'+doc['id']+'/confirm',dict(revision=plan['revision'],plan_hash=plan['plan_hash']))
        review=self.request('/api/book/transfers')
        self.assertEqual(len(review['matches']),2)
        self.assertEqual(review['links'],[])
        summary=self.request('/api/book')
        self.assertEqual(summary['documents'],1)
        self.assertEqual(sum(a['pending_origins'] for a in summary['accounts']),4)


if __name__=='__main__':unittest.main()
