Data Collection / ETL - README4

How to run the data migration script:

1. Open a terminal or command prompt.
2. Go into this folder:
   cd 4_data_collection
3. Run:
   python migrate_sample_data.py

What the script does:
- Extracts sample old retail product records.
- Cleans names, categories, SKUs, prices, and quantities.
- Removes duplicate SKUs.
- Loads the cleaned records into migrated_products.csv.
