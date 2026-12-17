import os
import sys

# Configure Python before importing PySpark
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("RetailIntelligencePlatform")
    .master("local[1]")
    .config("spark.pyspark.python", sys.executable)
    .config("spark.python.worker.faulthandler.enabled", "true")
    .getOrCreate()
)

print("Python executable:", sys.executable)
print("Spark version:", spark.version)

data = [(1, "Laptop", 1200), (2, "Mouse", 25)]

df = spark.createDataFrame(data, ["id", "product", "price"])

df.show()

spark.stop()