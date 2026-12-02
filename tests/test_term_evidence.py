import unittest
from datetime import date

from finanzas.term_evidence import document_term_observation


class TermEvidenceTests(unittest.TestCase):
    def test_unknown_conditions_and_yield_remain_unknown(self):
        row=document_term_observation({'annual_rate':None,'cap':None},as_of=date(2026,1,31),
            source_document='fixture',source_page=2,source_line=4)
        self.assertIsNone(row['terms_effective_from'])
        self.assertIsNone(row['terms_effective_to'])
        self.assertEqual(row['projected_yield_status'],'not_reported')
        self.assertIsNone(row['realized_yield'])
        self.assertIsNone(row['reinvested_amount'])
        self.assertEqual(row['reinvestment_status'],'not_confirmed')

    def test_requires_document_locator(self):
        with self.assertRaisesRegex(ValueError,'Localizador'):
            document_term_observation({},as_of=date(2026,1,31),source_document='fixture',source_page=0,source_line=1)

    def test_reversed_reported_dates_are_preserved_but_not_asserted_as_effective(self):
        row=document_term_observation({},as_of=date(2026,1,31),source_document='fixture',source_page=1,
            source_line=1,effective_from=date(2026,2,1),effective_to=date(2026,1,1))
        self.assertEqual(row['terms_period_status'],'contradictory_reported_dates')
        self.assertEqual(row['reported_date_from'],'2026-02-01')
        self.assertIsNone(row['terms_effective_from'])


if __name__=='__main__':
    unittest.main()
