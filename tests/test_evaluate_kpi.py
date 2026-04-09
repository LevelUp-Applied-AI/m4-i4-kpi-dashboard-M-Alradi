from kpi_monitor import evaluate_kpi


def test_evaluate_kpi():
    assert evaluate_kpi(120, 100, 0.8) == "green"
    assert evaluate_kpi(85, 100, 0.8) == "yellow"
    assert evaluate_kpi(50, 100, 0.8) == "red"