"""Tests for benchmark result formatting."""

from src.reporting.formatter import format_results


def test_format_results_basic():
    """Verify format_results computes correct metrics from known data."""
    latencies = [0.1, 0.2, 0.15, 0.12, 0.18]  # seconds
    result = format_results("TestScanner", "input", latencies, 100)

    assert result["scanner"] == "TestScanner"
    assert result["scanner_type"] == "input"
    assert result["input_length"] == 100
    assert result["test_times"] == 5

    # Average should be 150ms (0.15s * 1000)
    avg_ms = float(result["average_latency_ms"])
    assert 149.0 < avg_ms < 151.0

    # QPS should be positive
    assert float(result["qps"]) > 0

    # Percentiles should be present and parseable
    assert float(result["latency_90_percentile"]) > 0
    assert float(result["latency_95_percentile"]) > 0
    assert float(result["latency_99_percentile"]) > 0


def test_format_results_single_iteration():
    """Verify formatting works with a single data point."""
    result = format_results("Single", "output", [0.5], 200)

    assert result["test_times"] == 1
    assert float(result["average_latency_ms"]) == 500.0
    assert float(result["latency_variance"]) == 0.0
