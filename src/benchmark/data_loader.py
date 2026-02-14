"""Load and cache benchmark test data from JSON files."""

import json
import logging
from functools import lru_cache
from pathlib import Path
from typing import Dict, Tuple

logger = logging.getLogger(__name__)

# Default data directory relative to project root.
_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"


@lru_cache(maxsize=None)
def get_input_test_data(data_dir: str = "") -> Dict[str, str]:
    """Load input scanner test data from JSON.

    Each key is a scanner name, and the value is a representative prompt string.

    Args:
        data_dir: Path to directory containing input_examples.json.
            Defaults to the project's data/ directory.

    Returns:
        Dictionary mapping scanner name to sample prompt text.
    """
    data_path = Path(data_dir) if data_dir else _DATA_DIR
    filepath = data_path / "input_examples.json"
    logger.info("Loading input test data from %s", filepath)

    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=None)
def get_output_test_data(data_dir: str = "") -> Dict[str, Tuple[str, str]]:
    """Load output scanner test data from JSON.

    Each key is a scanner name, and the value is a (prompt, output) pair.

    Args:
        data_dir: Path to directory containing output_examples.json.
            Defaults to the project's data/ directory.

    Returns:
        Dictionary mapping scanner name to (prompt, output) tuple.
    """
    data_path = Path(data_dir) if data_dir else _DATA_DIR
    filepath = data_path / "output_examples.json"
    logger.info("Loading output test data from %s", filepath)

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    return {key: tuple(value) for key, value in data.items()}
