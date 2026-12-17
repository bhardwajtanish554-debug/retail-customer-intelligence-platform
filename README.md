# 🛒 Retail & E-commerce Intelligence Platform

### A Medallion-Based Data Engineering Solution for Sales Analytics and Inventory Optimization

## 1. Project Overview

The Retail & E-commerce Intelligence Platform is an end-to-end data engineering project designed to transform raw retail transaction data into meaningful business insights.

The platform uses Medallion Architecture (Bronze, Silver, and Gold) to ingest, process, clean, transform, and analyze retail data.

It provides business intelligence through interactive dashboards, helping businesses understand sales performance, customer purchasing behaviour, product performance, and inventory conditions.

## 2. Business Objectives

The project focuses on two primary business objectives.

### Objective 1: Sales & Customer Intelligence

Analyze retail transactions to understand business performance.

Key performance indicators:
- Total Revenue
- Total Orders
- Average Order Value (AOV)
- Monthly Revenue Growth
- Best-Selling Products
- High-Value Customers
- Customer Purchasing Behaviour
- Product Performance

### Objective 2: Inventory Optimization

Monitor inventory conditions and identify products requiring replenishment.

Key performance indicators:
- Total Inventory Products
- Available Stock
- Critical Stock Products
- Products Requiring Reordering
- Healthy Stock Products
- Recommended Reorder Quantity
- Warehouse Inventory Distribution

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and application development |
| PostgreSQL | Relational database and inventory storage |
| Apache Spark (PySpark) | Distributed data processing |
| Pandas | Data manipulation and analytics |
| Delta Lake | Planned enhancement for transactional data storage |
| PyArrow | Parquet file processing |
| Streamlit | Interactive dashboard development |
| Plotly | Interactive visualizations |
| SQLAlchemy | Database connectivity |
| Git & GitHub | Version control |

## 4. Data Sources

### Source 1: UCI Online Retail II Dataset

The project uses the real-world Online Retail II dataset from the UCI Machine Learning Repository.

Dataset characteristics:

- Total records: 1,067,371
- Period: 2009–2011
- Contains retail transaction information.
- Includes product codes, quantities, prices, invoice dates, customer IDs, and countries.

Original dataset:

https://archive.ics.uci.edu/dataset/502/online+retail+ii

### Source 2: PostgreSQL Operational Data

PostgreSQL stores structured retail information, including:

- Products
- Inventory
- Stock quantities
- Warehouse locations
- Reorder levels

Synthetic inventory quantities are generated for inventory optimization because the original Online Retail II dataset does not contain actual warehouse stock levels.

## 5. System Architecture

The project follows Medallion Architecture.

```text
              DATA SOURCES
                    |
          +---------+----------+
          |                    |
    UCI Online Retail II   PostgreSQL
      Transaction Data   Operational Data
          |                    |
          +---------+----------+
                    |
                INGESTION
                    |
          +---------+----------+
          |                    |
       BRONZE               DATABASE
    Raw Transactions     Products/Inventory
          |
          v
       SILVER
  Data Cleaning & Validation
          |
          v
        GOLD
          |
     +----+----------------+
     |         |           |
  Monthly   Product     Customer
   Sales   Performance  Analytics
     |
     +---------------- Inventory Analytics
                    |
                    v
             PARQUET DATASETS
                    |
                    v
          STREAMLIT DASHBOARD
                    |
                    v
          BUSINESS INSIGHTS
```

## 6. Medallion Architecture

### Bronze Layer – Raw Data

The Bronze layer stores the original retail transactions in PostgreSQL.

Main operations:
- Read both Excel sheets.
- Combine the transaction records.
- Standardize column names.
- Add ingestion timestamps.
- Load records into PostgreSQL.

Main table:

`bronze_retail_transactions`

Records ingested: 1,067,371.

### Silver Layer – Cleaned Data

The Silver layer processes Bronze data using PySpark.

Main transformations:
- Remove duplicate transactions.
- Standardize product codes.
- Clean country names.
- Handle missing descriptions.
- Identify returned products.
- Identify invalid and zero-price transactions.
- Calculate sales amounts.
- Add processing timestamps.

Output:

`data/processed/silver/retail_transactions/retail_transactions.parquet`

Records after processing: 1,033,036.

### Gold Layer – Business Analytics

The Gold layer creates business-ready datasets.

Four analytical datasets are generated:

| Dataset | Purpose |
|---|---|
| gold_monthly_sales.parquet | Monthly sales and revenue analysis |
| gold_product_performance.parquet | Product performance analysis |
| gold_customer_analytics.parquet | Customer purchasing analysis |
| gold_inventory_analytics.parquet | Inventory and reorder analysis |

Output directory:

`data/processed/gold/`

## 7. Inventory Optimization Logic

The inventory analytics module classifies products based on their available quantities and reorder levels.

| Condition | Inventory Status |
|---|---|
| Available Quantity = 0 | Critical Stock |
| Available Quantity ≤ Reorder Level | Reorder Required |
| Available Quantity > Reorder Level | Healthy Stock |

Recommended reorder quantity:

`(2 × Reorder Level) − Available Quantity`

The result is restricted to a minimum of zero.

This is a simple target-stock policy rather than a demand-based forecasting model.

## 8. Data Quality and Monitoring

The project includes an initial data quality monitoring script.

Location:

`monitoring/data_quality_report.py`

Checks include:
- Dataset availability.
- Record counts.
- Number of columns.
- Duplicate records.
- Missing values.

The monitoring module provides an initial overview of data quality across the Gold datasets.

## 9. Interactive Dashboard

The project uses Streamlit and Plotly to create interactive business dashboards.

Run the application:

```bash
streamlit run dashboards/app.py
```

### Dashboard 1: Sales Analytics

Displays:
- Total Revenue
- Total Orders
- Average Order Value
- Total Customers
- Monthly Revenue Trend
- Top 10 Products
- Top 10 Customers

### Dashboard 2: Inventory Analytics

Displays:
- Total Products
- Critical Stock
- Reorder Required
- Healthy Stock
- Inventory Status Distribution
- Reorder Recommendations

## 10. Project Structure

```text
retail_e-commerce_intelligence_platform/
│
├── data/
│   ├── raw/
│   │   └── uci/
│   └── processed/
│       ├── silver/
│       └── gold/
│
├── ingestion/
│   └── postgres/
│       ├── db_connection.py
│       └── ingest_retail_data.py
│
├── spark/
│   ├── bronze/
│   ├── silver/
│   │   └── clean_retail_data.py
│   └── gold/
│       ├── gold_analytics.py
│       └── gold_inventory_analytics.py
│
├── monitoring/
│   └── data_quality_report.py
│
├── dashboards/
│   ├── app.py
│   ├── export_gold_to_csv.py
│   └── powerbi_data/
│
├── config/
├── tests/
├── docs/
├── requirements.txt
├── .gitignore
└── README.md
```

## 11. Installation and Setup

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

```bash
cd retail_e-commerce_intelligence_platform
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure PostgreSQL

Create a `.env` file in the project root.

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=retail_intelligence
DB_USER=postgres
DB_PASSWORD=YOUR_PASSWORD
```

Do not commit your `.env` file to GitHub.

### Step 5: Run data ingestion

```bash
python ingestion/postgres/ingest_retail_data.py
```

### Step 6: Run Silver processing

```bash
python spark/silver/clean_retail_data.py
```

### Step 7: Generate Gold analytics

```bash
python spark/gold/gold_analytics.py
```

### Step 8: Generate Inventory Analytics

```bash
python spark/gold/gold_inventory_analytics.py
```

### Step 9: Run data quality monitoring

```bash
python monitoring/data_quality_report.py
```

### Step 10: Launch the dashboard

```bash
streamlit run dashboards/app.py
```

## 12. Future Enhancements

Potential improvements include:

- MinIO object storage integration.
- Apache Airflow workflow orchestration.
- Delta Lake transactional storage.
- Automated incremental data ingestion.
- Advanced data quality validation.
- Real-time inventory monitoring.
- Demand forecasting using machine learning.
- Automated reorder recommendations.
- Docker-based deployment.
- Cloud deployment.

## 13. Project Limitations

- Inventory quantities are synthetically generated, not actual warehouse measurements.
- The reorder calculation uses a simple target-stock policy.
- The current local Silver processing exports through Pandas and PyArrow, rather than distributed Spark Parquet writing.
- Workflow orchestration and MinIO integration remain future enhancements.
- The current data quality checks are initial validation checks, not a complete automated testing framework.

## 14. Author

**Name:** Tanish Bhardwaj

**Program:** MSc Data Science & Artificial Intelligence

**University:** SRH University, Germany

**Matriculation Number:** 100008038

---

### Project Summary

This project demonstrates an end-to-end retail data engineering workflow, combining PostgreSQL, PySpark, Python, Medallion Architecture, and interactive dashboards to convert raw retail transactions into actionable business intelligence.

### Prompts used:-

1. give me the file structure for this project
2. tell me the process to implement spark
3. fix the path and version issue of spark
4. lest do the testing of spark
5. i want to do ingestion in batches format so that it wont get overload while ingestion 
6. i want to create dashboard using streamlit 
