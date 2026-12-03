"""Registro cripto ficticio: identidades, activos, comisiones y observaciones."""
from pathlib import Path
import json
import copy
from decimal import Decimal
import tempfile
import unittest
from urllib.error import HTTPError
from unittest.mock import patch

from finanzas.crypto_book import CryptoBook
from finanzas.book import FinancialBook
from finanzas.intake import Inbox
from tests.test_crypto_images import spot
from tests.test_images import picture,evidence,FixedEngine
from tests import test_intake


def capture(platform='BingX',extra=''):
    lines=spot(platform)+([extra] if extra else [])
    return picture(lines),FixedEngine(evidence(lines))


def review(**changes):
    data=dict(account='Cuenta principal',kind='spot_buy',occurred_at='2026-01-05T12:00:00+00:00',status='executed',verified=True,
        order_id='Order-AbC-001',trade_id='Fill-XyZ-001',base_asset='BTC',quote_asset='USDT',quantity='0.0025',quote_amount='75.00',fee_amount='0.03',fee_asset='USDT')
    data.update(changes);return data


def yield_review():
    return dict(account='Cuenta principal',kind='yield',occurred_at='2026-01-06T12:00:00Z',status='paid',verified=True,
        transaction_id='pago-FICTICIO-001',asset='USDT',amount='0.25',fee_amount='0',fee_asset='USDT')


def derivative_review():
    return dict(account='Cuenta principal',kind='derivative',occurred_at='2026-01-06T12:00:00Z',status='executed',verified=True,
        order_id='orden-FICTICIA',trade_id='ejecucion-FICTICIA',pair='BTC/USDT',contracts='2',contracts_unit='CONTRACTS',
        settlement_asset='USDT',realized_pnl='-3',unrealized_pnl='8',funding='-0.02',fee_amount='0.01',fee_asset='USDT')


def bot_review():
    return dict(account='Cuenta principal',kind='bot_summary',occurred_at='2026-01-06T12:00:00Z',status='snapshot',verified=True,
        bot_id='bot-FICTICIO',profit_amount='5',asset='USDT')

def transfer_review(kind,account,event,**changes):
    data=dict(account=account,kind=kind,occurred_at='2026-01-06T12:00:00Z',status='completed',verified=True,
        transaction_id='evento-plataforma-'+event,event_id=event,txid='a'*64,network='ethereum',asset='USDT',
        principal_amount='10',amount_basis='net',fee_treatment='separate',fee_amount=None,fee_asset=None,amount_sent=None,amount_received=None,fee_payer='recipient' if kind=='deposit' else 'sender',fee_account=None,fee_reference=None,transfer_reference=None)
    data.update(changes);return data


class CryptoBookTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.path=Path(self.tmp.name)/'bandeja.sqlite3'
        self.doc=self.upload();self.book=CryptoBook(self.path);self.addCleanup(self.book.close)

    def upload(self,platform='BingX',extra=''):
        raw,engine=capture(platform,extra)
        with Inbox(self.path) as inbox:return inbox.upload(raw,'captura-FICTICIA.png',engine=engine)

    def confirm(self,doc=None,r=None):
        doc=doc or self.doc;r=r or review();p=self.book.preview(doc['id'],review=r,revision=doc['revision'])
        self.assertTrue(p['can_confirm'],p['issues'])
        return self.book.confirm(doc['id'],revision=doc['revision'],review=r,plan_hash=p['plan_hash'])

    def transfer_leg(self,kind,account,event,amount,*,network='ethereum',asset='USDT',basis='net',txid_char='a',fee='0.01',txid=None,reference=None,**extra):
        doc=self.upload(extra='Pata ficticia '+event)
        row=transfer_review(kind,account,event,principal_amount=amount,network=network,asset=asset,amount_basis=basis,
            txid=txid if txid is not None else (txid_char*64 if txid_char else None),fee_amount=fee,fee_asset=asset,transfer_reference=reference,**(dict(fee_payer='recipient' if kind=='deposit' else 'sender')|extra))
        self.confirm(doc,row)
        return next(op['id'] for op in self.book.summary()['operations'] if op.get('event_id')==event)

    def test_ocr_is_candidate_only_and_review_required(self):
        p=self.book.preview(self.doc['id']);self.assertFalse(p['can_confirm']);self.assertTrue(p['candidates'])
        self.assertEqual(self.book.summary()['operations'],[])
        p=self.book.preview(self.doc['id'],review=review(verified=False));self.assertFalse(p['can_confirm'])

    def test_buy_records_native_flows_and_fee_without_bank_balance_or_mexican_income(self):
        result=self.confirm();s=self.book.summary()
        self.assertEqual(len(s['operations']),1);self.assertEqual(s['documents'],1)
        changes={r['asset']:r['recorded_change'] for r in s['asset_changes']};self.assertEqual(changes,dict(BTC='0.0025',USDT='-75.03'))
        self.assertEqual(result['operation']['account'],'cuenta principal')
        with FinancialBook(self.path) as bank:self.assertEqual(bank.summary()['documents'],0)
        self.assertNotIn('balance',s);self.assertNotIn('realized_gain',s)

    def test_sell_and_fee_in_third_asset_do_not_convert_or_merge_units(self):
        self.confirm(r=review(kind='spot_sell',fee_amount='0.1',fee_asset='BNB'))
        changes={r['asset']:r['recorded_change'] for r in self.book.summary()['asset_changes']}
        self.assertEqual(changes,dict(BTC='-0.0025',USDT='75',BNB='-0.1'))

    def test_fee_missing_is_unknown_and_explicit_zero_is_distinct(self):
        self.confirm(r=review(fee_amount=None,fee_asset=None));s=self.book.summary()
        self.assertEqual(s['unknown_fee_operations'],1);self.assertIsNone(s['operations'][0]['fee_amount'])
        other=self.upload(extra='segunda ejecución');self.confirm(other,review(trade_id='Fill-002',fee_amount='0.00',fee_asset='BTC'))
        self.assertEqual(self.book.summary()['unknown_fee_operations'],1)
        self.assertEqual(next(o['fee_amount'] for o in self.book.summary()['operations'] if o['trade_id']=='Fill-002'),'0')

    def test_same_fill_two_images_add_evidence_not_another_operation(self):
        first=self.confirm();crop=self.upload(extra='Variante ficticia recortada')
        p=self.book.preview(crop['id'],review=review(quote_amount='75',quantity='0.0025000'))
        self.assertTrue(p['duplicate_operation']);self.confirm(crop,review(quote_amount='75',quantity='0.0025000'))
        s=self.book.summary();self.assertEqual(len(s['operations']),1);self.assertEqual(s['documents'],2)
        self.assertEqual(len(s['operations'][0]['sources']),2)
        self.assertEqual(s['operations'][0]['id'],first['operation_id'])

    def test_same_order_different_fills_and_accounts_remain_distinct(self):
        self.confirm()
        for i,r in enumerate((review(trade_id='Fill-002'),review(account='Otra subcuenta'))):self.confirm(self.upload(extra='distinta '+str(i)),r)
        self.assertEqual(len(self.book.summary()['operations']),3)
        self.assertEqual({r['account'] for r in self.book.summary()['asset_changes']},{'cuenta principal','otra subcuenta'})

    def test_platforms_and_usd_usdt_remain_separate(self):
        self.confirm();pionex=self.upload('Pionex');self.confirm(pionex,review(quote_asset='USD',fee_asset='USD'))
        s=self.book.summary();self.assertEqual(len(s['operations']),2)
        self.assertEqual({r['asset'] for r in s['asset_changes']},{'BTC','USDT','USD'})
        self.assertEqual({r['platform'] for r in s['asset_changes']},{'bingx','pionex'})

    def test_conflicting_same_identity_cannot_overwrite_or_double_values(self):
        self.confirm();crop=self.upload(extra='Conflicto ficticio');p=self.book.preview(crop['id'],review=review(quantity='0.003'))
        self.assertFalse(p['can_confirm']);self.assertTrue(any('identidad' in i for i in p['issues']))
        with self.assertRaises(ValueError):self.book.confirm(crop['id'],revision=1,review=review(quantity='0.003'),plan_hash='fake')
        self.assertEqual(self.book.summary()['documents'],1)

    def test_status_order_only_unknown_units_and_invalid_numbers_block(self):
        for r in (review(trade_id=''),review(status='cancelled'),review(base_asset='USDT'),review(quantity='NaN'),review(quantity=0.2),
                  review(quantity='-1'),review(quote_amount='0'),review(fee_amount='-0.01'),review(fee_amount='0',fee_asset=None),review(occurred_at='2026-01-05T12:00:00'),review(occurred_at='2026-01-05T12:00:00.0000001Z')):
            self.assertFalse(self.book.preview(self.doc['id'],review=r)['can_confirm'],r)
        r=review();r['inventado']='0';self.assertFalse(self.book.preview(self.doc['id'],review=r)['can_confirm'])

    def test_offset_required_and_equivalent_instants_deduplicate_without_guessing_user_zone(self):
        self.confirm();crop=self.upload(extra='Misma hora con desplazamiento explícito')
        self.confirm(crop,review(occurred_at='2026-01-05T05:00:00-07:00'))
        self.assertEqual(len(self.book.summary()['operations']),1)
        self.assertEqual(self.book.summary()['operations'][0]['occurred_at'],'2026-01-05T12:00:00+00:00')

    def test_precision_preserved_beyond_float_and_default_decimal_context(self):
        quantity='0.123456789012345678901234567890';self.confirm(r=review(quantity=quantity,fee_amount='0.000000000000000000000000000001',fee_asset='BTC'))
        delta=next(r['recorded_change'] for r in self.book.summary()['asset_changes'] if r['asset']=='BTC')
        self.assertEqual(delta,'0.123456789012345678901234567889')

    def test_yield_paid_transaction_changes_only_native_asset_without_sale(self):
        self.confirm(r=yield_review());s=self.book.summary()
        self.assertEqual(s['operations'][0]['kind'],'yield');self.assertEqual(s['asset_changes'][0]['recorded_change'],'0.25')
        self.assertEqual(s['asset_changes'][0]['asset'],'USDT')

    def test_derivative_and_bot_pnl_are_observations_not_spot_balances_or_yield(self):
        self.confirm(r=derivative_review());self.confirm(self.upload(extra='Resumen ficticio bot'),bot_review())
        s=self.book.summary();self.assertEqual(s['asset_changes'],[])
        self.assertEqual({r['kind'] for r in s['operations']},{'derivative','bot_summary'})
        self.assertTrue(all(not r['effects'] for r in s['operations']))
        self.assertEqual(next(r['realized_pnl'] for r in s['operations'] if r['kind']=='derivative'),'-3')

    def test_missing_pnl_unit_and_unknown_bot_profit_do_not_turn_into_zero(self):
        r=derivative_review();r['settlement_asset']=None
        self.assertFalse(self.book.preview(self.doc['id'],review=r)['can_confirm'])
        r=bot_review();r.update(profit_amount=None,asset=None);self.confirm(r=r)
        self.assertIsNone(self.book.summary()['operations'][0]['profit_amount'])

    def test_failed_evidence_write_rolls_back_operation_then_retry_reopen_is_idempotent(self):
        original=self.book._save_evidence
        def fail(*args):original(*args);raise ValueError('Fallo ficticio')
        with patch.object(self.book,'_save_evidence',side_effect=fail):
            with self.assertRaises(ValueError):self.confirm()
        self.assertEqual(self.book.summary()['documents'],0);self.assertEqual(self.book.summary()['operations'],[])
        self.confirm();self.assertTrue(self.book.confirm(self.doc['id'],revision=1,review=None,plan_hash='retry')['duplicate'])
        with CryptoBook(self.path) as reopened:self.assertEqual(reopened.summary()['documents'],1)

    def test_transfer_fee_in_other_asset_charges_explicit_account_without_converting_principal(self):
        outgoing=self.upload(extra='Retiro con fee en activo distinto')
        out_review=transfer_review('withdrawal','Cuenta origen','fee-other-out',asset='ETH',principal_amount='10',
            amount_sent='10',amount_received='10',fee_amount='0.0025',fee_asset='BNB',fee_payer='sender',
            fee_account='Cuenta comisiones',fee_reference='fee-network-001')
        self.confirm(outgoing,out_review)
        incoming=self.upload(extra='Depósito principal igual')
        self.confirm(incoming,transfer_review('deposit','Cuenta destino','fee-other-in',asset='ETH',principal_amount='10',txid='a'*64))
        ids={op['event_id']:op['id'] for op in self.book.summary()['operations'] if op['kind'] in ('deposit','withdrawal')}
        plan=self.book.transfer_plan(ids['fee-other-out'],ids['fee-other-in'],ownership_confirmed=True)
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.book.confirm_transfer(ids['fee-other-out'],ids['fee-other-in'],ownership_confirmed=True,plan_hash=plan['plan_hash'])
        summary=self.book.summary()
        out=next(op for op in summary['operations'] if op.get('event_id')=='fee-other-out')
        fee=next(effect for effect in out['effects'] if effect['component']=='fee')
        self.assertEqual((fee['asset'],fee['account'],fee['amount']),('BNB','cuenta comisiones','-0.0025'))
        external={(x['account'],x['asset']):x['recorded_change'] for x in summary['external_asset_changes']}
        self.assertEqual(external[('cuenta comisiones','BNB')],'-0.0025')
        self.assertNotIn(('cuenta origen','ETH'),external)
        self.assertEqual(sum(1 for op in summary['operations'] for effect in op['effects'] if effect['component']=='fee' and effect['asset']=='BNB'),1)

    def test_cross_asset_fee_missing_account_reference_or_separate_treatment_stays_pending(self):
        doc=self.upload(extra='Fee cruzada incompleta')
        base=dict(asset='ETH',principal_amount='10',fee_amount='0.01',fee_asset='BNB',fee_payer='sender',fee_account='Cuenta fees',fee_reference='fee-ref')
        variants=(dict(fee_account=None),dict(fee_reference=None),dict(fee_treatment='included',amount_sent='10',amount_received='10'),dict(amount_sent='10',amount_received='9'),dict(fee_asset='ETH',fee_treatment='included',fee_amount='1',amount_sent='10',amount_received='9',fee_account='Otra cuenta',fee_reference='fee-ref'))
        for index,changes in enumerate(variants):
            r=transfer_review('withdrawal','Cuenta A','fee-invalid-'+str(index),**(base|changes))
            result=self.book.preview(doc['id'],review=r)
            self.assertFalse(result['can_confirm'],result)
            self.assertTrue(result['issues'])
        unknown=transfer_review('withdrawal','Cuenta A','fee-unknown',asset='ETH',principal_amount='10',fee_amount=None,fee_asset=None)
        prepared=self.book.preview(doc['id'],review=unknown)
        self.assertTrue(prepared['can_confirm'],prepared['issues'])
        self.confirm(doc,unknown)
        operation=self.book.summary()['operations'][0]
        self.assertIsNone(operation['fee_amount']);self.assertFalse(any(e['component']=='fee' for e in operation['effects']))

    def test_external_cross_asset_fees_reconcile_without_owned_asset_effect(self):
        outgoing=self.upload(extra='Retiro con comisión de plataforma acreditada')
        out_review=transfer_review('withdrawal','Cuenta origen','fee-platform-out',asset='ETH',principal_amount='10',
            amount_sent='10',amount_received='10',txid='e'*64,fee_amount='0.01',fee_asset='BNB',fee_payer='platform',fee_account=None,fee_reference='platform-fee-ref')
        self.confirm(outgoing,out_review)
        incoming=self.upload(platform='Pionex',extra='Depósito con comisión de tercero acreditada')
        in_review=transfer_review('deposit','Cuenta destino','fee-third-party-in',asset='ETH',principal_amount='10',
            amount_sent='10',amount_received='10',txid='e'*64,fee_amount='0.02',fee_asset='BNB',fee_payer='third_party',fee_account=None,fee_reference='third-party-fee-ref')
        self.confirm(incoming,in_review)
        summary=self.book.summary();ops={op['event_id']:op for op in summary['operations']}
        for event, payer, reference, amount in [('fee-platform-out','platform','platform-fee-ref','0.01'),('fee-third-party-in','third_party','third-party-fee-ref','0.02')]:
            operation=ops[event]
            self.assertEqual((operation['fee_payer'],operation['fee_account'],operation['fee_reference'],operation['fee_amount']),(payer,None,reference,amount))
            self.assertFalse(any(effect['component']=='fee' and effect['asset']=='BNB' for effect in operation['effects']))
        self.assertEqual(summary['pending_transfer_operations'],2)
        self.assertEqual(len(summary['transfer_suggestions']),1)
        out_id=ops['fee-platform-out']['id'];in_id=ops['fee-third-party-in']['id']
        plan=self.book.transfer_plan(out_id,in_id,ownership_confirmed=True);self.assertTrue(plan['can_confirm'],plan['issues'])
        self.book.confirm_transfer(out_id,in_id,ownership_confirmed=True,plan_hash=plan['plan_hash'])
        self.assertTrue(self.book.confirm_transfer(out_id,in_id,ownership_confirmed=True,plan_hash=plan['plan_hash'])['duplicate'])
        with CryptoBook(self.path) as reopened:
            summary=reopened.summary()
        self.assertEqual(len(summary['transfers']),1);self.assertEqual(summary['pending_transfer_operations'],0)
        self.assertFalse(any(row['asset']=='BNB' for row in summary['external_asset_changes']))
        self.assertEqual(sum((Decimal(row['recorded_change']) for row in summary['external_asset_changes']),Decimal(0)),Decimal(0))
        self.assertEqual(sum((Decimal(row['recorded_change']) for row in summary['asset_changes'] if row['asset']=='ETH'),Decimal(0)),Decimal(0))

    def test_explicit_external_cross_asset_fee_is_compatible_with_exact_tranches(self):
        out_doc=self.upload(extra='Retiro con comisión externa por tramo')
        out_review=transfer_review('withdrawal','Cuenta origen','external-tranche-out',asset='ETH',principal_amount='10',amount_sent='10',amount_received='10',fee_amount='0.01',fee_asset='BNB',fee_payer='platform',fee_account=None,fee_reference='external-tranche-ref')
        self.confirm(out_doc,out_review)
        outgoing=next(op['id'] for op in self.book.summary()['operations'] if op.get('event_id')=='external-tranche-out')
        incoming_a=self.transfer_leg('deposit','Cuenta destino','external-tranche-in-a','4',basis='net',asset='ETH',fee='0')
        incoming_b=self.transfer_leg('deposit','Cuenta destino','external-tranche-in-b','6',basis='net',asset='ETH',fee='0')
        plan=self.book.transfer_group_plan([outgoing],[incoming_a,incoming_b],ownership_confirmed=True)
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.book.confirm_transfer_group([outgoing],[incoming_a,incoming_b],ownership_confirmed=True,plan_hash=plan['plan_hash'])
        summary=self.book.summary();self.assertEqual(summary['pending_transfer_operations'],0)
        out=next(op for op in summary['operations'] if op.get('event_id')=='external-tranche-out')
        self.assertEqual((out['fee_payer'],out['fee_reference'],out['fee_account']),('platform','external-tranche-ref',None))
        self.assertFalse(any(e['component']=='fee' and e['asset']=='BNB' for e in out['effects']))
        self.assertFalse(any(e['asset']=='BNB' for e in summary['external_asset_changes']))
        self.assertEqual(sum((Decimal(x['recorded_change']) for x in summary['external_asset_changes']),Decimal(0)),Decimal(0))

    def test_external_cross_asset_fee_write_is_atomic_and_retry_is_idempotent(self):
        doc=self.upload(extra='Comisión externa con rollback ficticio')
        row=transfer_review('withdrawal','Cuenta origen','external-fee-rollback',asset='ETH',principal_amount='3',fee_amount='0.004',fee_asset='BNB',fee_payer='third_party',fee_account=None,fee_reference='external-rollback-ref')
        plan=self.book.preview(doc['id'],review=row);self.assertTrue(plan['can_confirm'],plan['issues'])
        save=self.book._save_evidence
        def fail_after_write(*args):save(*args);raise ValueError('fallo al persistir evidencia externa')
        with patch.object(self.book,'_save_evidence',side_effect=fail_after_write):
            with self.assertRaisesRegex(ValueError,'evidencia externa'):
                self.book.confirm(doc['id'],revision=doc['revision'],review=row,plan_hash=plan['plan_hash'])
        self.assertEqual(self.book.summary()['operations'],[]);self.assertEqual(self.book.summary()['documents'],0)
        first=self.confirm(doc,row);again=self.book.confirm(doc['id'],revision=doc['revision'],review=row,plan_hash=plan['plan_hash'])
        self.assertEqual(first['operation_id'],again['operation_id']);self.assertTrue(again['duplicate'])
        summary=self.book.summary();self.assertEqual(len(summary['operations']),1)
        self.assertFalse(any(e['component']=='fee' and e['asset']=='BNB' for e in summary['operations'][0]['effects']))

    def test_external_cross_asset_fee_requires_reference_and_no_owned_fee_account(self):
        doc=self.upload(extra='Comisión externa con datos incompletos')
        base=dict(asset='ETH',principal_amount='10',amount_sent='10',amount_received='10',fee_amount='0.01',fee_asset='BNB',fee_payer='platform',fee_account=None,fee_reference='external-fee-ref')
        cases=(dict(fee_reference=None),dict(fee_account='Cuenta propia'),dict(fee_treatment='included'),dict(amount_received='9'),dict(fee_payer='third_party',fee_asset='ETH'))
        for i,changes in enumerate(cases):
            row=transfer_review('withdrawal','Cuenta origen',f'external-invalid-{i}',**(base|changes))
            plan=self.book.preview(doc['id'],review=row)
            self.assertFalse(plan['can_confirm'],plan)
            self.assertTrue(plan['issues'])
        self.assertEqual(self.book.summary()['operations'],[])

    def test_duplicate_external_fee_reference_blocks_second_operation(self):
        first=self.upload(extra='Primera comisión externa')
        row1=transfer_review('withdrawal','Cuenta A','external-fee-first',asset='ETH',principal_amount='10',fee_amount='0.01',fee_asset='BNB',fee_payer='platform',fee_account=None,fee_reference='shared-external-fee')
        self.confirm(first,row1)
        second=self.upload(extra='Segunda evidencia repite comisión externa')
        row2=transfer_review('deposit','Cuenta B','external-fee-second',asset='ETH',principal_amount='5',fee_amount='0.01',fee_asset='BNB',fee_payer='third_party',fee_account=None,fee_reference='SHARED-EXTERNAL-FEE')
        blocked=self.book.preview(second['id'],review=row2)
        self.assertFalse(blocked['can_confirm']);self.assertIn('no se duplica',blocked['issues'][0])
        self.assertEqual(len(self.book.summary()['operations']),1)

    def test_legacy_confirmed_transfer_without_new_fee_fields_remains_idempotent(self):
        row=transfer_review('withdrawal','Cuenta origen','legacy-fee-schema',fee_amount=None,fee_asset=None)
        first=self.upload(extra='Operación previa al esquema de fee_account')
        confirmed=self.confirm(first,row)
        stored=self.book.db.execute('SELECT canonical_json FROM crypto_operations WHERE id=?',(confirmed['operation_id'],)).fetchone()[0]
        legacy=json.loads(stored);legacy.pop('fee_account');legacy.pop('fee_reference')
        self.book.db.execute('UPDATE crypto_operations SET canonical_json=? WHERE id=?',(json.dumps(legacy,sort_keys=True),confirmed['operation_id']))

        second=self.upload(extra='Nueva evidencia de la misma operación heredada')
        plan=self.book.preview(second['id'],review=row)
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.assertTrue(plan['duplicate_operation'])
        result=self.book.confirm(second['id'],revision=second['revision'],review=row,plan_hash=plan['plan_hash'])
        self.assertTrue(result['duplicate_operation'])
        summary=self.book.summary()
        self.assertEqual(len(summary['operations']),1)
        self.assertEqual(len(summary['operations'][0]['sources']),2)

    def test_duplicate_cross_asset_fee_reference_blocks_second_charge(self):
        first=self.upload(extra='Primer evento fee')
        r1=transfer_review('withdrawal','Cuenta A','fee-ref-first',asset='ETH',principal_amount='10',fee_amount='0.01',fee_asset='BNB',fee_payer='sender',fee_account='Cuenta fees',fee_reference='charge-001')
        self.confirm(first,r1)
        second=self.upload(extra='Segundo evento repite la misma fee')
        r2=transfer_review('withdrawal','Cuenta B','fee-ref-second',asset='ETH',principal_amount='5',fee_amount='0.01',fee_asset='BNB',fee_payer='sender',fee_account='Cuenta fees',fee_reference='CHARGE-001')
        blocked=self.book.preview(second['id'],review=r2)
        self.assertFalse(blocked['can_confirm']);self.assertIn('no se duplica',blocked['issues'][0])
        summary=self.book.summary()
        self.assertEqual(len(summary['operations']),1)
        external={x['asset']:x['recorded_change'] for x in summary['external_asset_changes']}
        self.assertEqual(external,{'ETH':'-10','BNB':'-0.01'})

    def test_cross_asset_fee_confirmation_rolls_back_and_retry_is_idempotent(self):
        doc=self.upload(extra='Rollback de cargo en activo distinto')
        r=transfer_review('withdrawal','Cuenta origen','fee-rollback',asset='ETH',principal_amount='3',fee_amount='0.004',fee_asset='BNB',fee_payer='sender',fee_account='Cuenta fees',fee_reference='fee-rollback-ref')
        plan=self.book.preview(doc['id'],review=r);self.assertTrue(plan['can_confirm'],plan['issues'])
        save=self.book._save_evidence
        def fail_after_write(*args):save(*args);raise ValueError('fallo tras guardar evidencia de comisión')
        with patch.object(self.book,'_save_evidence',side_effect=fail_after_write):
            with self.assertRaisesRegex(ValueError,'fallo tras guardar evidencia'):
                self.book.confirm(doc['id'],revision=doc['revision'],review=r,plan_hash=plan['plan_hash'])
        self.assertEqual(self.book.summary()['operations'],[])
        self.assertEqual(self.book.summary()['documents'],0)
        self.confirm(doc,r)
        summary=self.book.summary()
        self.assertEqual(len(summary['operations']),1)
        external={(x['account'],x['asset']):x['recorded_change'] for x in summary['external_asset_changes']}
        self.assertEqual(external,{('cuenta fees','BNB'):'-0.004',('cuenta origen','ETH'):'-3'})

    def test_revision_hash_and_new_operation_invalidate_stale_plan(self):
        p=self.book.preview(self.doc['id'],review=review())
        with self.assertRaises(ValueError):self.book.confirm(self.doc['id'],revision=1,review=review(quote_amount='76'),plan_hash=p['plan_hash'])
        self.confirm(self.upload(extra='Otra operación'),review(trade_id='Fill-002'))
        with self.assertRaises(ValueError):self.book.confirm(self.doc['id'],revision=1,review=review(),plan_hash=p['plan_hash'])
        with Inbox(self.path) as inbox:inbox.review(self.doc['id'],expected_revision=1,decision='reviewed')
        with self.assertRaises(ValueError):self.book.confirm(self.doc['id'],revision=1,review=review(),plan_hash=p['plan_hash'])


    def test_non_crypto_pdf_cannot_be_manually_registered_as_capture(self):
        from tests.test_book import content
        with Inbox(self.path) as inbox:doc=inbox.upload(content(),'FICTICIO.pdf')
        p=self.book.preview(doc['id'],review=review());self.assertFalse(p['can_confirm'])
        self.assertEqual(self.book.summary()['operations'],[])

    def test_snapshot_identity_uses_bot_time_and_separate_fills_keep_id_case(self):
        self.confirm(r=bot_review())
        second=bot_review();second['occurred_at']='2026-01-07T12:00:00Z'
        self.confirm(self.upload(extra='Bot en otra fecha'),second)
        self.confirm(self.upload(extra='Ejecución mayúscula'),review(trade_id='FILL-001'))
        self.confirm(self.upload(extra='Ejecución minúscula'),review(trade_id='fill-001'))
        self.assertEqual(len(self.book.summary()['operations']),4)

    def test_deposit_withdrawal_keep_principal_fee_and_unknown_distinct(self):
        out=self.upload(extra='Retiro ficticio');self.confirm(out,transfer_review('withdrawal','Cuenta A','evento-1',fee_amount='0.1',fee_asset='USDT'))
        incoming=self.upload(extra='Depósito ficticio');self.confirm(incoming,transfer_review('deposit','Cuenta B','evento-2'))
        summary=self.book.summary();self.assertEqual(summary['pending_transfer_operations'],2)
        self.assertEqual({d['recorded_change'] for d in summary['asset_changes']},{'-10.1','10'})
        self.assertIsNone(next(o for o in summary['operations'] if o['kind']=='deposit')['fee_amount'])

    def test_transfer_requires_exact_pair_ownership_and_stale_plan_is_rejected(self):
        out=self.upload(extra='Retiro');self.confirm(out,transfer_review('withdrawal','Cuenta A','evento-3',fee_amount='0.1',fee_asset='USDT'))
        incoming=self.upload(extra='Depósito');self.confirm(incoming,transfer_review('deposit','Cuenta B','evento-4',fee_amount='0.1',fee_asset='USDT'))
        self.assertEqual(len(self.book.transfer_suggestions()),1)
        blocked=self.book.transfer_plan(self.book.summary()['operations'][0]['id'],self.book.summary()['operations'][1]['id'])
        self.assertFalse(blocked['can_confirm'])
        ids={o['kind']:o['id'] for o in self.book.summary()['operations']}
        stale=self.book.transfer_plan(ids['withdrawal'],ids['deposit'],ownership_confirmed=True);self.assertTrue(stale['can_confirm'])
        self.confirm(self.upload(extra='Resumen que cambia estado'),bot_review())
        with self.assertRaises(ValueError):self.book.confirm_transfer(ids['withdrawal'],ids['deposit'],ownership_confirmed=True,plan_hash=stale['plan_hash'])
        plan=self.book.transfer_plan(ids['withdrawal'],ids['deposit'],ownership_confirmed=True);self.assertTrue(plan['can_confirm'])
        self.book.confirm_transfer(ids['withdrawal'],ids['deposit'],ownership_confirmed=True,plan_hash=plan['plan_hash'])
        self.assertTrue(self.book.confirm_transfer(ids['withdrawal'],ids['deposit'],ownership_confirmed=True,plan_hash=plan['plan_hash'])['duplicate'])
        summary=self.book.summary();self.assertEqual(summary['pending_transfer_operations'],0)
        self.assertEqual({d['recorded_change'] for d in summary['asset_changes']},{'-10.1','9.9'})
        self.assertEqual({d['recorded_change'] for d in summary['external_asset_changes']},{'-0.1','-0.1'})
        with CryptoBook(self.path) as reopened:
            self.assertEqual(len(reopened.summary()['transfers']),1)
            self.assertTrue(reopened.confirm_transfer(ids['withdrawal'],ids['deposit'],ownership_confirmed=True,plan_hash='retry')['duplicate'])
            self.assertEqual(len(reopened.summary()['transfers']),1)

    def test_transfer_mismatched_network_asset_amount_basis_or_txid_stays_pending(self):
        out=self.upload(extra='Retiro');self.confirm(out,transfer_review('withdrawal','Cuenta A','evento-5'))
        variants=(dict(network='polygon'),dict(asset='BTC'),dict(principal_amount='9'),dict(amount_basis='gross'),dict(txid='b'*64))
        for index,changes in enumerate(variants):
            incoming=self.upload(extra='Depósito incompatible '+str(index))
            self.confirm(incoming,transfer_review('deposit','Cuenta B','evento-6-'+str(index),**changes))
            ids={o.get('event_id'):o['id'] for o in self.book.summary()['operations'] if o['kind'] in ('deposit','withdrawal')}
            self.assertFalse(self.book.transfer_plan(ids['evento-5'],ids['evento-6-'+str(index)],ownership_confirmed=True)['can_confirm'])
        self.assertEqual(self.book.summary()['transfer_suggestions'],[])
        self.assertTrue(all('exactos' in x['reason'] for x in self.book.summary()['pending_transfer_details']))

    def test_explicit_sent_received_fee_payer_and_unknown_amounts_are_preserved(self):
        doc=self.upload(extra='Diferencia explicada con fee')
        r=transfer_review('withdrawal','Cuenta A','evento-fee-explicita',principal_amount='10',amount_sent='10',amount_received='9.9',fee_treatment='included',fee_amount='0.1',fee_asset='USDT',fee_payer='sender',txid=None,transfer_reference='REF-FICTICIA-77')
        p=self.book.preview(doc['id'],review=r);self.assertTrue(p['can_confirm'],p['issues'])
        legacy=transfer_review('withdrawal','Cuenta A','evento-fee-desconocida')
        self.assertIsNone(legacy['amount_sent']);self.assertIsNone(legacy['amount_received'])

    def test_received_side_fee_requires_explicit_exact_evidence_and_stays_external(self):
        out=self.transfer_leg('withdrawal','Cuenta A','fee-net-out','10',basis='gross',fee='0.1',txid_char='a',
            amount_sent='10',amount_received='9.9',fee_treatment='included',fee_payer='sender')
        incoming=self.transfer_leg('deposit','Cuenta B','fee-net-in','9.9',basis='net',fee='0',txid_char='a',
            amount_sent='10',amount_received='9.9')
        plan=self.book.transfer_plan(out,incoming,ownership_confirmed=True)
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.book.confirm_transfer(out,incoming,ownership_confirmed=True,plan_hash=plan['plan_hash'])
        summary=self.book.summary()
        self.assertEqual(summary['transfers'][0]['plan']['plan']['reconciled_fee'],'0.1')
        self.assertEqual(sum((Decimal(x['recorded_change']) for x in summary['external_asset_changes']),Decimal(0)),Decimal('-0.1'))

    def test_tranche_received_side_fee_exact_sum_is_neutral_except_documented_fee(self):
        out=self.transfer_leg('withdrawal','Cuenta A','fee-tramo-out','10',basis='gross',fee='0.1',txid_char='a',
            amount_sent='10',amount_received='9.9',fee_treatment='included',fee_payer='sender')
        in_a=self.transfer_leg('deposit','Cuenta B','fee-tramo-a','4',basis='net',fee='0',txid_char='b',
            amount_sent='4',amount_received='4')
        in_b=self.transfer_leg('deposit','Cuenta C','fee-tramo-b','5.9',basis='net',fee='0',txid_char='c',
            amount_sent='5.9',amount_received='5.9')
        plan=self.book.transfer_group_plan([out],[in_a,in_b],ownership_confirmed=True)
        self.assertTrue(plan['can_confirm'],plan['issues']);self.assertEqual(plan['reconciled_fee'],'0.1')
        self.book.confirm_transfer_group([out],[in_a,in_b],ownership_confirmed=True,plan_hash=plan['plan_hash'])
        summary=self.book.summary()
        self.assertEqual(sum((Decimal(x['recorded_change']) for x in summary['external_asset_changes']),Decimal(0)),Decimal('-0.1'))

    def test_fee_conflict_and_unknown_amounts_remain_pending(self):
        out=self.transfer_leg('withdrawal','Cuenta A','fee-conflict-out','10',basis='gross',fee='0.1',txid_char='a',
            amount_sent='10',amount_received='9.9',fee_treatment='included',fee_payer='sender')
        incoming=self.transfer_leg('deposit','Cuenta B','fee-conflict-in','9.8',basis='net',fee='0',txid_char='a',
            amount_sent='10',amount_received='9.8')
        plan=self.book.transfer_plan(out,incoming,ownership_confirmed=True)
        self.assertFalse(plan['can_confirm'])
        self.assertTrue(any('principal' in issue.lower() or 'comisión' in issue.lower() for issue in plan['issues']))

    def test_internal_transfer_requires_reference_and_manual_selection(self):
        out=self.transfer_leg('withdrawal','Cuenta A','interno-out','10',txid=None,reference='REF-INTERNA-001',txid_char='')
        incoming=self.transfer_leg('deposit','Cuenta B','interno-in','10',txid=None,reference='REF-INTERNA-001',txid_char='')
        ops={o['kind']:o['id'] for o in self.book.summary()['operations'] if o['kind'] in ('withdrawal','deposit')}
        # No automatic suggestion: exact reference still requires manual selected plan and ownership.
        self.assertEqual(self.book.transfer_suggestions(),[])
        plan=self.book.transfer_plan(ops['withdrawal'],ops['deposit'],ownership_confirmed=True)
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.book.confirm_transfer(ops['withdrawal'],ops['deposit'],ownership_confirmed=True,plan_hash=plan['plan_hash'])
        self.assertEqual(self.book.summary()['pending_transfer_operations'],0)

    def test_internal_transfer_different_references_stays_pending(self):
        out=self.transfer_leg('withdrawal','Cuenta A','ref-out','5',txid_char='',txid=None,reference='REF-A')
        incoming=self.transfer_leg('deposit','Cuenta B','ref-in','5',txid_char='',txid=None,reference='REF-B')
        plan=self.book.transfer_plan(out,incoming,ownership_confirmed=True)
        self.assertFalse(plan['can_confirm'])
        self.assertTrue(any('referencia interna' in issue.lower() for issue in plan['issues']))
        self.assertEqual(self.book.transfer_suggestions(),[])

    def test_gross_fee_and_fee_altered_principal_stay_pending_without_net_inference(self):
        out=self.upload(extra='Retiro bruto con comisión')
        gross=transfer_review('withdrawal','Cuenta A','evento-bruto',amount_basis='gross',fee_treatment='included',fee_amount='0.1',fee_asset='USDT')
        blocked=self.book.preview(out['id'],review=gross)
        self.assertFalse(blocked['can_confirm']);self.assertIn('tratamiento desconocido',blocked['issues'][0])
        for treatment,amount,asset in (('unknown',None,None),('unknown','0','USDT'),('included','0.1','USDT')):
            unknown=transfer_review('withdrawal','Cuenta A','evento-tratamiento-'+treatment,fee_treatment=treatment,fee_amount=amount,fee_asset=asset)
            self.assertFalse(self.book.preview(out['id'],review=unknown)['can_confirm'])
        out=self.upload(extra='Retiro neto con comisión')
        self.confirm(out,transfer_review('withdrawal','Cuenta A','evento-neto-out',principal_amount='10',fee_amount='0.1',fee_asset='USDT'))
        incoming=self.upload(extra='Depósito neto menor por fee')
        self.confirm(incoming,transfer_review('deposit','Cuenta B','evento-neto-in',principal_amount='9.9'))
        summary=self.book.summary()
        self.assertEqual(summary['transfer_suggestions'],[]);self.assertEqual(summary['pending_transfer_operations'],2)
        self.assertTrue(all('principal' in x['reason'] for x in summary['pending_transfer_details']))

    def test_gross_principal_and_separately_charged_fees_link_without_fee_netting(self):
        outgoing=self.upload(extra='Retiro bruto fee separado')
        self.confirm(outgoing,transfer_review('withdrawal','Cuenta A','evento-bruto-out',amount_basis='gross',fee_amount='0.1',fee_asset='USDT'))
        incoming=self.upload(extra='Depósito bruto fee separado')
        self.confirm(incoming,transfer_review('deposit','Cuenta B','evento-bruto-in',amount_basis='gross',fee_amount='0.2',fee_asset='USDT'))
        summary=self.book.summary();self.assertEqual(len(summary['transfer_suggestions']),1)
        ids={op['kind']:op['id'] for op in summary['operations']}
        plan=self.book.transfer_plan(ids['withdrawal'],ids['deposit'],ownership_confirmed=True);self.assertTrue(plan['can_confirm'],plan['issues'])
        self.book.confirm_transfer(ids['withdrawal'],ids['deposit'],ownership_confirmed=True,plan_hash=plan['plan_hash'])
        linked=self.book.summary()
        self.assertEqual({(x['account'],x['asset'],x['recorded_change']) for x in linked['asset_changes']},{('cuenta a','USDT','-10.1'),('cuenta b','USDT','9.8')})
        self.assertEqual(sum((Decimal(x['recorded_change']) for x in linked['external_asset_changes']),Decimal(0)),Decimal('-0.3'))

    def test_ambiguous_txid_candidates_are_not_suggested_or_linkable(self):
        out_a=self.upload(extra='Retiro cuenta A');self.confirm(out_a,transfer_review('withdrawal','Cuenta A','evento-amb-a'))
        out_b=self.upload(extra='Retiro cuenta B');self.confirm(out_b,transfer_review('withdrawal','Cuenta B','evento-amb-b'))
        incoming=self.upload(extra='Depósito cuenta C');self.confirm(incoming,transfer_review('deposit','Cuenta C','evento-amb-in'))
        summary=self.book.summary();self.assertEqual(summary['transfer_suggestions'],[])
        self.assertEqual(summary['pending_transfer_operations'],3)
        self.assertTrue(all('Varios candidatos' in x['reason'] for x in summary['pending_transfer_details']))
        operations={o['event_id']:o['id'] for o in summary['operations']}
        plan=self.book.transfer_plan(operations['evento-amb-a'],operations['evento-amb-in'],ownership_confirmed=True)
        self.assertFalse(plan['can_confirm']);self.assertTrue(any('ambigua' in x for x in plan['issues']))

    def test_transfer_insert_failure_rolls_back_link_and_retry_preserves_neutrality(self):
        out=self.upload(extra='Retiro rollback');self.confirm(out,transfer_review('withdrawal','Cuenta A','evento-rollback-out',fee_amount='0.1',fee_asset='USDT'))
        incoming=self.upload(extra='Depósito rollback');self.confirm(incoming,transfer_review('deposit','Cuenta B','evento-rollback-in',fee_amount='0.2',fee_asset='USDT'))
        ids={o['kind']:o['id'] for o in self.book.summary()['operations']}
        plan=self.book.transfer_plan(ids['withdrawal'],ids['deposit'],ownership_confirmed=True)
        save=self.book._save_transfer
        def fail_after_write(*args):save(*args);raise ValueError('synthetic failure after link insert')
        with patch.object(self.book,'_save_transfer',side_effect=fail_after_write):
            with self.assertRaisesRegex(ValueError,'failure after link insert'):
                self.book.confirm_transfer(ids['withdrawal'],ids['deposit'],ownership_confirmed=True,plan_hash=plan['plan_hash'])
        after_failure=self.book.summary()
        self.assertEqual(after_failure['transfers'],[]);self.assertEqual(after_failure['pending_transfer_operations'],2)
        self.assertEqual({x['recorded_change'] for x in after_failure['asset_changes']},{'-10.1','9.8'})
        plan=self.book.transfer_plan(ids['withdrawal'],ids['deposit'],ownership_confirmed=True)
        self.book.confirm_transfer(ids['withdrawal'],ids['deposit'],ownership_confirmed=True,plan_hash=plan['plan_hash'])
        linked=self.book.summary();self.assertEqual(len(linked['transfers']),1)
        self.assertEqual({x['recorded_change'] for x in linked['asset_changes']},{'-10.1','9.8'})
        external=sum((Decimal(x['recorded_change']) for x in linked['external_asset_changes']),Decimal(0))
        self.assertEqual(external,Decimal('-0.3'))

    def test_same_transfer_identity_conflict_does_not_overwrite_or_link(self):
        first=self.upload(extra='Retiro original')
        self.confirm(first,transfer_review('withdrawal','Cuenta A','evento-conflicto'))
        conflict=self.upload(extra='Retiro corregido con otro principal')
        review_conflict=transfer_review('withdrawal','Cuenta A','evento-conflicto',principal_amount='11')
        plan=self.book.preview(conflict['id'],review=review_conflict)
        self.assertFalse(plan['can_confirm']);self.assertIn('datos distintos',plan['issues'][0])
        self.assertEqual(len(self.book.summary()['operations']),1)
        self.assertEqual(self.book.summary()['pending_transfer_operations'],1)

    def test_transfer_principal_requires_known_fee_unit_and_event_identity(self):
        for changes in (dict(amount_basis='unknown'),dict(fee_amount='0.1',fee_asset='BNB'),dict(fee_amount='0.1',fee_asset='USDT',fee_payer=None),dict(txid='ABC'),dict(event_id='')):
            r=transfer_review('withdrawal','Cuenta A','evento-7',**changes)
            self.assertFalse(self.book.preview(self.doc['id'],review=r)['can_confirm'])

    def test_evm_txid_accepts_0x_and_preserves_the_published_value(self):
        published='0x'+'aB'*32
        doc=self.upload(extra='Retiro EVM con prefijo')
        prepared=transfer_review('withdrawal','Cuenta EVM','evento-evm-prefijo',txid=published)
        plan=self.book.preview(doc['id'],review=prepared)
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.book.confirm(doc['id'],revision=doc['revision'],review=prepared,plan_hash=plan['plan_hash'])
        operation=next(x for x in self.book.summary()['operations'] if x['event_id']=='evento-evm-prefijo')
        self.assertEqual(operation['txid'],published)

    def test_malformed_evm_and_non_evm_0x_txids_are_rejected(self):
        for network,txid in (('ethereum','0x'+'a'*63),('ethereum','0x'+'g'*64),('solana','0x'+'a'*64)):
            doc=self.upload(extra='TXID inválido '+network+txid[-2:])
            candidate=transfer_review('withdrawal','Cuenta A','evento-invalid-'+network+txid[-2:],network=network,txid=txid)
            plan=self.book.preview(doc['id'],review=candidate)
            self.assertFalse(plan['can_confirm'],(network,txid,plan['issues']))
            self.assertTrue(any('TXID' in issue or 'hash' in issue for issue in plan['issues']))

    def test_evm_txid_prefix_and_hex_case_variants_reconcile_once(self):
        outgoing=self.upload(extra='Retiro con TXID EVM publicado')
        outgoing_txid='0x'+'aB'*32
        self.confirm(outgoing,transfer_review('withdrawal','Cuenta EVM A','evento-evm-out',txid=outgoing_txid))
        incoming=self.upload(extra='Depósito con TXID EVM sin prefijo')
        incoming_txid='AB'*32
        self.confirm(incoming,transfer_review('deposit','Cuenta EVM B','evento-evm-in',txid=incoming_txid))
        summary=self.book.summary()
        self.assertEqual(len(summary['transfer_suggestions']),1)
        self.assertEqual(summary['transfer_suggestions'][0]['txid'],outgoing_txid)
        ids={op['kind']:op['id'] for op in summary['operations'] if op['kind'] in ('withdrawal','deposit')}
        plan=self.book.transfer_plan(ids['withdrawal'],ids['deposit'],ownership_confirmed=True)
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.book.confirm_transfer(ids['withdrawal'],ids['deposit'],ownership_confirmed=True,plan_hash=plan['plan_hash'])
        linked=self.book.summary()
        self.assertEqual(len(linked['transfers']),1);self.assertEqual(linked['pending_transfer_operations'],0)
        self.assertEqual({op['txid'] for op in linked['operations'] if op['kind'] in ('withdrawal','deposit')},{outgoing_txid,incoming_txid})

    def test_non_evm_txid_case_is_not_normalized_as_an_evm_hash(self):
        outgoing=self.upload(extra='Retiro red no EVM')
        self.confirm(outgoing,transfer_review('withdrawal','Cuenta no EVM A','evento-nonevm-out',network='solana',txid='a'*64))
        incoming=self.upload(extra='Depósito red no EVM')
        self.confirm(incoming,transfer_review('deposit','Cuenta no EVM B','evento-nonevm-in',network='solana',txid='A'*64))
        self.assertEqual(self.book.transfer_suggestions(),[])
        ids={op['kind']:op['id'] for op in self.book.summary()['operations'] if op['kind'] in ('withdrawal','deposit')}
        plan=self.book.transfer_plan(ids['withdrawal'],ids['deposit'],ownership_confirmed=True)
        self.assertFalse(plan['can_confirm'])
        self.assertTrue(any('txid' in issue for issue in plan['issues']))

    def test_explicit_one_withdrawal_to_multiple_deposits_is_exact_and_preserves_each_leg(self):
        out=self.transfer_leg('withdrawal','Cuenta origen','tramo-out','10',txid_char='a',fee='0.1')
        in_a=self.transfer_leg('deposit','Cuenta destino','tramo-in-1','4',txid_char='b',fee='0.03')
        in_b=self.transfer_leg('deposit','Cuenta destino','tramo-in-2','6',txid_char='c',fee='0.02')
        before=self.book.summary()
        self.assertEqual(before['transfer_groups'],[]);self.assertEqual(before['transfers'],[])
        self.assertEqual(before['transfer_suggestions'],[])
        blocked=self.book.transfer_group_plan([out],[in_a,in_b])
        self.assertFalse(blocked['can_confirm']);self.assertTrue(any('controlas' in issue for issue in blocked['issues']))
        plan=self.book.transfer_group_plan([out],[in_a,in_b],ownership_confirmed=True)
        self.assertTrue(plan['can_confirm'],plan['issues']);self.assertEqual(plan['outgoing_total'],'10');self.assertEqual(plan['incoming_total'],'10')
        result=self.book.confirm_transfer_group([out],[in_a,in_b],ownership_confirmed=True,plan_hash=plan['plan_hash'])
        self.assertFalse(result['duplicate'])
        reused_pair=self.book.transfer_plan(out,in_a,ownership_confirmed=True)
        self.assertFalse(reused_pair['can_confirm'])
        linked=self.book.summary();self.assertEqual(len(linked['transfer_groups']),1);self.assertEqual(linked['pending_transfer_operations'],0)
        group=linked['transfer_groups'][0]
        self.assertEqual([x['id'] for x in group['outgoing']],[out]);self.assertEqual({x['id'] for x in group['incoming']},{in_a,in_b})
        self.assertEqual({x['txid'] for x in group['outgoing']+group['incoming']},{'a'*64,'b'*64,'c'*64})
        self.assertTrue(all(x['occurred_at'] and x['sources'] for x in group['outgoing']+group['incoming']))
        fee_effects={(x['account'],effect['amount']) for x in group['outgoing']+group['incoming'] for effect in x['effects'] if effect['component']=='fee'}
        self.assertEqual(fee_effects,{('cuenta origen','-0.1'),('cuenta destino','-0.03'),('cuenta destino','-0.02')})
        self.assertEqual(sum((Decimal(x['recorded_change']) for x in linked['external_asset_changes']),Decimal(0)),Decimal('-0.15'))
        self.assertEqual(sum((Decimal(x['recorded_change']) for x in linked['asset_changes']),Decimal(0)),Decimal('-0.15'))
        reuse_a=self.transfer_leg('deposit','Cuenta nueva','tramo-reuse-1','4',txid_char='d')
        reuse_b=self.transfer_leg('deposit','Cuenta nueva','tramo-reuse-2','6',txid_char='e')
        reuse=self.book.transfer_group_plan([out],[reuse_a,reuse_b],ownership_confirmed=True)
        self.assertFalse(reuse['can_confirm']);self.assertTrue(any('reutilizar' in issue for issue in reuse['issues']))
        self.assertTrue(self.book.confirm_transfer_group([out],[in_b,in_a],ownership_confirmed=True,plan_hash='retry')['duplicate'])
        with CryptoBook(self.path) as reopened:
            self.assertEqual(len(reopened.summary()['transfer_groups']),1)
            self.assertTrue(reopened.confirm_transfer_group([out],[in_a,in_b],ownership_confirmed=True,plan_hash='retry')['duplicate'])

    def test_multiple_withdrawals_to_one_deposit_is_supported(self):
        out_a=self.transfer_leg('withdrawal','Cuenta origen A','tramo-r-out-a','2.25',txid_char='1')
        out_b=self.transfer_leg('withdrawal','Cuenta origen B','tramo-r-out-b','3.75',txid_char='2')
        incoming=self.transfer_leg('deposit','Cuenta destino','tramo-r-in','6',txid_char='3')
        plan=self.book.transfer_group_plan([out_a,out_b],[incoming],ownership_confirmed=True)
        self.assertTrue(plan['can_confirm'],plan['issues']);self.assertEqual(plan['outgoing_total'],plan['incoming_total'])
        self.book.confirm_transfer_group([out_a,out_b],[incoming],ownership_confirmed=True,plan_hash=plan['plan_hash'])
        group=self.book.summary()['transfer_groups'][0]
        self.assertEqual({x['id'] for x in group['outgoing']},{out_a,out_b});self.assertEqual(len(group['incoming']),1)

    def test_transfer_group_rejects_unexplained_decimal_network_asset_basis_and_shape(self):
        out=self.transfer_leg('withdrawal','Cuenta origen','tramo-check-out','0.3',txid_char='4')
        in_a=self.transfer_leg('deposit','Cuenta destino','tramo-check-a','0.1',txid_char='5')
        in_b=self.transfer_leg('deposit','Cuenta destino','tramo-check-b','0.200000000000000000000000000001',txid_char='6')
        plan=self.book.transfer_group_plan([out],[in_a,in_b],ownership_confirmed=True)
        self.assertFalse(plan['can_confirm']);self.assertTrue(any('no coincide exactamente' in issue for issue in plan['issues']))
        polygon=self.transfer_leg('deposit','Cuenta destino','tramo-check-network','0.2',network='polygon',txid_char='7')
        plan=self.book.transfer_group_plan([out],[in_a,polygon],ownership_confirmed=True)
        self.assertFalse(plan['can_confirm']);self.assertTrue(any('misma red' in issue for issue in plan['issues']))
        btc=self.transfer_leg('deposit','Cuenta destino','tramo-check-asset','0.2',asset='BTC',txid_char='8')
        plan=self.book.transfer_group_plan([out],[in_a,btc],ownership_confirmed=True)
        self.assertFalse(plan['can_confirm']);self.assertTrue(any('mismo activo' in issue for issue in plan['issues']))
        gross=self.transfer_leg('deposit','Cuenta destino','tramo-check-basis','0.2',basis='gross',txid_char='9')
        plan=self.book.transfer_group_plan([out],[in_a,gross],ownership_confirmed=True)
        self.assertFalse(plan['can_confirm']);self.assertTrue(any('misma base' in issue for issue in plan['issues']))
        self.assertFalse(self.book.transfer_group_plan([out],[in_a],ownership_confirmed=True)['can_confirm'])
        self.assertFalse(self.book.transfer_group_plan([out,out],[in_a,in_b],ownership_confirmed=True)['can_confirm'])

    def test_transfer_group_stale_plan_rollback_and_retry(self):
        out=self.transfer_leg('withdrawal','Cuenta origen','tramo-atomic-out','10',txid_char='a')
        in_a=self.transfer_leg('deposit','Cuenta destino','tramo-atomic-a','4',txid_char='b')
        in_b=self.transfer_leg('deposit','Cuenta destino','tramo-atomic-b','6',txid_char='c')
        stale=self.book.transfer_group_plan([out],[in_a,in_b],ownership_confirmed=True)
        self.assertTrue(stale['can_confirm'])
        self.confirm(self.upload(extra='Cambio de estado ajeno al grupo'),review(trade_id='tramo-atomic-state-change'))
        with self.assertRaises(ValueError):self.book.confirm_transfer_group([out],[in_a,in_b],ownership_confirmed=True,plan_hash=stale['plan_hash'])
        self.assertEqual(self.book.summary()['transfer_groups'],[])
        plan=self.book.transfer_group_plan([out],[in_a,in_b],ownership_confirmed=True)
        save=self.book._save_transfer_group
        def fail_after_write(*args):save(*args);raise ValueError('synthetic failure after group legs insert')
        with patch.object(self.book,'_save_transfer_group',side_effect=fail_after_write):
            with self.assertRaisesRegex(ValueError,'after group legs insert'):
                self.book.confirm_transfer_group([out],[in_a,in_b],ownership_confirmed=True,plan_hash=plan['plan_hash'])
        self.assertEqual(self.book.summary()['transfer_groups'],[])
        self.assertEqual(self.book.summary()['pending_transfer_operations'],3)
        plan=self.book.transfer_group_plan([out],[in_a,in_b],ownership_confirmed=True)
        self.book.confirm_transfer_group([out],[in_a,in_b],ownership_confirmed=True,plan_hash=plan['plan_hash'])
        self.assertEqual(len(self.book.summary()['transfer_groups']),1)


class CryptoHttpTests(unittest.TestCase):
    setUp=test_intake.LocalHttpTests.setUp
    tearDown=test_intake.LocalHttpTests.tearDown
    request=test_intake.LocalHttpTests.request

    def test_real_ocr_capture_review_plan_confirm_and_registry_http(self):
        raw,_=capture();doc=self.request('/api/upload',raw,raw=True)
        from urllib.request import urlopen
        with urlopen(self.url+'/api/documents/'+doc['id']+'/image') as image:
            self.assertEqual(image.headers['Content-Type'],'image/png');self.assertEqual(image.read(),raw)
        from finanzas.intake import analyze
        from finanzas.imaging import LocalOcr
        reviewed=analyze(raw,engine=LocalOcr())
        self.assertEqual(reviewed['format'],'image')
        p=self.request('/api/documents/'+doc['id']+'/crypto-plan');self.assertFalse(p['can_confirm'])
        p=self.request('/api/documents/'+doc['id']+'/crypto-plan',dict(revision=1,review=review()))
        self.assertTrue(p['can_confirm'],p['issues'])
        self.request('/api/documents/'+doc['id']+'/crypto-confirm',dict(revision=1,review=review(),plan_hash=p['plan_hash']))
        registry=self.request('/api/crypto');self.assertEqual(registry['documents'],1);self.assertEqual(len(registry['operations']),1)
        self.assertEqual(self.request('/api/book')['documents'],0)

    def test_wallet_identification_is_explicit_versioned_and_not_catalog_institution(self):
        raw=picture(['Aplicación propia ficticia','Tipo: Withdrawal','Amount: 1.25 USDT','Network: Ethereum','Transaction hash: '+'a'*64,'Status: Completed'])
        doc=self.request('/api/upload',raw,raw=True)
        catalog=self.request('/api/state')['catalog'];self.assertNotIn('wallet',{i['key'] for i in catalog['institutions']})
        with self.assertRaises(HTTPError) as bypass:self.request('/api/documents/'+doc['id']+'/reprocess',dict(revision=1,institution='wallet'))
        self.assertEqual(bypass.exception.code,400)
        self.assertIsNone(self.request('/api/documents/'+doc['id'])['result']['institution'])
        identified=self.request('/api/documents/'+doc['id']+'/wallet-identify',dict(revision=1,acknowledged=True))
        self.assertEqual(identified['result']['institution'],'wallet');self.assertEqual(identified['revision'],2)
        with self.assertRaises(Exception):self.request('/api/documents/'+doc['id']+'/wallet-identify',dict(revision=1,acknowledged=True))

    def test_deposit_withdrawal_and_transfer_plan_confirmation_over_http_with_synthetic_ocr(self):
        def upload(platform,kind,event,account,fee):
            lines=[platform,'Type: '+kind,'Transaction ID: platform-'+event,'Event ID: '+event,'TXID: '+'b'*64,
                'Network: Ethereum','Amount: 10 USDT','Fee: '+fee+' USDT','Time: 2026-01-06 12:00:00','Status: Completed']
            raw=picture(lines)
            with Inbox(Path(self.tmp.name)/'inbox.db') as inbox:return inbox.upload(raw,'CAPTURA FICTICIA.png',engine=FixedEngine(evidence(lines)))
        outgoing=upload('BingX','Withdrawal','row-out','Cuenta origen','0.1')
        incoming=upload('Pionex','Deposit','row-in','Cuenta destino','0.2')
        out_review=transfer_review('withdrawal','Cuenta origen','row-out',transaction_id='platform-row-out',fee_amount='0.1',fee_asset='USDT')
        in_review=transfer_review('deposit','Cuenta destino','row-in',transaction_id='platform-row-in',fee_amount='0.2',fee_asset='USDT')
        for doc,review in ((outgoing,out_review),(incoming,in_review)):
            plan=self.request('/api/documents/'+doc['id']+'/crypto-plan',dict(revision=1,review=review))
            self.assertTrue(plan['can_confirm'],plan['issues'])
            self.request('/api/documents/'+doc['id']+'/crypto-confirm',dict(revision=1,review=review,plan_hash=plan['plan_hash']))
        registry=self.request('/api/crypto');self.assertEqual(registry['pending_transfer_operations'],2)
        ids={op['kind']:op['id'] for op in registry['operations']}
        plan=self.request('/api/crypto/transfers/plan',dict(outgoing_id=ids['withdrawal'],incoming_id=ids['deposit'],ownership_confirmed=True))
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.request('/api/crypto/transfers/confirm',dict(outgoing_id=ids['withdrawal'],incoming_id=ids['deposit'],ownership_confirmed=True,plan_hash=plan['plan_hash']))
        registry=self.request('/api/crypto');self.assertEqual(registry['pending_transfer_operations'],0);self.assertEqual(len(registry['transfers']),1)
        self.assertEqual({x['recorded_change'] for x in registry['external_asset_changes']},{'-0.1','-0.2'})

    def test_explicit_fee_reconciliation_and_internal_transfer_without_txid_over_http(self):
        def create(kind,event,account,amount,*,txid,reference=None,sent=None,received=None,basis='net',treatment='separate',fee=None,payer=None):
            lines=['BingX' if kind=='withdrawal' else 'Pionex','Type: '+kind.title(),'Transaction ID: platform-'+event,'Event ID: '+event,
                'Network: Ethereum','Amount: '+amount+' USDT','Time: 2026-01-06 12:00:00','Status: Completed']
            if txid:lines.append('TXID: '+txid*64)
            raw=picture(lines)
            with Inbox(Path(self.tmp.name)/'inbox.db') as inbox:doc=inbox.upload(raw,'FICTICIO '+event+'.png',engine=FixedEngine(evidence(lines)))
            row=transfer_review(kind,account,event,principal_amount=amount,txid=(txid*64 if txid else None),transfer_reference=reference,
                amount_sent=sent,amount_received=received,amount_basis=basis,fee_treatment=treatment,fee_amount=fee,
                fee_asset='USDT' if fee is not None else None,fee_payer=payer or ('sender' if kind=='withdrawal' else 'recipient'))
            plan=self.request('/api/documents/'+doc['id']+'/crypto-plan',dict(revision=1,review=row))
            self.assertTrue(plan['can_confirm'],plan['issues'])
            self.request('/api/documents/'+doc['id']+'/crypto-confirm',dict(revision=1,review=row,plan_hash=plan['plan_hash']))
            return plan['operation_id']
        out=create('withdrawal','http-fee-out','Cuenta origen','10',txid='a',sent='10',received='9.9',basis='gross',treatment='included',fee='0.1',payer='sender')
        incoming=create('deposit','http-fee-in','Cuenta destino','9.9',txid='a',sent='10',received='9.9')
        plan=self.request('/api/crypto/transfers/plan',dict(outgoing_id=out,incoming_id=incoming,ownership_confirmed=True))
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.request('/api/crypto/transfers/confirm',dict(outgoing_id=out,incoming_id=incoming,ownership_confirmed=True,plan_hash=plan['plan_hash']))
        int_out=create('withdrawal','http-internal-out','Cuenta interna A','5',txid=None,reference='REF-HTTP-INTERNAL')
        int_in=create('deposit','http-internal-in','Cuenta interna B','5',txid=None,reference='REF-HTTP-INTERNAL')
        registry=self.request('/api/crypto');self.assertEqual(registry['transfer_suggestions'],[])
        internal_plan=self.request('/api/crypto/transfers/plan',dict(outgoing_id=int_out,incoming_id=int_in,ownership_confirmed=True))
        self.assertTrue(internal_plan['can_confirm'],internal_plan['issues'])
        self.request('/api/crypto/transfers/confirm',dict(outgoing_id=int_out,incoming_id=int_in,ownership_confirmed=True,plan_hash=internal_plan['plan_hash']))
        registry=self.request('/api/crypto')
        self.assertEqual(len(registry['transfers']),2);self.assertEqual(registry['pending_transfer_operations'],0)
        self.assertEqual(sum((Decimal(row['recorded_change']) for row in registry['external_asset_changes']),Decimal(0)),Decimal('-0.1'))

    def test_transfer_group_plan_confirmation_and_idempotent_retry_over_http(self):
        operations=[]
        for platform,kind,event,account,amount,txid in (
            ('BingX','Withdrawal','http-group-out','Cuenta origen','10','a'),
            ('Pionex','Deposit','http-group-in-a','Cuenta destino','4','b'),
            ('Pionex','Deposit','http-group-in-b','Cuenta destino','6','c')):
            lines=[platform,'Type: '+kind,'Transaction ID: platform-'+event,'Event ID: '+event,'TXID: '+txid*64,
                'Network: Ethereum','Amount: '+amount+' USDT','Fee: 0.01 USDT','Time: 2026-01-06 12:00:00','Status: Completed']
            raw=picture(lines)
            with Inbox(Path(self.tmp.name)/'inbox.db') as inbox:doc=inbox.upload(raw,'CAPTURA FICTICIA '+event+'.png',engine=FixedEngine(evidence(lines)))
            reviewed=transfer_review('withdrawal' if kind=='Withdrawal' else 'deposit',account,event,
                transaction_id='platform-'+event,principal_amount=amount,txid=txid*64,fee_amount='0.01',fee_asset='USDT')
            plan=self.request('/api/documents/'+doc['id']+'/crypto-plan',dict(revision=1,review=reviewed))
            self.assertTrue(plan['can_confirm'],plan['issues'])
            self.request('/api/documents/'+doc['id']+'/crypto-confirm',dict(revision=1,review=reviewed,plan_hash=plan['plan_hash']))
            operations.append(plan['operation_id'])
        registry=self.request('/api/crypto');self.assertEqual(registry['transfer_groups'],[]);self.assertEqual(registry['transfer_suggestions'],[])
        body=dict(outgoing_ids=[operations[0]],incoming_ids=operations[1:],ownership_confirmed=True)
        plan=self.request('/api/crypto/transfers/group-plan',body)
        self.assertTrue(plan['can_confirm'],plan['issues']);self.assertEqual(plan['outgoing_total'],plan['incoming_total'])
        body['plan_hash']=plan['plan_hash']
        confirmation=self.request('/api/crypto/transfers/group-confirm',body)
        self.assertFalse(confirmation['duplicate'])
        retry=self.request('/api/crypto/transfers/group-confirm',body)
        self.assertTrue(retry['duplicate'])
        registry=self.request('/api/crypto')
        self.assertEqual(len(registry['transfer_groups']),1);self.assertEqual(registry['pending_transfer_operations'],0)
        self.assertEqual(len(registry['transfer_groups'][0]['incoming']),2)
        self.assertTrue(all(leg['txid'] and leg['occurred_at'] and leg['sources'] for leg in registry['transfer_groups'][0]['outgoing']+registry['transfer_groups'][0]['incoming']))

    def test_ambiguous_transfer_matches_remain_pending_over_http(self):
        operations=[]
        for platform,kind,event,account in (('BingX','Withdrawal','http-out-a','Cuenta A'),('BingX','Withdrawal','http-out-b','Cuenta B'),('Pionex','Deposit','http-in','Cuenta C')):
            lines=[platform,'Type: '+kind,'Transaction ID: platform-'+event,'Event ID: '+event,'TXID: '+'e'*64,
                'Network: Ethereum','Amount: 4 USDT','Time: 2026-01-06 12:00:00','Status: Completed']
            raw=picture(lines)
            with Inbox(Path(self.tmp.name)/'inbox.db') as inbox:doc=inbox.upload(raw,'CAPTURA FICTICIA '+event+'.png',engine=FixedEngine(evidence(lines)))
            review=transfer_review('withdrawal' if kind=='Withdrawal' else 'deposit',account,event,transaction_id='platform-'+event,txid='e'*64)
            plan=self.request('/api/documents/'+doc['id']+'/crypto-plan',dict(revision=1,review=review))
            self.assertTrue(plan['can_confirm'],plan['issues'])
            self.request('/api/documents/'+doc['id']+'/crypto-confirm',dict(revision=1,review=review,plan_hash=plan['plan_hash']))
            operations.append((event,plan['operation_id']))
        registry=self.request('/api/crypto')
        self.assertEqual(registry['transfer_suggestions'],[]);self.assertEqual(registry['pending_transfer_operations'],3)
        self.assertTrue(all('Varios candidatos' in x['reason'] for x in registry['pending_transfer_details']))
        out=next(identifier for event,identifier in operations if event=='http-out-a');incoming=next(identifier for event,identifier in operations if event=='http-in')
        plan=self.request('/api/crypto/transfers/plan',dict(outgoing_id=out,incoming_id=incoming,ownership_confirmed=True))
        self.assertFalse(plan['can_confirm']);self.assertTrue(any('ambigua' in x for x in plan['issues']))

    def test_wallet_identification_and_crypto_confirmation_http_with_synthetic_ocr(self):
        lines=['Cold storage','Type: Withdrawal','Transaction ID: wallet-op-001','Event ID: wallet-row-001','TXID: '+'c'*64,
            'Network: Ethereum','Amount: 1.25 BTC','Time: 2026-01-06 12:00:00','Status: Completed']
        raw=picture(lines)
        with Inbox(Path(self.tmp.name)/'inbox.db') as inbox:doc=inbox.upload(raw,'WALLET FICTICIA.png',engine=FixedEngine(evidence(lines)))
        from unittest.mock import patch
        with patch('finanzas.imaging.LocalOcr',return_value=FixedEngine(evidence(lines))):
            identified=self.request('/api/documents/'+doc['id']+'/wallet-identify',dict(revision=1,acknowledged=True))
        self.assertEqual(identified['result']['institution'],'wallet')
        review=transfer_review('withdrawal','cold wallet','wallet-row-001',transaction_id='wallet-op-001',asset='BTC',principal_amount='1.25',fee_amount=None,fee_asset=None)
        plan=self.request('/api/documents/'+doc['id']+'/crypto-plan',dict(revision=2,review=review))
        self.assertTrue(plan['can_confirm'],plan['issues'])
        self.request('/api/documents/'+doc['id']+'/crypto-confirm',dict(revision=2,review=review,plan_hash=plan['plan_hash']))
        self.assertEqual(self.request('/api/crypto')['operations'][0]['platform'],'wallet')


if __name__=='__main__':unittest.main()
