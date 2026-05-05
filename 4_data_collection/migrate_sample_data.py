"""
Data Migration / ETL Script

This script simulates moving old retail data into a cleaned CSV file.
It extracts raw records, transforms them by cleaning and standardizing values,
and loads the final output into migrated_products.csv.
"""

import csv
from pathlib import Path


RAW_DATA = [
    {"sku": " sku3001 ", "name": " wireless headset ", "category": " electronics ", "price": "49.99", "quantity": "10"},
    {"sku": "SKU3002", "name": "STORE SIGN", "category": "office", "price": "14.50", "quantity": "5"},
    {"sku": "SKU3003", "name": "barcode scanner", "category": "electronics", "price": "89.99", "quantity": "3"},
    {"sku": "SKU3001", "name": "wireless headset", "category": "electronics", "price": "49.99", "quantity": "10"},
]


def clean_record(record):
    return {
        "sku": record["sku"].strip().upper(),
        "name": record["name"].strip().title(),
        "category": record["category"].strip().title(),
        "price": f'{float(record["price"]):.2f}',
        "quantity": str(int(record["quantity"]))
    }


def run_migration(output_file="migrated_products.csv"):
    seen_skus = set()
    cleaned_records = []

    for record in RAW_DATA:
        cleaned = clean_record(record)
        if cleaned["sku"] in seen_skus:
            continue
        seen_skus.add(cleaned["sku"])
        cleaned_records.append(cleaned)

    output_path = Path(output_file)
    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["sku", "name", "category", "price", "quantity"])
        writer.writeheader()
        writer.writerows(cleaned_records)

    print(f"Migration complete. {len(cleaned_records)} records written to {output_path}")


if __name__ == "__main__":
    run_migration()
