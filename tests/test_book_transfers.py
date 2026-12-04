"""Traspasos propios ficticios, revisión vinculada y dos correcciones atómicas."""
from dataclasses import replace
from datetime import date
from decimal import Decimal as D
from pathlib import Path
import tempfile
import unittest
import json
from unittest.mock import patch

from finanzas.book import FinancialBook
from finanzas.book_transfers import eligible,_eligible_fondeadora_internal_pair
from finanzas.intake import Inbox,plain
from finanzas.ledger import Evidence,Kind,Origin
from tests.test_book_bancoppel import content as bancoppel
from tests.test_book_mifel import content as mifel_content
from tests.test_fondeadora import statement as fondeadora_statement
from tests.test_funds_equities import fund_pages
from tests.test_book_fintual import content as fintual_content
from tests.test_kapital import current as kapital_current
from tests.test_openbank import page,table_row,synthetic_pdf
from tests import test_intake


def destination(*,account='0001234567',amount='20.00'):
    cash_initial=D('210')-D(amount)
    pages=[page('Cuenta Débito Open Light',[
        table_row('05/01/26','Transferencia SPEI recibida','$ '+amount,'','$ 210.00'),
        table_row('05/01/26','Retiro a Apartado Open','','$ 200.00','$ 10.00')],initial=str(cash_initial),deposits=amount,other='200.00',final='10.00'),
        page('Apartado Open',[table_row('05/01/26','Abono desde Cuenta Débito Open Light','$ 200.00','','$ 300.00')],initial='100.00',deposits='200.00',final='300.00')]
    pages[0]='Emitido por Openbank Mexico\nNúmero de cuenta '+account+'\n'+pages[0]
    return synthetic_pdf(pages)


class TransferBookTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'bandeja.sqlite3';self.book=FinancialBook(self.path);self.addCleanup(self.book.close)
        self.source=self.import_(bancoppel());self.target=self.import_(destination())
        data=self.book.transfer_overview();self.pair=data['matches'][0]
        self.out=self.pair['outgoing_id'];self.inc=self.pair['incoming_id']

    def import_(self,data):
        with Inbox(self.path) as inbox:doc=inbox.upload(data,'ficticio.pdf')
        plan=self.book.preview(doc['id']);self.assertTrue(plan['can_confirm'],plan['issues'])
        return self.book.confirm(doc['id'],revision=plan['revision'],plan_hash=plan['plan_hash'])

    def confirm(self):
        plan=self.book.transfer_plan(self.out,self.inc,ownership_confirmed=True)
        self.assertTrue(plan['can_confirm'],plan['issues'])
        return self.book.confirm_transfer(self.out,self.inc,ownership_confirmed=True,plan_hash=plan['plan_hash'])

    def test_candidates_are_not_automatically_classified_or_linked(self):
        data=self.book.transfer_overview();self.assertEqual(len(data['matches']),1);self.assertEqual(data['links'],[])
        self.assertTrue(all(m.origin==Origin.UNKNOWN for m in self.book.store.load_ledger().movements if m.id in (self.out,self.inc)))
        source=next(row for row in data['outgoing'] if row['id']==self.out)
        self.assertEqual(source['institution'],'bancoppel');self.assertEqual(source['reference'],'BC-20251220-0001')
        self.assertIsNone(next(row for row in data['incoming'] if row['id']==self.inc)['reference'])
        for flag in (False,None,'true',1):
            self.assertFalse(self.book.transfer_plan(self.out,self.inc,ownership_confirmed=flag)['can_confirm'])

    def test_internal_fondeadora_exception_preserves_existing_eligibility_guards(self):
        out=replace(self.book.store._current()[self.out][1],account='fondeadora:operativa')
        inc=replace(self.book.store._current()[self.inc][1],account='fondeadora:boveda')
        out_record=plain(out)|dict(category='internal_transfer',description='Traspaso entre cuentas')
        in_record=plain(inc)|dict(category='principal_in',description='Capital aportado')
        self.assertTrue(_eligible_fondeadora_internal_pair(out,out_record,inc,in_record))
        linked=replace(out,origin=Origin.OWN_TRANSFER,transfer_id='vinculo-previo')
        self.assertFalse(_eligible_fondeadora_internal_pair(linked,out_record,inc,in_record))
        wrong_evidence=inc_record|dict(evidence=plain(inc.evidence)|dict(locator='otra línea'))
        self.assertFalse(_eligible_fondeadora_internal_pair(out,out_record,inc,wrong_evidence))


    def test_selected_bancoppel_reference_and_both_evidence_are_bound_to_plan(self):
        plan=self.book.transfer_plan(self.out,self.inc,ownership_confirmed=True)
        self.assertTrue(plan['can_confirm'])
        self.assertEqual(plan['outgoing_source']['reference'],'BC-20251220-0001')
        self.assertIsNone(plan['incoming_source']['reference'])
        self.assertEqual(plan['outgoing_source']['evidence'],plan['outgoing']['evidence'])
        self.assertEqual(plan['incoming_source']['evidence'],plan['incoming']['evidence'])
        self.confirm()
        link=self.book.transfer_overview()['links'][0]
        self.assertEqual(link['outgoing_source']['reference'],'BC-20251220-0001')

    def test_changed_bancoppel_reference_invalidates_prepared_transfer_plan(self):
        plan=self.book.transfer_plan(self.out,self.inc,ownership_confirmed=True)
        document_id=self.book.store._current()[self.out][1].evidence.document_id
        (payload,)=self.book.db.execute('SELECT plan_json FROM book_batches WHERE document_id=?',(document_id,)).fetchone()
        batch=json.loads(payload)
        next(row for row in batch['movements'] if row['id']==self.out)['reference']='BC-20251220-OTHER'
        self.book.db.execute('UPDATE book_batches SET plan_json=? WHERE document_id=?',(json.dumps(batch),document_id))
        changed=self.book.transfer_plan(self.out,self.inc,ownership_confirmed=True)
        self.assertNotEqual(plan['plan_hash'],changed['plan_hash'])
        with self.assertRaises(ValueError):
            self.book.confirm_transfer(self.out,self.inc,ownership_confirmed=True,plan_hash=plan['plan_hash'])
        self.assertEqual(self.book.transfer_overview()['links'],[])

    def test_link_preserves_both_cash_legs_dates_balances_and_frozen_batches(self):
        before={m.id:m for m in self.book.store.load_ledger().movements};frozen=self.book.preview(self.source['document_id'])
        result=self.confirm();after={m.id:m for m in self.book.store.load_ledger().movements}
        self.assertEqual(result['status'],'linked');self.assertEqual(len(before),len(after))
        for identifier in (self.out,self.inc):
            self.assertEqual(replace(after[identifier],origin=before[identifier].origin,transfer_id=None),before[identifier])
            self.assertEqual(after[identifier].origin,Origin.OWN_TRANSFER)
            self.assertEqual(len(self.book.store.history(identifier)),2)
        self.assertEqual(after[self.out].effective_date,date(2025,12,20));self.assertEqual(after[self.inc].effective_date,date(2026,1,5))
        self.assertEqual(self.book.preview(self.source['document_id']),frozen)
        self.assertEqual(sum(after[i].signed_amount for i in (self.out,self.inc)),0)
        self.assertEqual(self.book.store.load_ledger().external_contributions('MXN'),0)
        self.assertTrue(all(r['reconciled'] for a in self.book.evolution()['accounts'] for r in a['history']))
        self.assertEqual(sum(len(r['reviewed_origin_ids']) for a in self.book.evolution()['accounts'] for r in a['history']),2)
        self.assertEqual(self.book.transfer_overview()['matches'],[])

    def test_same_account_wrong_direction_and_amount_do_not_match(self):
        self.assertFalse(self.book.transfer_plan(self.inc,self.out,ownership_confirmed=True)['can_confirm'])
        self.assertFalse(self.book.transfer_plan(self.inc,self.inc,ownership_confirmed=True)['can_confirm'])
        plan=self.import_(destination(account='0007654321',amount='21.00'))
        incoming=next(m['id'] for m in plan['movements'] if m['kind']==Kind.CONTRIBUTION and m['origin']==Origin.UNKNOWN)
        self.assertFalse(self.book.transfer_plan(self.out,incoming,ownership_confirmed=True)['can_confirm'])
        with self.assertRaises(ValueError):self.book.transfer_plan('ausente',self.inc,ownership_confirmed=True)

    def test_different_currency_and_economic_principal_are_not_candidates(self):
        m=next(m for m in self.book.store.load_ledger().movements if m.id==self.inc)
        for row in ({'category':'purchase'},{'category':'repayment','component':'principal'},{'description':'Compra de valores SPEI'}):
            self.assertFalse(eligible(m,plain(m)|row))
        self.assertFalse(eligible(replace(m,origin=Origin.CASHBACK),plain(m)|dict(category='transfer')))
        self.assertFalse(eligible(replace(m,evidence=Evidence('otro-documento','otra fila')),plain(m)|dict(category='transfer')))
        # Otra unidad en un registro de cuenta distinto nunca aparece como pareja MXN.
        revised=replace(m,account='ficticio-usd',unit='USD')
        self.book.store.record_many([revised],corrections={m.id:(1,'Corrección ficticia de unidad y cuenta')})
        self.assertFalse(self.book.transfer_plan(self.out,self.inc,ownership_confirmed=True)['can_confirm'])

    def test_two_equal_incoming_rows_require_selection_not_arbitrary_pairing(self):
        second=self.import_(destination(account='0007654321'));data=self.book.transfer_overview()
        self.assertEqual(len(data['matches']),2);self.assertEqual(data['links'],[])
        self.confirm();remaining=self.book.transfer_overview()['incoming'];self.assertEqual(len(remaining),1)
        self.assertNotEqual(remaining[0]['id'],self.inc)
        self.assertFalse(self.book.transfer_plan(self.out,remaining[0]['id'],ownership_confirmed=True)['can_confirm'])

    def test_plan_hash_and_intervening_book_change_invalidate_confirmation(self):
        p=self.book.transfer_plan(self.out,self.inc,ownership_confirmed=True)
        with self.assertRaises(ValueError):self.book.confirm_transfer(self.out,self.inc,ownership_confirmed=True,plan_hash='incorrecto')
        self.import_(destination(account='0007654321'))
        with self.assertRaises(ValueError):self.book.confirm_transfer(self.out,self.inc,ownership_confirmed=True,plan_hash=p['plan_hash'])
        self.assertEqual(self.book.transfer_overview()['links'],[])

    def test_fail_after_corrections_rolls_back_both_versions_and_link(self):
        before=self.book.store._current();original=self.book.store.record_many
        def fail(*args,**kwargs):original(*args,**kwargs);raise ValueError('Fallo ficticio')
        with patch.object(self.book.store,'record_many',side_effect=fail):
            with self.assertRaises(ValueError):self.confirm()
        self.assertEqual(self.book.store._current(),before);self.assertEqual(self.book.transfer_overview()['links'],[])
        self.confirm()

    def test_retry_and_reopen_preserve_one_link_and_no_new_movements(self):
        p=self.confirm();count=len(self.book.store.load_ledger().movements)
        again=self.book.confirm_transfer(self.out,self.inc,ownership_confirmed=True,plan_hash='retry')
        self.assertTrue(again['duplicate']);self.assertEqual(len(self.book.transfer_overview()['links']),1)
        self.assertEqual(len(self.book.store.load_ledger().movements),count)
        with FinancialBook(self.path) as other:
            link=other.transfer_overview()['links'][0]
            self.assertEqual(link['transfer_id'],p['transfer_id'])
            self.assertEqual(link['outgoing_source']['reference'],'BC-20251220-0001')
            self.assertEqual(link['outgoing_source']['evidence']['document_id'],self.source['document_id'])

    def test_unregistered_origin_change_is_not_exempted_from_evolution_review(self):
        before=self.book.store._current();link='pareja-ficticia-sin-acta'
        rows=[replace(before[i][1],origin=Origin.OWN_TRANSFER,transfer_id=link) for i in (self.out,self.inc)]
        self.book.store.record_many(rows,corrections={i:(1,'Cambio ficticio externo al flujo') for i in (self.out,self.inc)})
        self.assertEqual(sum(len(r['changed_movement_ids']) for a in self.book.evolution()['accounts'] for r in a['history']),2)

    def test_financial_revision_after_link_requires_new_review_not_silent_retry(self):
        self.confirm();version,m=self.book.store._current()[self.inc]
        self.book.store.record_many([replace(m,effective_date=date(2026,1,6))],corrections={m.id:(version,'Cambio ficticio de fecha')})
        self.assertEqual(self.book.transfer_overview()['links'][0]['status'],'needs_review')
        self.assertFalse(self.book.transfer_plan(self.out,self.inc,ownership_confirmed=True)['can_confirm'])
        self.assertTrue(any(r['changed_movement_ids'] for a in self.book.evolution()['accounts'] for r in a['history']))


    def test_kapital_spei_requires_manual_review_and_links_to_openbank(self):
        from tests.test_openbank import synthetic_pdf
        pages=kapital_current(1)
        first=pages[0]
        header=next(line for line in first.splitlines() if "DÍA" in line and "FOLIO" in line and "DEPÓSITOS" in line)
        tail_marker="\nTotal\nINVERSIÓN A PLAZO\n"
        prefix,rest=first.split(header+"\n",1)
        _,tail=rest.split(tail_marker,1)
        def cashrow(day,reference,description,*,credit="",debit="",balance):
            return (f"{day}  {reference}  {description}".ljust(116)+credit.rjust(18)+debit.rjust(20)+balance.rjust(20))
        rows=[
            cashrow(5,"880001","ENVIO SPEI",debit="20.00",balance="80.00"),
            cashrow(31,"100002","COMISIÓN POR TIMBRADO FISCAL",debit="0.01",balance="79.99"),
            cashrow(31,"100002","DESCUENTO POR TIMBRADO FISCAL",credit="0.01",balance="80.00"),
        ]
        first=prefix+header+"\n"+"\n".join(rows)+tail_marker+tail
        first=first.replace("Saldo Inicial 0.00 MN","Saldo Inicial 100.00 MN").replace("- Retiros 0.01 MN","- Retiros 20.01 MN").replace("Saldo Final 0.00","Saldo Final 80.00")
        source=self.import_(synthetic_pdf([first,*pages[1:]]))
        data=self.book.transfer_overview()
        out=next(row for row in data["outgoing"] if row["institution"]=="kapital")
        self.assertEqual(out["reference"],"880001")
        self.assertEqual(out["origin"],Origin.UNKNOWN)
        pair=next(match for match in data["matches"] if match["outgoing_id"]==out["id"])
        self.assertEqual(len(data["matches"]),2)  # Dos retiros posibles: ninguno se elige automáticamente.
        self.assertEqual(data["links"],[])
        inc=next(row for row in data["incoming"] if row["id"]==pair["incoming_id"])
        self.assertEqual(inc["institution"],"openbank")
        plan=self.book.transfer_plan(out["id"],inc["id"],ownership_confirmed=True)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.assertEqual(plan["outgoing_source"]["reference"],"880001")
        self.assertEqual(plan["outgoing_source"]["evidence"],plan["outgoing"]["evidence"])
        result=self.book.confirm_transfer(out["id"],inc["id"],ownership_confirmed=True,plan_hash=plan["plan_hash"])
        self.assertEqual(result["status"],"linked")
        legs={m.id:m for m in self.book.store.load_ledger().movements}
        self.assertEqual(legs[out["id"]].origin,Origin.OWN_TRANSFER)
        self.assertEqual(legs[inc["id"]].origin,Origin.OWN_TRANSFER)
        self.assertEqual(legs[out["id"]].effective_date,legs[inc["id"]].effective_date)
        self.assertEqual(legs[out["id"]].signed_amount+legs[inc["id"]].signed_amount,0)
        self.assertEqual(self.book.store.load_ledger().external_contributions("MXN"),0)
        self.assertEqual(len(self.book.transfer_overview()["links"]),1)


    def test_fintual_withdrawal_requires_manual_review_before_link_to_openbank(self):
        pages=fund_pages()
        pages[1]=pages[1].replace("$0,00  $10.00","$9.00  $10.00")
        original="Fondo: FONDO-FICTICIO\n03/ene/2026  Compra  Precio: $9.00  $9.00  $0.00  $0.00"
        revised="03/ene/2026  Te depositamos  $9.00  $0.00  $0.00"
        self.assertIn(original,pages[1])
        pages[1]=pages[1].replace(original,revised)
        source=self.import_(fintual_content(pages))
        self.import_(destination(account="0001234568",amount="9.00"))
        data=self.book.transfer_overview()
        out=next(row for row in data["outgoing"] if row["institution"]=="fintual")
        self.assertEqual(out["kind"],Kind.WITHDRAWAL.value)
        self.assertEqual(out["description"],"Te depositamos")
        self.assertEqual(out["origin"],Origin.UNKNOWN)
        pair=next(match for match in data["matches"] if match["outgoing_id"]==out["id"])
        self.assertEqual(data["links"],[])
        inc=next(row for row in data["incoming"] if row["id"]==pair["incoming_id"])
        self.assertEqual(inc["institution"],"openbank")
        self.assertEqual(inc["amount"],"9.00")
        plan=self.book.transfer_plan(out["id"],inc["id"],ownership_confirmed=True)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.assertEqual(plan["outgoing_source"]["category"],"withdrawal")
        self.assertEqual(plan["outgoing_source"]["evidence"],plan["outgoing"]["evidence"])
        self.assertEqual(plan["incoming_source"]["evidence"],plan["incoming"]["evidence"])
        result=self.book.confirm_transfer(out["id"],inc["id"],ownership_confirmed=True,plan_hash=plan["plan_hash"])
        self.assertEqual(result["status"],"linked")
        legs={m.id:m for m in self.book.store.load_ledger().movements}
        self.assertEqual(legs[out["id"]].origin,Origin.OWN_TRANSFER)
        self.assertEqual(legs[inc["id"]].origin,Origin.OWN_TRANSFER)
        self.assertEqual(legs[out["id"]].amount,legs[inc["id"]].amount)
        self.assertNotEqual(legs[out["id"]].effective_date,legs[inc["id"]].effective_date)
        self.assertEqual(self.book.store.load_ledger().external_contributions("MXN"),0)
        self.assertEqual(len(self.book.transfer_overview()["links"]),1)


    def test_mifel_spei_requires_manual_review_before_link_to_openbank(self):
        source=self.import_(mifel_content(transfers=True))
        self.import_(destination(account="0007654321",amount="50.00"))
        data=self.book.transfer_overview()
        out=next(row for row in data["outgoing"] if row["institution"]=="mifel" and row["amount"]=="50.00")
        self.assertEqual(out["origin"],Origin.UNKNOWN)
        self.assertEqual(out["description"],"TRANSFERENCIA SPEI ENVIADA")
        pair=next(match for match in data["matches"] if match["outgoing_id"]==out["id"])
        self.assertEqual(data["links"],[])
        inc=next(row for row in data["incoming"] if row["id"]==pair["incoming_id"])
        self.assertEqual(inc["institution"],"openbank")
        self.assertEqual(inc["amount"],"50.00")
        plan=self.book.transfer_plan(out["id"],inc["id"],ownership_confirmed=True)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.assertEqual(plan["outgoing_source"]["reference"],out["reference"])
        self.assertEqual(plan["outgoing_source"]["evidence"],plan["outgoing"]["evidence"])
        self.assertEqual(plan["incoming_source"]["evidence"],plan["incoming"]["evidence"])
        result=self.book.confirm_transfer(out["id"],inc["id"],ownership_confirmed=True,plan_hash=plan["plan_hash"])
        self.assertEqual(result["status"],"linked")
        legs={m.id:m for m in self.book.store.load_ledger().movements}
        self.assertEqual(legs[out["id"]].origin,Origin.OWN_TRANSFER)
        self.assertEqual(legs[inc["id"]].origin,Origin.OWN_TRANSFER)
        self.assertEqual(legs[out["id"]].amount,legs[inc["id"]].amount)
        self.assertEqual(self.book.store.load_ledger().external_contributions("MXN"),0)
        self.assertEqual(len(self.book.transfer_overview()["links"]),1)


    def test_fondeadora_spei_requires_manual_review_before_link_to_openbank(self):
        pages=fondeadora_statement(explained=True)
        pages[0]+="\nMXN\n"
        pages[1]=pages[1].replace("Traspaso entre cuentas FONDEA","Transferencia SPEI enviada")
        source=self.import_(synthetic_pdf(pages))
        self.import_(destination(account="0007654321",amount="100.00"))
        data=self.book.transfer_overview()
        out=next(row for row in data["outgoing"] if row["institution"]=="fondeadora")
        self.assertEqual(out["category"],"transfer_unmatched")
        self.assertEqual(out["description"],"Transferencia SPEI enviada")
        self.assertEqual(out["origin"],Origin.UNKNOWN)
        pair=next(match for match in data["matches"] if match["outgoing_id"]==out["id"])
        self.assertEqual(data["links"],[])
        inc=next(row for row in data["incoming"] if row["id"]==pair["incoming_id"])
        self.assertEqual(inc["institution"],"openbank")
        self.assertEqual(inc["amount"],"100.00")
        plan=self.book.transfer_plan(out["id"],inc["id"],ownership_confirmed=True)
        self.assertTrue(plan["can_confirm"],plan["issues"])
        self.assertEqual(plan["outgoing_source"]["category"],"transfer_unmatched")
        self.assertEqual(plan["outgoing_source"]["evidence"],plan["outgoing"]["evidence"])
        self.assertEqual(plan["incoming_source"]["evidence"],plan["incoming"]["evidence"])
        result=self.book.confirm_transfer(out["id"],inc["id"],ownership_confirmed=True,plan_hash=plan["plan_hash"])
        self.assertEqual(result["status"],"linked")
        legs={m.id:m for m in self.book.store.load_ledger().movements}
        self.assertEqual(legs[out["id"]].origin,Origin.OWN_TRANSFER)
        self.assertEqual(legs[inc["id"]].origin,Origin.OWN_TRANSFER)
        self.assertEqual(legs[out["id"]].amount,legs[inc["id"]].amount)
        self.assertEqual(self.book.store.load_ledger().external_contributions("MXN"),0)
        self.assertEqual(len(self.book.transfer_overview()["links"]),1)


    def test_fondeadora_apartado_transfer_evidence_cannot_be_linked_as_external_leg(self):
        pages=fondeadora_statement(explained=True)
        pages[0]+="\nMXN\n"
        source=self.import_(synthetic_pdf(pages))
        self.import_(destination(account="0007654321",amount="100.00"))
        confirmed=self.book.confirmed_plan(source["document_id"])
        self.assertEqual(len(confirmed["investment_transfer_evidence"]),1)
        internal=next(m for m in confirmed["movements"] if m["category"]=="internal_transfer")
        data=self.book.transfer_overview()
        self.assertFalse(any(row["id"]==internal["id"] for row in data["outgoing"]))
        inc=next(row for row in data["incoming"] if row["institution"]=="openbank" and row["amount"]=="100.00")
        rejected=self.book.transfer_plan(internal["id"],inc["id"],ownership_confirmed=True)
        self.assertFalse(rejected["can_confirm"])
        self.assertTrue(any("no elegible" in issue for issue in rejected["issues"]),rejected["issues"])
        self.assertEqual(self.book.transfer_overview()["links"],[])


class TransferHttpTests(unittest.TestCase):
    setUp=test_intake.LocalHttpTests.setUp
    tearDown=test_intake.LocalHttpTests.tearDown
    request=test_intake.LocalHttpTests.request

    def test_http_candidates_review_confirm_and_retry(self):
        for content in (bancoppel(),destination()):
            doc=self.request('/api/upload',content,raw=True);p=self.request('/api/documents/'+doc['id']+'/plan')
            self.request('/api/documents/'+doc['id']+'/confirm',dict(revision=1,plan_hash=p['plan_hash']))
        data=self.request('/api/book/transfers');payload=data['matches'][0]|dict(ownership_confirmed=True)
        p=self.request('/api/book/transfers/plan',payload);self.assertTrue(p['can_confirm'])
        result=self.request('/api/book/transfers/confirm',payload|dict(plan_hash=p['plan_hash']));self.assertEqual(result['status'],'linked')
        self.assertTrue(self.request('/api/book/transfers/confirm',payload|dict(plan_hash=p['plan_hash']))['duplicate'])
        self.assertTrue(all(r['reconciled'] for a in self.request('/api/book/evolution')['accounts'] for r in a['history']))


if __name__=='__main__':unittest.main()
