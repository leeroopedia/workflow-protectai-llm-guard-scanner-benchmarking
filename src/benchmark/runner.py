"""Benchmark execution engine that times scanner operations using timeit."""

import logging
import timeit
from typing import List, Tuple

from src.benchmark.data_loader import get_input_test_data, get_output_test_data
from src.scanners.input_scanners import build_input_scanner
from src.scanners.output_scanners import build_output_scanner

logger = logging.getLogger(__name__)


def benchmark_input_scanner(
    scanner_name: str,
    repeat_times: int = 5,
    use_onnx: bool = False,
    data_dir: str = "",
) -> Tuple[List[float], int]:
    """Benchmark an input scanner's latency over multiple runs.

    Instantiates the scanner, loads the corresponding test data, and
    measures wall-clock time for each scan invocation.

    Args:
        scanner_name: Name of the input scanner class to benchmark.
        repeat_times: Number of timing iterations.
        use_onnx: Whether to use ONNX Runtime for inference.
        data_dir: Optional path to test data directory.

    Returns:
        A tuple of (latency_list, input_length) where latency_list contains
        per-iteration durations in seconds and input_length is the character
        count of the test prompt.
    """
    logger.info(
        "Benchmarking input scanner '%s' (%d repeats, onnx=%s)",
        scanner_name,
        repeat_times,
        use_onnx,
    )

    scanner = build_input_scanner(scanner_name, use_onnx=use_onnx)
    prompt = get_input_test_data(data_dir)[scanner_name]

    latency_list = timeit.repeat(
        lambda: scanner.scan(prompt), number=1, repeat=repeat_times
    )

    logger.info(
        "Input scanner '%s' benchmark complete: %d runs", scanner_name, repeat_times
    )
    return latency_list, len(prompt)


def benchmark_output_scanner(
    scanner_name: str,
    repeat_times: int = 5,
    use_onnx: bool = False,
    data_dir: str = "",
) -> Tuple[List[float], int]:
    """Benchmark an output scanner's latency over multiple runs.

    Instantiates the scanner, loads the corresponding test data, and
    measures wall-clock time for each scan invocation.

    Args:
        scanner_name: Name of the output scanner class to benchmark.
        repeat_times: Number of timing iterations.
        use_onnx: Whether to use ONNX Runtime for inference.
        data_dir: Optional path to test data directory.

    Returns:
        A tuple of (latency_list, input_length) where latency_list contains
        per-iteration durations in seconds and input_length is the character
        count of the test output.
    """
    logger.info(
        "Benchmarking output scanner '%s' (%d repeats, onnx=%s)",
        scanner_name,
        repeat_times,
        use_onnx,
    )

    scanner = build_output_scanner(scanner_name, use_onnx=use_onnx)
    prompt, output = get_output_test_data(data_dir)[scanner_name]

    latency_list = timeit.repeat(
        lambda: scanner.scan(prompt, output), number=1, repeat=repeat_times
    )

    logger.info(
        "Output scanner '%s' benchmark complete: %d runs", scanner_name, repeat_times
    )
    return latency_list, len(output)
