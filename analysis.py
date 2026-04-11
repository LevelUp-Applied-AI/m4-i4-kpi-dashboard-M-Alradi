"""Integration 4 — KPI Dashboard: Amman Digital Market Analytics

Extract data from PostgreSQL, compute KPIs, run statistical tests,
and create visualizations for the executive summary.

Usage:
    python analysis.py
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sqlalchemy import create_engine


def connect_db():
    """Create a SQLAlchemy engine connected to the amman_market database.

    Returns:
        engine: SQLAlchemy engine instance

    Notes:
        Use DATABASE_URL environment variable if set, otherwise default to:
        postgresql://postgres:postgres@localhost:5432/amman_market
    """
    # Create and return a SQLAlchemy engine using DATABASE_URL or a default
    engine = create_engine("postgresql+psycopg://postgres:postgres@localhost:5432/amman_market")
    return engine


def extract_data(engine):
    """Extract all required tables from the database into DataFrames.

    Args:
        engine: SQLAlchemy engine connected to amman_market

    Returns:
        dict: mapping of table names to DataFrames
              (e.g., {"customers": df, "products": df, "orders": df, "order_items": df})
    """
    # Query each table and return a dictionary of DataFrames 
    tables = ["customers", "products", "orders", "order_items"]

    data_dict = {}
    for table in tables:
        data_dict[table] = pd.read_sql(f"SELECT * FROM {table}", engine)    
    return data_dict


def clean_data(data_dict):
    """
    Cleans each table in the data dictionary.
    Applies all data quality rules column-by-column.
    Returns a cleaned dictionary of DataFrames.
    """

    # Clean orders: remove cancelled orders
    orders = data_dict["orders"]
    orders = orders[orders["status"] != "cancelled"]

    # Clean order_items: remove unrealistic quantities
    order_items = data_dict["order_items"]
    order_items = order_items[order_items["quantity"] <= 100]

    # Clean customers: fill missing city values
    customers = data_dict["customers"]
    customers["city"] = customers["city"].fillna("Unknown")

    # Put the cleaned tables back in a dict
    cleaned_data = {
        "customers": customers,
        "orders": orders,
        "order_items": order_items,
        "products": data_dict["products"],  # products don't need cleaning here
    }

    return cleaned_data


def compute_kpis(data_dict):
    """Compute the 5 KPIs defined in kpi_framework.md.

    Args:
        data_dict: dict of DataFrames from extract_data()

    Returns:
        dict: mapping of KPI names to their computed values (or DataFrames
              for time-series / cohort KPIs)

    Notes:
        At least 2 KPIs should be time-based and 1 should be cohort-based.
    """
    # Join tables as needed, then compute each KPI from your framework
    # Return results as a dictionary for use in visualizations
    
    customers = data_dict["customers"]
    orders = data_dict["orders"]
    order_items = data_dict["order_items"]
    products = data_dict["products"]

    # Only consider completed orders
    completed_orders = orders[orders["status"] == "completed"]

    # Merge order_items with orders and products for revenue calculations
    merged = order_items.merge(completed_orders, on="order_id") \
                        .merge(products, on="product_id") \
                        .merge(customers, on="customer_id", how="left")

    kpis = {}

    # 1️⃣ Monthly Revenue Trend
    merged["order_month"] = pd.to_datetime(merged["order_date"]).dt.to_period("M")
    monthly_revenue = merged.groupby("order_month").apply(
        lambda x: (x["quantity"] * x["unit_price"]).sum()
    ).reset_index(name="revenue")
    kpis["Monthly Revenue Trend"] = monthly_revenue

    # 2️⃣ Weekly Order Volume
    merged["order_week"] = pd.to_datetime(merged["order_date"]).dt.to_period("W")
    weekly_orders = completed_orders.groupby(pd.to_datetime(completed_orders["order_date"]).dt.to_period("W")) \
                                    .size().reset_index(name="order_count")
    kpis["Weekly Order Volume"] = weekly_orders

    # 3️⃣ Average Order Value by Product Category
    order_revenue = merged.groupby(["order_id", "category"]).apply(
        lambda x: (x["quantity"] * x["unit_price"]).sum()
    ).reset_index(name="order_value")
    avg_order_value_by_category = order_revenue.groupby("category")["order_value"].mean().reset_index()
    kpis["Average Order Value by Product Category"] = avg_order_value_by_category

    # 4️⃣ Customer Retention by Registration Cohort
    merged["registration_month"] = pd.to_datetime(merged["registration_date"]).dt.to_period("M")

    # Count orders per customer per registration cohort
    cohort_orders = merged.groupby(["customer_id", "registration_month"]).size().reset_index(name="orders_count")

    # Aggregate to calculate retention per cohort
    retention = cohort_orders.groupby("registration_month").agg(
        total_customers=("customer_id", "nunique"),
        repeat_customers=("customer_id", lambda x: x.value_counts()[x.value_counts() > 1].count())
    ).reset_index()

    # Retention rate in %
    retention["retention_rate"] = (retention["repeat_customers"] / retention["total_customers"]) * 100

    kpis["Customer Retention by Registration Cohort"] = retention[["registration_month", "retention_rate"]]
    
    # 5️⃣ Top 5 Cities by Revenue
    revenue_by_city = merged.groupby("city").apply(
        lambda x: (x["quantity"] * x["unit_price"]).sum()
    ).reset_index(name="revenue").sort_values("revenue", ascending=False).head(5)
    kpis["Top 5 Cities by Revenue"] = revenue_by_city

    return kpis


def run_statistical_tests(data_dict):
    """Run hypothesis tests to validate patterns in the data.

    Args:
        data_dict: dict of DataFrames from extract_data()

    Returns:
        dict: mapping of test names to results (test statistic, p-value,
              interpretation)

    Notes:
        Run at least one test. Consider:
        - Does average order value differ across product categories?
        - Is there a significant trend in monthly revenue?
        - Do customer cities differ in purchasing behavior?
    """
    # Select and run appropriate statistical tests
    # Interpret results (reject or fail to reject the null hypothesis)
    
    customers = data_dict["customers"]
    orders = data_dict["orders"]
    order_items = data_dict["order_items"]
    products = data_dict["products"]

    # Only consider completed orders
    completed_orders = orders[orders["status"] == "completed"]

    # Merge order_items + completed_orders + products + customers
    merged = order_items.merge(completed_orders, on="order_id") \
                        .merge(products, on="product_id") \
                        .merge(customers, on="customer_id", how="left")

    results = {}

    # 1️⃣ ANOVA: Does average order value differ across product categories?
    merged["order_value"] = merged["quantity"] * merged["unit_price"]
    category_groups = [group["order_value"].values for name, group in merged.groupby("category")]
    f_stat, p_value = stats.f_oneway(*category_groups)

    # Compute effect size: eta squared
    ss_between = sum([len(g) * (g.mean() - merged["order_value"].mean())**2 for g in category_groups])
    ss_total = ((merged["order_value"] - merged["order_value"].mean())**2).sum()
    eta_squared = ss_between / ss_total

    results["ANOVA_OrderValue_by_Category"] = {
        "H0": "Mean order value is the same across all product categories.",
        "H1": "At least one product category has a different mean order value.",
        "test": "One-way ANOVA",
        "F_statistic": f_stat,
        "p_value": p_value,
        "effect_size_eta_squared": eta_squared,
        "interpretation": "Reject H0" if p_value < 0.05 else "Fail to reject H0"
    }

    # 2️⃣ Independent t-test: Revenue difference between Amman and Irbid
    city_revenue = merged.groupby(["city", "order_id"]).apply(lambda x: (x["order_value"].sum())).reset_index(name="revenue")
    amman = city_revenue[city_revenue["city"] == "Amman"]["revenue"]
    irbid = city_revenue[city_revenue["city"] == "Irbid"]["revenue"]

    t_stat, p_val = stats.ttest_ind(amman, irbid, equal_var=False)  # Welch's t-test
    # Cohen's d effect size
    cohens_d = (amman.mean() - irbid.mean()) / np.sqrt((amman.std()**2 + irbid.std()**2) / 2)

    results["TTest_Revenue_Amman_vs_Irbid"] = {
        "H0": "Mean revenue per order is the same in Amman and Irbid.",
        "H1": "Mean revenue per order differs between Amman and Irbid.",
        "test": "Independent samples t-test (Welch)",
        "t_statistic": t_stat,
        "p_value": p_val,
        "effect_size_cohens_d": cohens_d,
        "interpretation": "Reject H0" if p_val < 0.05 else "Fail to reject H0"
    }

    return results


def create_visualizations(kpi_results, stat_results):
    """Create publication-quality charts for all 5 KPIs.

    Args:
        kpi_results: dict from compute_kpis()
        stat_results: dict from run_statistical_tests()

    Returns:
        None

    Side effects:
        Saves at least 5 PNG files to the output/ directory.
        Each chart should have a descriptive title stating the finding,
        proper axis labels, and annotations where appropriate.
    """
    # Create one visualization per KPI, saved to output/
    # Use appropriate chart types (bar, line, scatter, heatmap, etc.)
    # Ensure titles state the insight, not just the data
    
    # ------------------------
    # KPI 1: Monthly Revenue Trend
    # ------------------------
    monthly = kpi_results["Monthly Revenue Trend"]
    plt.figure(figsize=(10, 5))
    plt.plot(monthly["order_month"].astype(str), monthly["revenue"], marker='o')
    plt.xticks(rotation=45)
    plt.title("Monthly Revenue Trend — Shows growth and seasonal fluctuations")
    plt.xlabel("Month")
    plt.ylabel("Revenue (JOD)")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig("output/kpi_1_monthly_revenue.png")
    plt.close()

    # ------------------------
    # KPI 2: Weekly Order Volume
    # ------------------------
    weekly = kpi_results["Weekly Order Volume"]
    # Convert period to start date for plotting
    weekly["week_start"] = weekly["order_date"].apply(lambda x: str(x).split("/")[0])
    plt.figure(figsize=(12, 5))
    plt.plot(weekly["week_start"], weekly["order_count"], marker='o', color='C1')
    plt.xticks(rotation=90, fontsize=8)
    plt.title("Weekly Order Volume — Tracks customer activity trends")
    plt.xlabel("Week Starting")
    plt.ylabel("Number of Orders")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig("output/kpi_2_weekly_orders.png")
    plt.close()

    # ------------------------
    # KPI 3: Average Order Value by Product Category
    # ------------------------
    avg_order = kpi_results["Average Order Value by Product Category"]
    plt.figure(figsize=(8, 5))
    sns.boxplot(x="category", y="order_value", data=avg_order)
    plt.title("Average Order Value by Product Category — Distribution comparison")
    plt.xlabel("Product Category")
    plt.ylabel("Average Order Value (JOD)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("output/kpi_3_order_value_category.png")
    plt.close()

    # ------------------------
    # KPI 4: Customer Retention by Registration Cohort
    # ------------------------
    retention = kpi_results["Customer Retention by Registration Cohort"]
    plt.figure(figsize=(10, 5))
    plt.bar(retention["registration_month"].astype(str), retention["retention_rate"], color='C2')
    plt.xticks(rotation=45)
    plt.title("Customer Retention by Registration Cohort — Percentage of repeat customers")
    plt.xlabel("Registration Month")
    plt.ylabel("Retention Rate (%)")
    plt.tight_layout()
    plt.savefig("output/kpi_4_retention.png")
    plt.close()

    # ------------------------
    # KPI 5: Top 5 Cities by Revenue
    # ------------------------
    top_cities = kpi_results["Top 5 Cities by Revenue"]
    plt.figure(figsize=(8, 5))
    sns.barplot(
    x="city",
    y="revenue",
    data=top_cities,
    color="C0"  # single color
    )
    plt.title("Top 5 Cities by Revenue — Indicates strongest markets")
    plt.xlabel("City")
    plt.ylabel("Revenue (JOD)")
    plt.tight_layout()
    plt.savefig("output/kpi_5_top_cities.png")
    plt.close()

    # ------------------------
    # Multi-panel figure combining KPIs 1 & 2
    # ------------------------
    fig, axes = plt.subplots(2, 1, figsize=(12, 10), sharex=False)
    # KPI 1 line
    axes[0].plot(monthly["order_month"].astype(str), monthly["revenue"], marker='o', color='C0')
    axes[0].set_title("Monthly Revenue Trend")
    axes[0].set_xlabel("Month")
    axes[0].set_ylabel("Revenue (JOD)")
    axes[0].grid(True, linestyle='--', alpha=0.5)
    # KPI 2 line
    axes[1].plot(weekly["week_start"], weekly["order_count"], marker='o', color='C1')
    axes[1].set_title("Weekly Order Volume")
    axes[1].set_xlabel("Week Starting")
    axes[1].set_ylabel("Number of Orders")
    axes[1].tick_params(axis='x', rotation=90, labelsize=8)
    axes[1].grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig("output/kpi_1_2_multiplot.png")
    plt.close()


def main():
    """Orchestrate the full analysis pipeline."""
    os.makedirs("output", exist_ok=True)

    # Connect to the database
    engine = connect_db()

    #  Extract data
    data_dict = extract_data(engine)

    # Then clean
    data_dict = clean_data(data_dict)

    # Compute KPIs
    kpi_results = compute_kpis(data_dict)
    # print("Computed KPIs:")
    # for kpi_name, kpi_value in kpi_results.items():
    #     print(f"{kpi_name}:")
    #     print(kpi_value)
    #     print("\n")

    # Run statistical tests
    stat_results = run_statistical_tests(data_dict)
    # print("Statistical Test Results:")  
    # for test_name, test_result in stat_results.items():
    #     print(f"{test_name}:")
    #     for key, value in test_result.items():
    #         print(f"  {key}: {value}")
    #     print("\n")
    
    
    # Create visualizations
    create_visualizations(kpi_results, stat_results)
    # TODO: Print a summary of KPI values and test results


if __name__ == "__main__":
    main()
