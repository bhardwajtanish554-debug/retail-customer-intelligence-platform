import pandas as pd
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

SILVER_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "silver"
    / "retail_transactions"
    / "retail_transactions.parquet"
)

GOLD_PATH = PROJECT_ROOT / "data" / "processed" / "gold"

GOLD_PATH.mkdir(parents=True, exist_ok=True)

# Read Silver data
print("Reading Silver data...")

df = pd.read_parquet(SILVER_PATH)

print("Silver records:", len(df))
print(df.head())

# =====================================
# GOLD 1: MONTHLY SALES ANALYTICS
# =====================================

print("\nCreating Monthly Sales Analytics...")

# Convert invoice date into datetime
df["invoice_date"] = pd.to_datetime(df["invoice_date"])

# Extract year and month
df["year_month"] = df["invoice_date"].dt.to_period("M").astype(str)

# Exclude cancelled transactions from sales KPIs
sales_df = df[
    (df["quantity"] > 0) &
    (df["price"] > 0)
].copy()

# Aggregate monthly sales
monthly_sales = (
    sales_df.groupby("year_month")
    .agg(
        total_revenue=("sales_amount", "sum"),
        total_orders=("invoice", "nunique"),
        units_sold=("quantity", "sum"),
        unique_customers=("customer_id", "nunique")
    )
    .reset_index()
)

# Calculate average order value
monthly_sales["average_order_value"] = (
    monthly_sales["total_revenue"] /
    monthly_sales["total_orders"]
)

# Calculate month-over-month revenue growth
monthly_sales["revenue_growth_pct"] = (
    monthly_sales["total_revenue"]
    .pct_change() * 100
)

# Save Gold dataset
monthly_sales.to_parquet(
    GOLD_PATH / "gold_monthly_sales.parquet",
    engine="pyarrow",
    index=False
)

print("\nMonthly Sales Analytics:")
print(monthly_sales.head(10))

print("\nMonthly sales dataset saved!")

# =====================================
# GOLD 2: PRODUCT PERFORMANCE
# =====================================

print("\nCreating Product Performance Analytics...")

product_performance = (
    sales_df.groupby(["stock_code", "description"])
    .agg(
        total_quantity_sold=("quantity", "sum"),
        total_revenue=("sales_amount", "sum"),
        total_orders=("invoice", "nunique"),
        average_selling_price=("price", "mean")
    )
    .reset_index()
)

# Rank products by revenue
product_performance = product_performance.sort_values(
    by="total_revenue",
    ascending=False
)

product_performance["revenue_rank"] = (
    product_performance["total_revenue"]
    .rank(method="dense", ascending=False)
    .astype(int)
)

# Save Gold dataset
product_performance.to_parquet(
    GOLD_PATH / "gold_product_performance.parquet",
    engine="pyarrow",
    index=False
)

print("\nTop 10 Products by Revenue:")
print(product_performance.head(10))

print("\nProduct Performance dataset saved!")

print("\nCreating Customer Analytics...")

# Exclude transactions without a customer ID
customer_df = sales_df[sales_df["customer_id"].notna()].copy()

customer_analytics = (
    customer_df.groupby("customer_id")
    .agg(
        total_revenue=("sales_amount", "sum"),
        total_orders=("invoice", "nunique"),
        total_quantity=("quantity", "sum"),
        average_order_value=("sales_amount", "sum"),
        first_purchase=("invoice_date", "min"),
        last_purchase=("invoice_date", "max"),
        country=("country", "last")
    )
    .reset_index()
)

# Calculate average order value
customer_analytics["average_order_value"] = (
    customer_analytics["total_revenue"] /
    customer_analytics["total_orders"]
)

# Rank customers by revenue
customer_analytics = customer_analytics.sort_values(
    by="total_revenue",
    ascending=False
)

customer_analytics["customer_rank"] = (
    customer_analytics["total_revenue"]
    .rank(method="dense", ascending=False)
    .astype(int)
)

# Save Gold dataset
customer_analytics.to_parquet(
    GOLD_PATH / "gold_customer_analytics.parquet",
    engine="pyarrow",
    index=False
)

print("\nTop 10 Customers:")
print(customer_analytics.head(10))

print("\nCustomer Analytics dataset saved!")