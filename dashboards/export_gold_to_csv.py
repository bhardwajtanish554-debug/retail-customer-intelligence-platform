import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

GOLD_PATH = PROJECT_ROOT / "data" / "processed" / "gold"
CSV_PATH = PROJECT_ROOT / "dashboards" / "powerbi_data"

CSV_PATH.mkdir(parents=True, exist_ok=True)

files = [
    "gold_monthly_sales",
    "gold_product_performance",
    "gold_customer_analytics",
    "gold_inventory_analytics"
]

for filename in files:

    print(f"\nExporting {filename}...")

    df = pd.read_parquet(GOLD_PATH / f"{filename}.parquet")

    df.to_csv(
        CSV_PATH / f"{filename}.csv",
        index=False
    )

    print("Records exported:", len(df))

print("\nAll Gold datasets exported successfully!")