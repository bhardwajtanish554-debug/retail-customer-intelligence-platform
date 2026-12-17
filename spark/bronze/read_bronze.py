import os

from dotenv import load_dotenv
from pyspark.sql import SparkSession

# Load database credentials
load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")


# Create Spark Session
spark = (
    SparkSession.builder
    .appName("RetailBronzeToSpark")
    .master("local[*]") #tells where and how execute the application 
    .config(
        "spark.jars.packages",
        "org.postgresql:postgresql:42.7.3" #identifing postgresql JDBC driver
    )
    .getOrCreate()
)

# PostgreSQL connection URL
jdbc_url = (
    f"jdbc:postgresql://{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# Read Bronze table
df = (
    spark.read
    .format("jdbc")
    .option("url", jdbc_url)
    .option("dbtable", "public.bronze_retail_transactions")
    .option("user", DB_USER)
    .option("password", DB_PASSWORD)
    .option("driver", "org.postgresql.Driver")
    .load()
)

# Display results
print("\n========== SPARK DATAFRAME ==========")

print("Total records:", df.count())

print("\n========== SCHEMA ==========")

df.printSchema()

print("\n========== SAMPLE RECORDS ==========")

df.show(10, truncate=False)

# Stop Spark
spark.stop()