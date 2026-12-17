import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

GOLD_PATH = PROJECT_ROOT / "data" / "processed" / "gold"

print("=" * 50)
print("RETAIL DATA QUALITY REPORT")
print("=" * 50)

files = {
    "Monthly Sales": "gold_monthly_sales.parquet",
    "Product Performance": "gold_product_performance.parquet",
    "Customer Analytics": "gold_customer_analytics.parquet",
    "Inventory Analytics": "gold_inventory_analytics.parquet"
}

for dataset_name, filename in files.items():

    file_path = GOLD_PATH / filename

    print(f"\nChecking: {dataset_name}")

    if not file_path.exists():
        print("STATUS: FAILED - File not found")
        continue

    df = pd.read_parquet(file_path)

    print("Records:", len(df))
    print("Columns:", len(df.columns))
    print("Duplicate rows:", df.duplicated().sum())
    print("Missing values:", df.isnull().sum().sum())

    if len(df) > 0 and df.duplicated().sum() == 0:
        print("STATUS: PASSED")
    else:
        print("STATUS: CHECK REQUIRED")

print("\nDATA QUALITY CHECK COMPLETED")