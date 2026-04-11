import json
from pathlib import Path

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from analysis import compute_kpis, extract_data, connect_db

output_path = Path("output/challenges")
output_path.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------
# 1️⃣ Compute Monitor KPIs (DB → KPIs → Scalars)
# -------------------------------------------------

def compute_monitor_kpis():
    """
    Connect to database, extract data, compute KPIs,
    and return scalar monitor values.
    """
    engine = connect_db()
    data_dict = extract_data(engine)

    kpis_dict = compute_kpis(data_dict)

    monitor_values = extract_monitor_values(kpis_dict)

    return monitor_values


# -------------------------------------------------
# 2️⃣ Extract Scalar Values from KPI DataFrames
# -------------------------------------------------

def extract_monitor_values(kpis_dict):
    """
    Convert KPI DataFrames into scalar values
    suitable for gauge monitoring.
    """
    monitor = {}

    # 1️⃣ Latest Monthly Revenue
    monthly_rev = kpis_dict["Monthly Revenue Trend"]
    monitor["revenue"] = (
        monthly_rev["revenue"].iloc[-1]
        if not monthly_rev.empty else 0
    )

    # 2️⃣ Latest Weekly Orders
    weekly = kpis_dict["Weekly Order Volume"]
    monitor["orders"] = (
        weekly["order_count"].iloc[-1]
        if not weekly.empty else 0
    )

    # 3️⃣ Overall AOV (mean across categories)
    aov_df = kpis_dict["Average Order Value by Product Category"]
    monitor["aov"] = (
        aov_df["order_value"].mean()
        if not aov_df.empty else 0
    )

    # 4️⃣ Latest Retention Rate
    retention_df = kpis_dict["Customer Retention by Registration Cohort"]
    monitor["retention"] = (
        retention_df["retention_rate"].iloc[-1]
        if not retention_df.empty else 0
    )

    # 5️⃣ Total Revenue of Top Cities
    cities_df = kpis_dict["Top 5 Cities by Revenue"]
    monitor["city_revenue"] = (
        cities_df["revenue"].sum()
        if not cities_df.empty else 0
    )

    return monitor


# -------------------------------------------------
# 3️⃣ Threshold Evaluation Logic
# -------------------------------------------------

def evaluate_kpi(actual, target, warning_ratio):
    """
    Return green / yellow / red based on thresholds.
    """
    if actual >= target:
        return "green"
    elif actual >= target * warning_ratio:
        return "yellow"
    return "red"


# -------------------------------------------------
# 4️⃣ Build Plotly Gauge Dashboard
# -------------------------------------------------

def build_dashboard(monitor_values, config):
    """
    Create gauge dashboard and save as standalone HTML.
    """

    fig = make_subplots(
        rows=2,
        cols=3,
        specs=[
            [{"type": "indicator"}] * 3,
            [{"type": "indicator"}] * 2 + [None]
        ]
    )

    kpi_order = [
        "revenue",
        "orders",
        "aov",
        "retention",
        "city_revenue"
    ]

    row, col = 1, 1

    for name in kpi_order:
        value = monitor_values[name]

        target = config[name]["target"]
        warning = config[name]["warning"]

        status = evaluate_kpi(value, target, warning)

        color = (
            "green" if status == "green"
            else "orange" if status == "yellow"
            else "red"
        )

        gauge = go.Indicator(
            mode="gauge+number+delta",
            value=value,
            title={"text": name.upper()},
            delta={"reference": target},
            gauge={
                "axis": {"range": [0, target * 1.5]},
                "bar": {"color": color},
                "threshold": {
                    "line": {"color": "black", "width": 3},
                    "value": target
                }
            }
        )

        fig.add_trace(gauge, row=row, col=col)

        col += 1
        if col > 3:
            row += 1
            col = 1

    fig.update_layout(
        height=800,
        title="Automated KPI Monitoring Dashboard"
    )

    fig.write_html(f"{output_path}/kpi_monitor.html")


# -------------------------------------------------
# 5️⃣ Main Runner
# -------------------------------------------------

def main():
    # Compute monitor values
    monitor_values = compute_monitor_kpis()

    # Load thresholds
    with open("config.json") as f:
        config = json.load(f)

    # Build dashboard
    build_dashboard(monitor_values, config)

    print(f"KPI monitor saved as kpi_monitor.html in {output_path}")


if __name__ == "__main__":
    main()