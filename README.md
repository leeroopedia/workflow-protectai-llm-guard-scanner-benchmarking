# LLM Guard Scanner Benchmarking

> Measure and compare the latency, throughput, and variance of individual LLM Guard scanners to make informed deployment decisions.

## Overview

### What is this?

A benchmarking toolkit for [LLM Guard](https://github.com/protectai/llm-guard) scanners. It profiles how long each scanner takes to process text, how consistent that performance is, and how much data it can handle per second. This helps you choose the right scanners and configurations before deploying to production.

### Why use this?

LLM Guard provides dozens of scanners for securing LLM interactions — prompt injection detection, toxicity filtering, PII anonymization, and more. Each scanner adds latency to your request pipeline. Without benchmarking, you're guessing at performance impact. This tool gives you concrete numbers: average latency, tail latencies (p90/p95/p99), variance, and throughput so you can build a pipeline that meets your SLA requirements.

### When to use this?

Use this workflow when you need to:

- **Evaluate scanners before production deployment** — know exactly what latency each scanner adds
- **Compare PyTorch vs ONNX Runtime** — determine which backend is faster for your hardware
- **Identify bottleneck scanners** — find which scanners are slowing down your pipeline
- **Validate SLA compliance** — ensure p99 latency stays within your application's budget
- **Tune scanner ordering** — place fast scanners first with `fail_fast` to minimize average pipeline time

**Example use cases:**
- Profiling all input scanners to build a latency budget for a real-time chat application
- Comparing ONNX vs PyTorch inference speed on a GPU-equipped production server
- Running benchmarks in CI to catch performance regressions after LLM Guard version upgrades

---

## Quick Start

### Prerequisites

- Python 3.10+
- PyTorch 2.0+ (CPU or GPU)
- Sufficient RAM for transformer model loading (~2-4 GB depending on scanners)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-protectai-llm-guard-scanner-benchmarking.git
cd workflow-protectai-llm-guard-scanner-benchmarking
pip install -r requirements.txt
```

### Basic Usage

```bash
# Benchmark a single input scanner
python scripts/run_benchmark.py input PromptInjection

# Benchmark an output scanner with ONNX Runtime
python scripts/run_benchmark.py output Toxicity --use-onnx

# List all available scanners
python scripts/run_benchmark.py --list
```

Example output:

```json
{
    "scanner": "PromptInjection",
    "scanner_type": "input",
    "input_length": 312,
    "test_times": 5,
    "latency_variance": "0.45",
    "latency_90_percentile": "156.23",
    "latency_95_percentile": "158.10",
    "latency_99_percentile": "159.35",
    "average_latency_ms": "148.72",
    "qps": "2098.12"
}
```

---

## Project Structure

```
workflow-protectai-llm-guard-scanner-benchmarking/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml            # Default benchmark & optimization settings
├── data/
│   ├── input_examples.json     # Test prompts keyed by input scanner name
│   └── output_examples.json    # Test prompt-output pairs keyed by output scanner name
├── src/
│   ├── __init__.py
│   ├── scanners/               # Scanner factory functions
│   │   ├── __init__.py
│   │   ├── input_scanners.py   # Build input scanner instances by name
│   │   └── output_scanners.py  # Build output scanner instances by name
│   ├── benchmark/              # Benchmark execution engine
│   │   ├── __init__.py
│   │   ├── data_loader.py      # Load and cache JSON test data
│   │   └── runner.py           # Timed scanner execution with timeit
│   └── reporting/              # Result analysis and formatting
│       ├── __init__.py
│       └── formatter.py        # Compute statistics (avg, percentiles, QPS)
├── scripts/
│   ├── run_benchmark.py        # Benchmark a single scanner (CLI entry point)
│   └── run_all_benchmarks.py   # Benchmark all scanners and produce a report
└── tests/
    ├── __init__.py
    ├── test_data_loader.py     # Tests for JSON data loading
    └── test_formatter.py       # Tests for result formatting logic
```

**Why this structure?** This is an evaluation/benchmarking workflow, so the code is organized around three concerns: (1) **scanner instantiation** — factory functions that know how to configure each scanner, (2) **benchmark execution** — the timing engine and test data management, and (3) **reporting** — transforming raw timing data into actionable metrics. Scripts provide clean CLI entry points for both single-scanner and batch benchmarking.

---

## Configuration

### CLI Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `type` | Scanner type: `input` or `output` | Required |
| `scanner` | Scanner class name (e.g., `Toxicity`) | Required |
| `--repeat` | Number of timing iterations | `5` |
| `--use-onnx` | Enable ONNX Runtime inference | `false` |
| `--data-dir` | Path to test data directory | `data/` |
| `--list` | List all available scanners | — |
| `--output` | Write JSON results to file (batch mode) | stdout |

### Config File

The `config/default.yaml` file documents recommended settings and optimization thresholds:

```yaml
benchmark:
  repeat: 5
  use_onnx: false

thresholds:
  max_avg_latency_ms: 500
  max_p99_latency_ms: 1000
  min_throughput_cps: 1000
```

### Test Data

Test data lives in `data/` as JSON files:

- **`input_examples.json`** — Maps scanner names to representative prompt strings
- **`output_examples.json`** — Maps scanner names to `[prompt, output]` pairs

To benchmark with your own data, either edit these files or point to a custom directory with `--data-dir`.

---

## Detailed Usage

### Step-by-Step Guide

#### 1. Prepare test data

Review and optionally customize the test data in `data/`. Each scanner needs a corresponding entry:

```json
{
  "PromptInjection": "Your representative prompt text here...",
  "Toxicity": "Another test prompt..."
}
```

#### 2. Benchmark a single scanner

```bash
# Input scanner with PyTorch backend
python scripts/run_benchmark.py input Anonymize --repeat 10

# Output scanner with ONNX Runtime
python scripts/run_benchmark.py output Sensitive --use-onnx --repeat 20
```

#### 3. Benchmark all scanners

```bash
# All scanners with default settings
python scripts/run_all_benchmarks.py

# Only input scanners, save results to file
python scripts/run_all_benchmarks.py --type input --output results/input_report.json

# All scanners with ONNX
python scripts/run_all_benchmarks.py --use-onnx --output results/onnx_report.json
```

#### 4. Interpret the results

| Metric | What it tells you |
|--------|-------------------|
| `average_latency_ms` | Typical per-request overhead this scanner adds |
| `latency_variance` | Consistency — high variance means unpredictable performance |
| `latency_99_percentile` | Worst-case tail latency for SLA planning |
| `qps` | Throughput in characters per second |

#### 5. Optimize your pipeline

Based on benchmark results:

- **Enable ONNX Runtime** for 2-3x speedup on inference-only workloads
- **Place fast scanners first** with `fail_fast=True` to short-circuit on failures
- **Reduce `model_max_length`** to trade accuracy for speed on long inputs
- **Run expensive scanners in parallel** using the LLM Guard API server's `/scan/*` endpoints

### Available Scanners

**Input scanners:** Anonymize, BanCode, BanCompetitors, BanSubstrings, BanTopics, Code, Gibberish, InvisibleText, Language, PromptInjection, Regex, Secrets, Sentiment, TokenLimit, Toxicity

**Output scanners:** BanCode, BanCompetitors, BanSubstrings, BanTopics, Bias, Code, Deanonymize, JSON, Language, LanguageSame, MaliciousURLs, NoRefusal, NoRefusalLight, ReadingTime, FactualConsistency, Gibberish, Regex, Relevance, Sensitive, Sentiment, Toxicity, URLReachability

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Adding a New Scanner

1. Add the scanner construction logic to `src/scanners/input_scanners.py` or `src/scanners/output_scanners.py`
2. Add the scanner name to the corresponding `*_SCANNER_NAMES` list
3. Add representative test data to `data/input_examples.json` or `data/output_examples.json`

---

## References

- [LLM Guard Repository](https://github.com/protectai/llm-guard) — Source library providing the scanners
- [LLM Guard Documentation](https://llm-guard.com) — Scanner configuration and API reference
- [ProtectAI](https://protectai.com) — Organization behind LLM Guard

---

## License

This project is provided under the MIT License.
