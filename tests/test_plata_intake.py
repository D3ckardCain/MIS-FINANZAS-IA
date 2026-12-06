import unittest

from finanzas.intake import analyze
from tests.test_openbank import synthetic_pdf
from tests.test_plata import source_multiple_savings


class PlataIntakeTests(unittest.TestCase):
    def test_multiple_savings_views_keep_each_account_summary_with_its_rows(self):
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source_multiple_savings()]
        result=analyze(synthetic_pdf([page.replace('−','-') for page in pages]))
        data=result['views']['investments']['data']
        self.assertNotIn('summary',data)
        self.assertNotIn('rows',data)
        self.assertEqual(len(data['products']),2)
        products=data['products']
        self.assertEqual([product['product_name'] for product in products],['Ahorro Flexible','Ahorro Flexible'])
        self.assertEqual([product['summary']['final'] for product in products],['120.80','61.00'])
        self.assertEqual([len(product['rows']) for product in products],[4,2])
        self.assertEqual(data['aggregate']['final'],'181.80')


if __name__=='__main__':unittest.main()
