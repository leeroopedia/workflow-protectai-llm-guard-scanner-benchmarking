#!/usr/bin/env python3
"""
Benchmark individual LLM Guard scanners for latency, throughput, and variance.

Usage:
    python scripts/run_benchmark.py input PromptInjection
    python scripts/run_benchmark.py output Toxicity --repeat 10
    python scripts/run_benchmark.py input Anonymize --use-onnx --repeat 20

Examples:
    # Benchmark a single input scanner with defaults (5 repeats, PyTorch)
    python scripts/run_benchmark.py input Toxicity

    # Benchmark an output scanner with ONNX and more iterations
    python scripts/run_benchmark.py output Bias --use-onnx --repeat 15

    # List available scanners
    python scripts/run_benchmark.py --list
"""

import argparse
import json
import logging
import sys
from pathlib import Path

# Add project root to path so src is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import torch
import torch._inductor.config

from src.benchmark.runner import benchmark_input_scanner, benchmark_output_scanner
from src.reporting.formatter import format_results
from src.scanners.input_scanners import INPUT_SCANNER_NAMES
from src.scanners.output_scanners import OUTPUT_SCANNER_NAMES

# Configure PyTorch for optimal benchmark performance
torch.set_float32_matmul_precision("high")
torch._inductor.config.fx_graph_cache = True

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def list_scanners() -> None:
    """Print all available scanner names grouped by type."""
    print("Available input scanners:")
    for name in INPUT_SCANNER_NAMES:
        print(f"  - {name}")
    print()
    print("Available output scanners:")
    for name in OUTPUT_SCANNER_NAMES:
        print(f"  - {name}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Benchmark LLM Guard scanners for latency and throughput.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "type",
        nargs="?",
        choices=["input", "output"],
        help="Type of scanner to benchmark.",
    )
    parser.add_argument(
        "scanner",
        nargs="?",
        type=str,
        help="Scanner class name (e.g., PromptInjection, Toxicity).",
    )
    parser.add_argument(
        "--repeat",
        type=int,
        default=5,
        help="Number of timing iterations (default: 5).",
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
        help="Path to test data directory (default: data/).",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all available scanners and exit.",
    )

    args = parser.parse_args()

    if args.list:
        list_scanners()
        return

    if args.type is None or args.scanner is None:
        parser.error("the following arguments are required: type, scanner")

    logger.info(
        "Starting benchmark: type=%s scanner=%s repeat=%d onnx=%s",
        args.type,
        args.scanner,
        args.repeat,
        args.use_onnx,
    )

    if args.type == "input":
        latency_list, length = benchmark_input_scanner(
            args.scanner, args.repeat, args.use_onnx, args.data_dir
        )
    else:
        latency_list, length = benchmark_output_scanner(
            args.scanner, args.repeat, args.use_onnx, args.data_dir
        )

    output = format_results(args.scanner, args.type, latency_list, length)
    print(json.dumps(output, indent=4))

    logger.info("Benchmark complete.")


if __name__ == "__main__":
    main()
