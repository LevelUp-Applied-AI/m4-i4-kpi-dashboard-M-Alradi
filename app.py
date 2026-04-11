import dash
from dash import dcc, html, Input, Output
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from analysis import connect_db, extract_data, compute_kpis

# =========================
# Load Data
# =========================
engine = connect_db()
data = extract_data(engine)
kpis = compute_kpis(data)

# Select the main KPI DataFrame for filtering (e.g., city-based KPI)
df_cities = kpis["Top 5 Cities by Revenue"]  # DataFrame with columns: city, revenue

# =========================
# App Setup
# =========================
app = dash.Dash(__name__)
app.title = "KPI Dashboard"

# =========================
# Layout
# =========================
app.layout = html.Div([
    html.H1("Amman Digital Market Dashboard"),

    dcc.Dropdown(
        id="city_filter",
        options=[{"label": c, "value": c} for c in df_cities["city"].unique()],
        value=None,
        placeholder="Select City",
        style={"width": "50%"}
    ),

    dcc.Tabs([

        dcc.Tab(label="KPI Overview", children=[
            dcc.Graph(id="kpi_cards")
        ]),

        dcc.Tab(label="Time Series", children=[
            dcc.Graph(id="time_series")
        ]),

        dcc.Tab(label="Cohort Analysis", children=[
            dcc.Graph(id="cohort_chart")
        ])

    ])
])

# =========================
# CALLBACK
# =========================
@app.callback(
    Output("kpi_cards", "figure"),
    Output("time_series", "figure"),
    Output("cohort_chart", "figure"),
    Input("city_filter", "value")
)
def update_dashboard(city):

    # =========================
    # Filter city for city-based KPI
    # =========================
    if city:
        dff_city = df_cities[df_cities["city"] == city]
    else:
        dff_city = df_cities.copy()

    # =========================
    # KPI FIGURE
    # =========================
    total_revenue = dff_city["revenue"].sum()
    # Use Monthly Revenue Trend for average order value example
    df_monthly = kpis["Monthly Revenue Trend"]
    aov = df_monthly["revenue"].mean()

    fig_kpi = make_subplots(
        rows=1, cols=2,
        specs=[[{"type": "indicator"}, {"type": "indicator"}]]
    )

    fig_kpi.add_trace(
        go.Indicator(
            mode="gauge+number",
            value=total_revenue,
            title={"text": "Total Revenue"}
        ),
        row=1, col=1
    )

    fig_kpi.add_trace(
        go.Indicator(
            mode="gauge+number",
            value=aov,
            title={"text": "Average Monthly Revenue"}
        ),
        row=1, col=2
    )

    fig_kpi.update_layout(height=400)

    # =========================
    # TIME SERIES (Monthly Revenue)
    # =========================
    fig_time = go.Figure()
    fig_time.add_trace(go.Scatter(
        x=df_monthly["order_month"].astype(str),
        y=df_monthly["revenue"],
        mode="lines+markers"
    ))
    fig_time.update_layout(
        title="Monthly Revenue Trend",
        xaxis_title="Month",
        yaxis_title="Revenue"
    )

    # =========================
    # COHORT (Customer Retention)
    # =========================
    df_retention = kpis["Customer Retention by Registration Cohort"]
    fig_cohort = go.Figure(data=go.Heatmap(
        z=df_retention["retention_rate"].values.reshape(-1, 1),
        x=["Retention Rate"],
        y=df_retention["registration_month"].astype(str),
        colorscale="Viridis"
    ))
    fig_cohort.update_layout(title="Customer Retention by Registration Cohort")

    return fig_kpi, fig_time, fig_cohort


# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(debug=True)