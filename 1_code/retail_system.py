"""
Retail Information System Demo
Project: Retail System Implementation
Author: Yamil Diaz

This is a small command-line retail system demo built with Python and SQLite.
It demonstrates inventory management, sales processing, reporting, data validation,
logging, error handling, and simple automated database setup.
"""

import csv
import logging
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple


DB_NAME = "retail_system.db"
LOG_NAME = "retail_system.log"


logging.basicConfig(
    filename=LOG_NAME,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


@dataclass
class Product:
    sku: str
    name: str
    category: str
    price: float
    quantity: int


class RetailDatabase:
    def __init__(self, db_path: str = DB_NAME):
        self.db_path = db_path
        self.create_tables()

    def connect(self):
        return sqlite3.connect(self.db_path)

    def create_tables(self) -> None:
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    sku TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    price REAL NOT NULL CHECK(price >= 0),
                    quantity INTEGER NOT NULL CHECK(quantity >= 0)
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS sales (
                    sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sku TEXT NOT NULL,
                    quantity_sold INTEGER NOT NULL CHECK(quantity_sold > 0),
                    total_amount REAL NOT NULL CHECK(total_amount >= 0),
                    sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (sku) REFERENCES products(sku)
                )
            """)
            conn.commit()

    def add_product(self, product: Product) -> None:
        if product.price < 0:
            raise ValueError("Product price cannot be negative.")
        if product.quantity < 0:
            raise ValueError("Product quantity cannot be negative.")
        with self.connect() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO products (sku, name, category, price, quantity)
                VALUES (?, ?, ?, ?, ?)
            """, (product.sku, product.name, product.category, product.price, product.quantity))
            conn.commit()
        logging.info("Product added or updated: %s", product.sku)

    def get_product(self, sku: str) -> Optional[Product]:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT sku, name, category, price, quantity FROM products WHERE sku = ?",
                (sku,)
            ).fetchone()
        if not row:
            return None
        return Product(*row)

    def list_products(self) -> List[Product]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT sku, name, category, price, quantity FROM products ORDER BY name"
            ).fetchall()
        return [Product(*row) for row in rows]

    def process_sale(self, sku: str, quantity_sold: int) -> float:
        if quantity_sold <= 0:
            raise ValueError("Sale quantity must be greater than zero.")

        product = self.get_product(sku)
        if product is None:
            raise ValueError("Product not found.")
        if product.quantity < quantity_sold:
            raise ValueError("Not enough inventory for this sale.")

        total = round(product.price * quantity_sold, 2)

        with self.connect() as conn:
            conn.execute(
                "UPDATE products SET quantity = quantity - ? WHERE sku = ?",
                (quantity_sold, sku)
            )
            conn.execute("""
                INSERT INTO sales (sku, quantity_sold, total_amount)
                VALUES (?, ?, ?)
            """, (sku, quantity_sold, total))
            conn.commit()

        logging.info("Sale processed: SKU=%s Quantity=%s Total=%s", sku, quantity_sold, total)
        return total

    def sales_report(self) -> List[Tuple[str, str, int, float]]:
        with self.connect() as conn:
            rows = conn.execute("""
                SELECT p.sku, p.name, COALESCE(SUM(s.quantity_sold), 0) AS units_sold,
                       COALESCE(SUM(s.total_amount), 0) AS revenue
                FROM products p
                LEFT JOIN sales s ON p.sku = s.sku
                GROUP BY p.sku, p.name
                ORDER BY revenue DESC
            """).fetchall()
        return rows

    def low_stock_report(self, threshold: int = 5) -> List[Product]:
        with self.connect() as conn:
            rows = conn.execute("""
                SELECT sku, name, category, price, quantity
                FROM products
                WHERE quantity <= ?
                ORDER BY quantity ASC
            """, (threshold,)).fetchall()
        return [Product(*row) for row in rows]

    def import_products_from_csv(self, csv_path: str) -> int:
        path = Path(csv_path)
        if not path.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_path}")

        imported = 0
        with path.open(newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            required_fields = {"sku", "name", "category", "price", "quantity"}
            if not required_fields.issubset(reader.fieldnames or []):
                raise ValueError("CSV file is missing required fields.")

            for row in reader:
                product = Product(
                    sku=row["sku"].strip(),
                    name=row["name"].strip(),
                    category=row["category"].strip(),
                    price=float(row["price"]),
                    quantity=int(row["quantity"])
                )
                self.add_product(product)
                imported += 1

        logging.info("Imported %s products from CSV.", imported)
        return imported


def print_products(products: List[Product]) -> None:
    if not products:
        print("No products found.")
        return

    print("\nInventory")
    print("-" * 75)
    print(f"{'SKU':<10}{'Name':<25}{'Category':<15}{'Price':<10}{'Qty':<5}")
    print("-" * 75)
    for p in products:
        print(f"{p.sku:<10}{p.name:<25}{p.category:<15}${p.price:<9.2f}{p.quantity:<5}")


def seed_demo_data(db: RetailDatabase) -> None:
    demo_products = [
        Product("SKU1001", "Wireless Mouse", "Electronics", 19.99, 25),
        Product("SKU1002", "USB-C Cable", "Electronics", 8.99, 40),
        Product("SKU1003", "Notebook", "Office", 3.49, 60),
        Product("SKU1004", "Water Bottle", "Home", 12.50, 8),
        Product("SKU1005", "Desk Lamp", "Home", 24.99, 4),
    ]
    for product in demo_products:
        db.add_product(product)


def main():
    db = RetailDatabase()

    while True:
        print("\nRetail Information System Demo")
        print("1. Seed demo products")
        print("2. Import products from sample_products.csv")
        print("3. View inventory")
        print("4. Process sale")
        print("5. View sales report")
        print("6. View low-stock report")
        print("7. Exit")

        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                seed_demo_data(db)
                print("Demo products added successfully.")

            elif choice == "2":
                count = db.import_products_from_csv("sample_products.csv")
                print(f"Imported {count} products.")

            elif choice == "3":
                print_products(db.list_products())

            elif choice == "4":
                sku = input("Enter product SKU: ").strip()
                quantity = int(input("Enter quantity sold: ").strip())
                total = db.process_sale(sku, quantity)
                print(f"Sale completed. Total: ${total:.2f}")

            elif choice == "5":
                rows = db.sales_report()
                print("\nSales Report")
                print("-" * 70)
                print(f"{'SKU':<10}{'Name':<25}{'Units Sold':<15}{'Revenue':<10}")
                print("-" * 70)
                for sku, name, units, revenue in rows:
                    print(f"{sku:<10}{name:<25}{units:<15}${revenue:<10.2f}")

            elif choice == "6":
                threshold = input("Enter low-stock threshold, or press Enter for 5: ").strip()
                threshold_value = int(threshold) if threshold else 5
                print_products(db.low_stock_report(threshold_value))

            elif choice == "7":
                print("Exiting system.")
                break

            else:
                print("Invalid option. Please choose 1 through 7.")

        except Exception as error:
            logging.error("Error occurred: %s", error)
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
