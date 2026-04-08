"""Tests for the KPI dashboard analysis.

Write at least 3 tests:
1. test_extraction_returns_dataframes — extract_data returns a dict of DataFrames
2. test_kpi_computation_returns_expected_keys — compute_kpis returns a dict with your 5 KPI names
3. test_statistical_test_returns_pvalue — run_statistical_tests returns results with p-values
"""
import pytest
import pandas as pd
from analysis import connect_db, extract_data, compute_kpis, run_statistical_tests


def test_extraction_returns_dataframes():
    """Connect to the database, extract data, and verify the result is a dict of DataFrames."""
    engine = connect_db()
    data_dict = extract_data(engine)
    
    expected_tables = ["customers", "products", "orders", "order_items"]
    
    # Assert result is a dictionary
    assert isinstance(data_dict, dict), "extract_data should return a dictionary"
    
    # Assert each expected table is present and is a DataFrame
    for table in expected_tables:
        assert table in data_dict, f"Missing table '{table}' in extracted data"
        assert isinstance(data_dict[table], pd.DataFrame), f"'{table}' should be a DataFrame"


def test_kpi_computation_returns_expected_keys():
    """Compute KPIs and verify the result contains all expected KPI names."""
    engine = connect_db()
    data_dict = extract_data(engine)
    kpis = compute_kpis(data_dict)
    
    expected_kpi_names = [
        "Monthly Revenue Trend",
        "Weekly Order Volume",
        "Average Order Value by Product Category",
        "Customer Retention by Registration Cohort",
        "Top 5 Cities by Revenue"
    ]
    
    # Assert all KPI keys exist
    for kpi_name in expected_kpi_names:
        assert kpi_name in kpis, f"KPI '{kpi_name}' missing in results"


def test_statistical_test_returns_pvalue():
    """Run statistical tests and verify results include p-values."""
    engine = connect_db()
    data_dict = extract_data(engine)
    stats_results = run_statistical_tests(data_dict)
    
    # Assert at least one test has a valid p-value
    p_values = [res["p_value"] for res in stats_results.values() if "p_value" in res]
    assert len(p_values) > 0, "No p-values returned from statistical tests"
    
    for p in p_values:
        assert 0 <= p <= 1, f"Invalid p-value: {p}"
