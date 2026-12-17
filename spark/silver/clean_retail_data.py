import os
import sys
from pathlib import Path

# Get the project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]
# Add project root to Python's import path
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
from ingestion.postgres.db_connection import engine

from dotenv import load_dotenv
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    when,
    trim,
    upper,
    current_timestamp
)

# Configure Python for Spark workers
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

# Load database credentials
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Create Spark session
spark = SparkSession.builder \
    .appName("Retail Silver Layer") \
    .master("local[2]") \
    .config("spark.driver.memory", "4g") \
    .config("spark.executor.memory", "4g") \
    .config("spark.sql.shuffle.partitions", "8") \
    .config("spark.default.parallelism", "8") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.driver.maxResultSize", "1g") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

# Read Bronze data from PostgreSQL using Python
print("Reading Bronze data from PostgreSQL...")

# Read PostgreSQL data in smaller batches
print("Reading Bronze data in batches...")

chunks = pd.read_sql_query(
    "SELECT * FROM bronze_retail_transactions",
    engine,
    chunksize=50000
)

spark_dfs = []

for chunk in chunks:
    spark_dfs.append(spark.createDataFrame(chunk))

bronze_df = spark_dfs[0]

for df in spark_dfs[1:]:
    bronze_df = bronze_df.unionByName(df)

print("Bronze data loaded into Spark:", bronze_df.count())

print("Bronze data successfully loaded into Spark!")
bronze_df.show(5)

bronze_df = bronze_df.repartition(8)

# Remove exact duplicate transactions
silver_df = bronze_df.dropDuplicates([
    "invoice",
    "stock_code",
    "description",
    "quantity",
    "invoice_date",
    "price",
    "customer_id",
    "country"
])

# Clean text columns
silver_df = (
    silver_df
    .withColumn("stock_code", upper(trim(col("stock_code"))))
    .withColumn("country", trim(col("country")))
    .withColumn(
        "description",
        when(
            col("description").isNull(),
            "UNKNOWN"
        ).otherwise(trim(col("description")))
    )
)

# Identify returns
silver_df = silver_df.withColumn(
    "is_return",
    when(col("quantity") < 0, True).otherwise(False)
)

# Identify invalid prices
silver_df = silver_df.withColumn(
    "price_quality",
    when(col("price") < 0, "INVALID")
    .when(col("price") == 0, "ZERO_PRICE")
    .otherwise("VALID")
)

# Calculate transaction value
silver_df = silver_df.withColumn(
    "sales_amount",
    col("quantity") * col("price")
)

# Add processing timestamp
silver_df = silver_df.withColumn(
    "processed_at",
    current_timestamp()
)

# Save Silver data as Parquet
output_path = PROJECT_ROOT / "data" / "processed" / "silver" / "retail_transactions"

# Convert processed Spark data to Pandas
print("Converting Silver data to Pandas...")

silver_pdf = silver_df.toPandas()

# Save as Parquet using PyArrow
print("Writing Silver data to Parquet...")

output_path.mkdir(parents=True, exist_ok=True)

silver_pdf.to_parquet(
    output_path / "retail_transactions.parquet",
    engine="pyarrow",
    index=False
)

print("Silver Parquet file saved successfully!")
print("Silver records:", len(silver_pdf))

# Display results
print("\nSILVER LAYER SUMMARY")
print("Original records:", bronze_df.count())
print("Cleaned records:", silver_df.count())

print("\nReturn transactions:")
silver_df.filter(col("is_return") == True).count()

print("\nSample Silver records:")
silver_df.show(10, truncate=False)

print("\nSilver data saved to:", output_path)

spark.stop()