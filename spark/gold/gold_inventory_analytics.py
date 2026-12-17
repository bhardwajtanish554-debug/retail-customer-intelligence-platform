import sys
import pandas as pd
from pathlib import Path

# Project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

# Import PostgreSQL connection
from ingestion.postgres.db_connection import engine

# Gold output directory
GOLD_PATH = PROJECT_ROOT / "data" / "processed" / "gold"
GOLD_PATH.mkdir(parents=True, exist_ok=True)

print("Reading inventory data from PostgreSQL...")

# Read inventory and product information
query = """
SELECT
    i.inventory_id,
    i.stock_code,
    p.description,
    i.warehouse_location,
    i.available_quantity,
    i.reorder_level,
    i.last_updated
FROM inventory i
JOIN products p
    ON i.stock_code = p.stock_code;
"""

df = pd.read_sql_query(query, engine)

print("Inventory records:", len(df))

# Classify inventory status
print("\nClassifying inventory...")

df["inventory_status"] = "Healthy Stock"

df.loc[
    df["available_quantity"] == 0,
    "inventory_status"
] = "Critical Stock"

df.loc[
    (df["available_quantity"] > 0) &
    (df["available_quantity"] <= df["reorder_level"]),
    "inventory_status"
] = "Reorder Required"

# Calculate stock shortage
df["stock_shortage"] = (
    df["reorder_level"] - df["available_quantity"]
).clip(lower=0)

# Recommended reorder quantity:
# Target stock = 2 times the reorder level
df["recommended_reorder_quantity"] = (
    2 * df["reorder_level"] - df["available_quantity"]
).clip(lower=0)

# Save Gold dataset
output_file = GOLD_PATH / "gold_inventory_analytics.parquet"

df.to_parquet(
    output_file,
    engine="pyarrow",
    index=False
)

print("\nInventory Analytics Summary:")
print(df["inventory_status"].value_counts())

print("\nInventory Preview:")
print(df.head(10))

print("\nGold Inventory Analytics saved successfully!")