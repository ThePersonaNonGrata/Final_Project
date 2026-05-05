import os
import sys
import tempfile
import unittest

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "1_code")))

from retail_system import Product, RetailDatabase


class TestRetailServices(unittest.TestCase):
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(delete=False)
        self.temp_db.close()
        self.db = RetailDatabase(self.temp_db.name)

    def tearDown(self):
        os.remove(self.temp_db.name)

    def test_add_and_get_product(self):
        product = Product("T100", "Test Item", "Test", 10.00, 5)
        self.db.add_product(product)
        saved = self.db.get_product("T100")
        self.assertIsNotNone(saved)
        self.assertEqual(saved.name, "Test Item")
        self.assertEqual(saved.quantity, 5)

    def test_process_sale_updates_inventory(self):
        product = Product("T200", "Sale Item", "Test", 15.00, 10)
        self.db.add_product(product)
        total = self.db.process_sale("T200", 3)
        updated = self.db.get_product("T200")
        self.assertEqual(total, 45.00)
        self.assertEqual(updated.quantity, 7)

    def test_process_sale_rejects_not_enough_inventory(self):
        product = Product("T300", "Limited Item", "Test", 5.00, 1)
        self.db.add_product(product)
        with self.assertRaises(ValueError):
            self.db.process_sale("T300", 2)

    def test_negative_price_rejected(self):
        with self.assertRaises(ValueError):
            self.db.add_product(Product("T400", "Bad Price", "Test", -1.00, 5))


if __name__ == "__main__":
    unittest.main()
