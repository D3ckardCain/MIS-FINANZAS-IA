import unittest

from finanzas.intake import analyze
from tests.test_book_plata_image import image_fixture
from tests.test_images import FixedEngine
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
        debit=result['views']['debit']['data']
        self.assertNotIn('investment_accounts',debit)
        self.assertNotIn('products',debit)
        self.assertEqual(len(debit['rows']),2)

    def test_multiple_savings_image_preview_keeps_account_views_separate(self):
        pages=[page.replace('01 may 2026','30 abr 2026') for page in source_multiple_savings()[:3]]
        content,evidence=image_fixture(pages=pages)
        result=analyze(content,engine=FixedEngine(evidence))
        data=result['views']['investments']['data']
        self.assertNotIn('summary',data)
        self.assertNotIn('rows',data)
        self.assertEqual([product['summary']['final'] for product in data['products']],['120.80','61.00'])
        self.assertEqual([len(product['rows']) for product in data['products']],[4,2])
        self.assertEqual(data['aggregate']['final'],'181.80')
        self.assertTrue(data['evidence']['lines'])
        debit=result['views']['debit']['data']
        self.assertNotIn('investment_accounts',debit)
        self.assertNotIn('products',debit)
        self.assertEqual(len(debit['rows']),2)


if __name__=='__main__':unittest.main()

