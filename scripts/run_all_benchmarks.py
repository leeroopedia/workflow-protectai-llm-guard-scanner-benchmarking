#!/usr/bin/env python3
"""
Run benchmarks for all available scanners and produce a combined report.

Usage:
    python scripts/run_all_benchmarks.py
    python scripts/run_all_benchmarks.py --repeat 10 --use-onnx
    python scripts/run_all_benchmarks.py --type input
    python scripts/run_all_benchmarks.py --output results/report.json
"""

import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import torch
import torch._inductor.config

from src.benchmark.runner import benchmark_input_scanner, benchmark_output_scanner
from src.reporting.formatter import format_results
from src.scanners.input_scanners import INPUT_SCANNER_NAMES
from src.scanners.output_scanners import OUTPUT_SCANNER_NAMES

torch.set_float32_matmul_precision("high")
torch._inductor.config.fx_graph_cache = True

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run benchmarks for all available LLM Guard scanners.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--type",
        choices=["input", "output", "all"],
        default="all",
        help="Which scanner types to benchmark (default: all).",
    )
    parser.add_argument(
        "--repeat",
        type=int,
        default=5,
        help="Number of timing iterations per scanner (default: 5).",
    )
    parser.add_argument(
        "--use-onnx",
        action="store_true",
        default=False,
        help="Enable ONNX Runtime inference where supported.",
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default="",
        help="Path to test data directory.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="",
        help="Path to write JSON results (prints to stdout if not specified).",
    )

    args = parser.parse_args()
    all_results = []

    if args.type in ("input", "all"):
        for scanner_name in INPUT_SCANNER_NAMES:
            logger.info("Benchmarking input scanner: %s", scanner_name)
            try:
                latency_list, length = benchmark_input_scanner(
                    scanner_name, args.repeat, args.use_onnx, args.data_dir
                )
                result = format_results(scanner_name, "input", latency_list, length)
                all_results.append(result)
            except Exception as e:
                logger.error("Failed to benchmark input/%s: %s", scanner_name, e)
                all_results.append({
                    "scanner": scanner_name,
                    "scanner_type": "input",
                    "error": str(e),
                })

    if args.type in ("output", "all"):
        for scanner_name in OUTPUT_SCANNER_NAMES:
            logger.info("Benchmarking output scanner: %s", scanner_name)
            try:
                latency_list, length = benchmark_output_scanner(
                    scanner_name, args.repeat, args.use_onnx, args.data_dir
                )
                result = format_results(scanner_name, "output", latency_list, length)
                all_results.append(result)
            except Exception as e:
                logger.error("Failed to benchmark output/%s: %s", scanner_name, e)
                all_results.append({
                    "scanner": scanner_name,
                    "scanner_type": "output",
                    "error": str(e),
                })

    report = json.dumps(all_results, indent=4)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(report, encoding="utf-8")
        logger.info("Results written to %s", args.output)
    else:
        print(report)

    logger.info("All benchmarks complete. %d scanners processed.", len(all_results))


if __name__ == "__main__":
    main()
