"""Format raw benchmark timing data into structured performance reports."""

import logging
from typing import Dict, List

import numpy as np

logger = logging.getLogger(__name__)


def format_results(
    scanner_name: str,
    scanner_type: str,
    latency_list: List[float],
    input_length: int,
) -> Dict[str, object]:
    """Compute summary statistics from raw latency measurements.

    Calculates average latency, variance, percentile latencies (p90, p95, p99),
    and throughput in characters per second.

    Args:
        scanner_name: Name of the benchmarked scanner.
        scanner_type: Either "input" or "output".
        latency_list: List of per-run latencies in seconds.
        input_length: Character count of the test input/output text.

    Returns:
        Dictionary containing formatted benchmark metrics:
        - scanner: Scanner name
        - scanner_type: "input" or "output"
        - input_length: Character count of test data
        - test_times: Number of benchmark iterations
        - latency_variance: Variance in milliseconds
        - latency_90_percentile: p90 latency in ms
        - latency_95_percentile: p95 latency in ms
        - latency_99_percentile: p99 latency in ms
        - average_latency_ms: Mean latency in ms
        - qps: Throughput in characters per second
    """
    avg_latency_ms = sum(latency_list) / float(len(latency_list)) * 1000.0
    latency_variance = float(np.var(latency_list, dtype=np.float64)) * 1000.0
    throughput = input_length * (1000.0 / avg_latency_ms)

    results = {
        "scanner": scanner_name,
        "scanner_type": scanner_type,
        "input_length": input_length,
        "test_times": len(latency_list),
        "latency_variance": f"{latency_variance:.2f}",
        "latency_90_percentile": f"{np.percentile(latency_list, 90) * 1000.0:.2f}",
        "latency_95_percentile": f"{np.percentile(latency_list, 95) * 1000.0:.2f}",
        "latency_99_percentile": f"{np.percentile(latency_list, 99) * 1000.0:.2f}",
        "average_latency_ms": f"{avg_latency_ms:.2f}",
        "qps": f"{throughput:.2f}",
    }

    logger.debug("Benchmark results for %s: %s", scanner_name, results)
    return results
