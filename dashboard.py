import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
from pathlib import Path
from analysis import connect_db, extract_data

# -----------------------------
# 1️⃣ Connect to PostgreSQL
# -----------------------------
engine = connect_db()

# -----------------------------
# 2️⃣ Extract Data
# -----------------------------
data_dict = extract_data(engine)

customers = data_dict["customers"]
products = data_dict["products"]
orders = data_dict["orders"]
order_items = data_dict["order_items"]

# -----------------------------
# 3️⃣ Prepare Revenue Data
# -----------------------------
df = (
    order_items
    .merge(products, on="product_id")
    .merge(orders, on="order_id")
)

df["revenue"] = df["quantity"] * df["unit_price"]

# -----------------------------
# 4️⃣ KPI 1 — Total Revenue
# -----------------------------
total_revenue = df["revenue"].sum()

# -----------------------------
# 5️⃣ KPI 2 — Revenue Over Time
# -----------------------------
revenue_over_time = (
    df.groupby("order_date")["revenue"]
    .sum()
    .reset_index()
)

fig_line = px.line(
    revenue_over_time,
    x="order_date",
    y="revenue",
    title="Revenue Over Time"
)

fig_line.update_layout(
    xaxis_title="Order Date",
    yaxis_title="Revenue (JOD)"
)

# -----------------------------
# 6️⃣ KPI 3 — Top Products
# -----------------------------
top_products = (
    df.groupby("product_name")["revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig_bar = px.bar(
    top_products,
    x="product_name",
    y="revenue",
    title="Top 10 Products by Revenue"
)

fig_bar.update_layout(
    xaxis_title="Product",
    yaxis_title="Revenue (JOD)"
)

# -----------------------------
# 7️⃣ KPI 4 — Orders by Status
# -----------------------------
orders_status = (
    orders["status"]
    .value_counts()
    .reset_index()
)

orders_status.columns = ["status", "count"]

fig_status = px.bar(
    orders_status,
    x="status",
    y="count",
    title="Orders by Status"
)

fig_status.update_layout(
    xaxis_title="Order Status",
    yaxis_title="Number of Orders"
)

# -----------------------------
# 8️⃣ KPI 5 — Customers by City
# -----------------------------
customers_city = (
    customers["city"]
    .value_counts()
    .reset_index()
)

customers_city.columns = ["city", "count"]

fig_city = px.bar(
    customers_city,
    x="city",
    y="count",
    title="Customers by City"
)

fig_city.update_layout(
    xaxis_title="City",
    yaxis_title="Number of Customers"
)

# -----------------------------
# 9️⃣ Combine All Charts
# -----------------------------
from plotly.subplots import make_subplots
import plotly.graph_objects as go

fig = make_subplots(
    rows=3, cols=2,
    subplot_titles=(
        "Revenue Over Time",
        "Top Products",
        "Orders by Status",
        "Customers by City",
        "",
        ""
    )
)

for trace in fig_line.data:
    fig.add_trace(trace, row=1, col=1)

for trace in fig_bar.data:
    fig.add_trace(trace, row=1, col=2)

for trace in fig_status.data:
    fig.add_trace(trace, row=2, col=1)

for trace in fig_city.data:
    fig.add_trace(trace, row=2, col=2)

fig.update_layout(
    height=900,
    width=1200,
    title_text=f"Amman Digital Market KPI Dashboard<br>Total Revenue: {total_revenue:,.2f} JOD",
    showlegend=False
)

# -----------------------------
# 🔟 Save Standalone HTML
# -----------------------------
output_path = Path("output/challenges")
output_path.mkdir(parents=True, exist_ok=True)

file_path = output_path / "dashboard.html"

fig.write_html(str(file_path))

print(f"Dashboard saved to: {file_path}")