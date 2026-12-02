import unittest
from datetime import date
from decimal import Decimal as D

from finanzas.rate_conditions import (
    PUBLISHED_CONDITIONS, find_published_condition, published_conditions,
)


def find(**overrides):
    values=dict(product_id='supertasas_empresarial',customer_segment='persona_moral',
        operation_date=date(2026,4,15),amount=D('100'),client_total_balance=D('100'),
        term_days=364,payout_mode='source_unspecified')
    values.update(overrides)
    return find_published_condition(**values)


class HistoricalRateConditionsTests(unittest.TestCase):
    def test_official_card_is_dated_segmented_and_has_no_network_dependency(self):
        data=published_conditions();self.assertEqual(len(data['conditions']),12)
        self.assertEqual(data['source_calculated_on'],'2026-04-01')
        self.assertTrue(all(row['valid_from']=='2026-04-01' and row['valid_to']=='2026-04-30' for row in data['conditions']))
        self.assertEqual({row['customer_segment'] for row in data['conditions']},{'persona_moral','persona_fisica'})
        self.assertTrue(all(row['source_page']==(15 if row['customer_segment']=='persona_fisica' else 16) for row in data['conditions']))
        self.assertTrue(all(row['source_url'].startswith('https://') for row in data['conditions']))

    def test_selects_exact_term_and_interest_payout_mode(self):
        unspecified=find();every_28=find(payout_mode='every_28_days')
        self.assertEqual(unspecified.annual_rate,D('9.00'))
        self.assertEqual(every_28.annual_rate,D('8.40'))
        self.assertEqual(every_28.gat_nominal,D('8.73'))
        self.assertEqual(find(term_days=182).annual_rate,D('8.20'))
        self.assertEqual(find(term_days=91).annual_rate,D('7.60'))
        self.assertEqual(find(term_days=28).annual_rate,D('7.00'))
        self.assertEqual(find(term_days=None,payout_mode='on_demand').annual_rate,D('6.90'))

    def test_does_not_infer_maturity_payment_when_source_omits_frequency(self):
        self.assertIsNone(find(payout_mode='maturity'))
        self.assertEqual(find().payout_mode,'source_unspecified')

    def test_wrong_segment_term_or_expired_date_has_no_fallback(self):
        self.assertIsNone(find(customer_segment='persona_fisica'))
        self.assertIsNone(find(term_days=90))
        self.assertIsNone(find(operation_date=date(2026,5,1)))
        self.assertIsNone(find(operation_date=date(2025,4,15)))

    def test_minimum_and_client_level_cap_require_exact_confirmed_decimal_balance(self):
        self.assertIsNone(find(amount=D('0.99')))
        self.assertIsNone(find(amount=D('1'),client_total_balance=D('8000000.01')))
        self.assertEqual(find(amount=D('1'),client_total_balance=D('8000000')).annual_rate,D('9.00'))
        with self.assertRaisesRegex(ValueError,'Saldo total'):
            find(client_total_balance=None)

    def test_rejects_float_and_missing_operation_date(self):
        with self.assertRaisesRegex(ValueError,'Decimal'):
            find(amount=100.0)
        with self.assertRaisesRegex(ValueError,'Fecha'):
            find(operation_date=None)

    def test_personal_and_business_segments_are_separate_and_keep_commission_caveat(self):
        personal=find(product_id='supertasas_personal',customer_segment='persona_fisica',
            client_total_balance=D('5000000'))
        self.assertEqual(personal.max_balance_per_client,D('5000000'))
        self.assertIn('corresponsales',personal.commission_conditions)
        self.assertIsNone(find(product_id='supertasas_personal',customer_segment='persona_fisica',
            client_total_balance=D('5000000.01')))
        self.assertIsNone(find(product_id='supertasas_empresarial',customer_segment='persona_fisica'))

if __name__=='__main__':
    unittest.main()
