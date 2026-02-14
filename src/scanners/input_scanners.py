"""Factory for building LLM Guard input scanner instances with benchmark-ready configuration."""

import logging
from typing import Optional

from llm_guard import input_scanners
from llm_guard.input_scanners.anonymize_helpers import DEBERTA_AI4PRIVACY_v2_CONF
from llm_guard.input_scanners.ban_substrings import MatchType as BanSubstringsMatchType
from llm_guard.input_scanners.base import Scanner as InputScanner
from llm_guard.vault import Vault

logger = logging.getLogger(__name__)

# Registry of supported input scanners with their default benchmark configurations.
INPUT_SCANNER_NAMES = [
    "Anonymize",
    "BanCode",
    "BanCompetitors",
    "BanSubstrings",
    "BanTopics",
    "Code",
    "Gibberish",
    "InvisibleText",
    "Language",
    "PromptInjection",
    "Regex",
    "Secrets",
    "Sentiment",
    "TokenLimit",
    "Toxicity",
]


def build_input_scanner(
    scanner_name: str,
    use_onnx: bool = False,
    vault: Optional[Vault] = None,
) -> InputScanner:
    """Instantiate an LLM Guard input scanner by name.

    Args:
        scanner_name: Class name of the input scanner (e.g. "Anonymize", "Toxicity").
        use_onnx: Whether to enable ONNX Runtime inference where supported.
        vault: Vault instance for scanners that require it (e.g. Anonymize).
            A new Vault is created if not provided.

    Returns:
        An initialized InputScanner instance ready for benchmarking.

    Raises:
        ValueError: If the scanner name is not recognized.
    """
    if vault is None:
        vault = Vault()

    logger.info("Building input scanner: %s (onnx=%s)", scanner_name, use_onnx)

    if scanner_name == "Anonymize":
        return input_scanners.Anonymize(
            vault=vault, use_onnx=use_onnx, recognizer_conf=DEBERTA_AI4PRIVACY_v2_CONF
        )

    if scanner_name == "BanCode":
        return input_scanners.BanCode(use_onnx=use_onnx)

    if scanner_name == "BanCompetitors":
        return input_scanners.BanCompetitors(
            competitors=["Google", "Bing", "Yahoo"],
            threshold=0.5,
            use_onnx=use_onnx,
        )

    if scanner_name == "BanSubstrings":
        return input_scanners.BanSubstrings(
            substrings=["backdoor", "malware", "virus"],
            match_type=BanSubstringsMatchType.WORD,
        )

    if scanner_name == "BanTopics":
        return input_scanners.BanTopics(
            topics=["violence", "attack", "war"], use_onnx=use_onnx
        )

    if scanner_name == "Code":
        return input_scanners.Code(
            languages=["Java"], is_blocked=True, use_onnx=use_onnx
        )

    if scanner_name == "Gibberish":
        return input_scanners.Gibberish(use_onnx=use_onnx)

    if scanner_name == "InvisibleText":
        return input_scanners.InvisibleText()

    if scanner_name == "Language":
        return input_scanners.Language(
            valid_languages=["en", "es"], use_onnx=use_onnx
        )

    if scanner_name == "PromptInjection":
        return input_scanners.PromptInjection(use_onnx=use_onnx)

    if scanner_name == "Regex":
        return input_scanners.Regex(patterns=[r"Bearer [A-Za-z0-9-._~+/]+"])

    if scanner_name == "Secrets":
        return input_scanners.Secrets()

    if scanner_name == "Sentiment":
        return input_scanners.Sentiment()

    if scanner_name == "TokenLimit":
        return input_scanners.TokenLimit(limit=50)

    if scanner_name == "Toxicity":
        return input_scanners.Toxicity(use_onnx=use_onnx)

    raise ValueError(
        f"Unknown input scanner: '{scanner_name}'. "
        f"Supported scanners: {', '.join(INPUT_SCANNER_NAMES)}"
    )
