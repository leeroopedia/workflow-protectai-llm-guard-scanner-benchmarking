"""Tests for benchmark data loading."""

import json
import tempfile
from pathlib import Path

from src.benchmark.data_loader import get_input_test_data, get_output_test_data


def test_get_input_test_data_loads_json():
    """Verify input test data loads and returns a dict of scanner_name -> prompt."""
    with tempfile.TemporaryDirectory() as tmpdir:
        data = {"TestScanner": "Sample prompt text"}
        filepath = Path(tmpdir) / "input_examples.json"
        filepath.write_text(json.dumps(data), encoding="utf-8")

        # Clear lru_cache by calling with unique data_dir
        result = get_input_test_data(tmpdir)

        assert isinstance(result, dict)
        assert "TestScanner" in result
        assert result["TestScanner"] == "Sample prompt text"


def test_get_output_test_data_loads_tuples():
    """Verify output test data loads and converts arrays to tuples."""
    with tempfile.TemporaryDirectory() as tmpdir:
        data = {"TestScanner": ["prompt text", "output text"]}
        filepath = Path(tmpdir) / "output_examples.json"
        filepath.write_text(json.dumps(data), encoding="utf-8")

        result = get_output_test_data(tmpdir)

        assert isinstance(result, dict)
        assert "TestScanner" in result
        assert result["TestScanner"] == ("prompt text", "output text")
        assert isinstance(result["TestScanner"], tuple)
