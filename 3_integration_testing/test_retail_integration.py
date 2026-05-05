import os
import sys
import tempfile
import unittest

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "1_code")))

from retail_system import Product, RetailDatabase


class TestRetailIntegration(unittest.TestCase):
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(delete=False)
        self.temp_db.close()
        self.db = RetailDatabase(self.temp_db.name)

    def tearDown(self):
        os.remove(self.temp_db.name)

    def test_inventory_sale_report_workflow(self):
        self.db.add_product(Product("I100", "Integrated Mouse", "Electronics", 20.00, 10))
        self.db.add_product(Product("I200", "Integrated Cable", "Electronics", 5.00, 20))

        self.db.process_sale("I100", 2)
        self.db.process_sale("I200", 4)

        mouse = self.db.get_product("I100")
        cable = self.db.get_product("I200")
        report = self.db.sales_report()

        self.assertEqual(mouse.quantity, 8)
        self.assertEqual(cable.quantity, 16)

        report_dict = {row[0]: row for row in report}
        self.assertEqual(report_dict["I100"][2], 2)
        self.assertEqual(report_dict["I100"][3], 40.00)
        self.assertEqual(report_dict["I200"][2], 4)
        self.assertEqual(report_dict["I200"][3], 20.00)

    def test_low_stock_report_after_sale(self):
        self.db.add_product(Product("I300", "Low Stock Item", "Home", 12.00, 6))
        self.db.process_sale("I300", 2)
        low_stock = self.db.low_stock_report(5)
        self.assertEqual(len(low_stock), 1)
        self.assertEqual(low_stock[0].sku, "I300")


if __name__ == "__main__":
    unittest.main()
