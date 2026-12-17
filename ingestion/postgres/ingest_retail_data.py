import pandas as pd
from sqlalchemy import text
from sqlalchemy.types import (
    Text,
    Integer,
    Numeric,
    DateTime
)

from db_connection import engine

#dataset location

FILE_PATH = "data/raw/uci/online_retail_II.xlsx"

# postgresql Bronze table
TABLE_NAME = "bronze_retail_transactions"

def ingest_retail_data():

    print("Starting retail data ingestion...")

    # Read both Excel sheets
    df_2009 = pd.read_excel(
        FILE_PATH,
        sheet_name="Year 2009-2010"
    )

    df_2010 = pd.read_excel(
        FILE_PATH,
        sheet_name="Year 2010-2011"
    )

    # Add source information
    df_2009["source_sheet"] = "Year 2009-2010"
    df_2010["source_sheet"] = "Year 2010-2011"

    # Combine both datasets
    df = pd.concat(
        [df_2009, df_2010],
        ignore_index=True
    )

    print("Total records loaded from Excel:", len(df))

    # Standardize column names
    df.columns = [
        "invoice",
        "stock_code",
        "description",
        "quantity",
        "invoice_date",
        "price",
        "customer_id",
        "country",
        "source_sheet"
    ]

    # Create ingestion timestamp
    df["ingested_at"] = pd.Timestamp.now()

    # Create Bronze table if it doesn't exist
    with engine.begin() as connection:

        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS bronze_retail_transactions (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                invoice TEXT,
                stock_code TEXT,
                description TEXT,
                quantity INTEGER,
                invoice_date TIMESTAMP,
                price NUMERIC(12, 2),
                customer_id NUMERIC(10, 0),
                country TEXT,
                source_sheet TEXT,
                ingested_at TIMESTAMP
            );
        """))

        # Clear previous test load to avoid duplicate ingestion
        connection.execute(
            text("TRUNCATE TABLE bronze_retail_transactions RESTART IDENTITY")
        )

    print("Loading records into PostgreSQL...")

    # Insert records in batches
    df.to_sql(
        name=TABLE_NAME,
        con=engine,
        if_exists="append",
        index=False,
        chunksize=1000,
        dtype={
            "invoice": Text(),
            "stock_code": Text(),
            "description": Text(),
            "quantity": Integer(),
            "invoice_date": DateTime(),
            "price": Numeric(12, 2),
            "customer_id": Numeric(10, 0),
            "country": Text(),
            "source_sheet": Text(),
            "ingested_at": DateTime()
        }
    )

    print("Data ingestion completed successfully!")


if __name__ == "__main__":
    ingest_retail_data()