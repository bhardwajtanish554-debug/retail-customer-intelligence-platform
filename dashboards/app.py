import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
GOLD_PATH = PROJECT_ROOT / "data" / "processed" / "gold"

# Page configuration
st.set_page_config(
    page_title="Retail Intelligence Platform",
    page_icon="📊",
    layout="wide"
)

# Load datasets
sales = pd.read_parquet(
    GOLD_PATH / "gold_monthly_sales.parquet"
)

products = pd.read_parquet(
    GOLD_PATH / "gold_product_performance.parquet"
)

customers = pd.read_parquet(
    GOLD_PATH / "gold_customer_analytics.parquet"
)

inventory = pd.read_parquet(
    GOLD_PATH / "gold_inventory_analytics.parquet"
)

# Dashboard title
st.title("🛒 Retail & E-commerce Intelligence Platform")
st.caption("Sales Intelligence | Customer Analytics | Inventory Optimization")

# Navigation
page = st.sidebar.radio(
    "Select Dashboard",
    ["Sales Analytics", "Inventory Analytics"]
)

if page == "Sales Analytics":

    st.header("Sales & Customer Intelligence")

    # KPIs
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Revenue",
        f"€{sales['total_revenue'].sum():,.2f}"
    )

    col2.metric(
        "Total Orders",
        f"{sales['total_orders'].sum():,}"
    )

    col3.metric(
        "Total Customers",
        f"{customers['customer_id'].nunique():,}"
    )

    col4.metric(
        "Average Order Value",
        f"€{sales['total_revenue'].sum() / sales['total_orders'].sum():,.2f}"
    )

    # Monthly revenue chart
    st.subheader("Monthly Revenue Trend")

    fig = px.line(
        sales,
        x="year_month",
        y="total_revenue",
        markers=True,
        title="Monthly Revenue"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Product and customer charts
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Top 10 Products")

        top_products = products.nlargest(
            10, "total_revenue"
        )

        fig = px.bar(
            top_products,
            x="total_revenue",
            y="description",
            orientation="h"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Top 10 Customers")

        top_customers = customers.nlargest(
            10, "total_revenue"
        )

        fig = px.bar(
            top_customers,
            x="total_revenue",
            y="customer_id",
            orientation="h"
        )

        st.plotly_chart(fig, use_container_width=True)

elif page == "Inventory Analytics":

    st.header("Inventory Optimization")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Products",
        f"{len(inventory):,}"
    )

    col2.metric(
        "Critical Stock",
        int((inventory["inventory_status"] == "Critical Stock").sum())
    )

    col3.metric(
        "Reorder Required",
        int((inventory["inventory_status"] == "Reorder Required").sum())
    )

    col4.metric(
        "Healthy Stock",
        int((inventory["inventory_status"] == "Healthy Stock").sum())
    )

    # Inventory status chart
    st.subheader("Inventory Status Distribution")

    fig = px.pie(
        inventory,
        names="inventory_status",
        title="Stock Status"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Reorder recommendations
    st.subheader("Reorder Recommendations")

    reorder = inventory[
        inventory["inventory_status"] != "Healthy Stock"
    ]

    st.dataframe(
        reorder[
            [
                "stock_code",
                "description",
                "available_quantity",
                "reorder_level",
                "recommended_reorder_quantity",
                "inventory_status"
            ]
        ],
        use_container_width=True
    )