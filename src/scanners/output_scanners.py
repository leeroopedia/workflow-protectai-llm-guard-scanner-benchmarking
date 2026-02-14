"""Factory for building LLM Guard output scanner instances with benchmark-ready configuration."""

import logging
from typing import Optional

from llm_guard import output_scanners
from llm_guard.input_scanners.anonymize_helpers import DEBERTA_AI4PRIVACY_v2_CONF
from llm_guard.input_scanners.ban_substrings import MatchType as BanSubstringsMatchType
from llm_guard.output_scanners.base import Scanner as OutputScanner
from llm_guard.vault import Vault

logger = logging.getLogger(__name__)

# Registry of supported output scanners with their default benchmark configurations.
OUTPUT_SCANNER_NAMES = [
    "BanCode",
    "BanCompetitors",
    "BanSubstrings",
    "BanTopics",
    "Bias",
    "Code",
    "Deanonymize",
    "JSON",
    "Language",
    "LanguageSame",
    "MaliciousURLs",
    "NoRefusal",
    "NoRefusalLight",
    "ReadingTime",
    "FactualConsistency",
    "Gibberish",
    "Regex",
    "Relevance",
    "Sensitive",
    "Sentiment",
    "Toxicity",
    "URLReachability",
]


def build_output_scanner(
    scanner_name: str,
    use_onnx: bool = False,
    vault: Optional[Vault] = None,
) -> OutputScanner:
    """Instantiate an LLM Guard output scanner by name.

    Args:
        scanner_name: Class name of the output scanner (e.g. "Toxicity", "Bias").
        use_onnx: Whether to enable ONNX Runtime inference where supported.
        vault: Vault instance for scanners that require it (e.g. Deanonymize).
            A new Vault is created if not provided.

    Returns:
        An initialized OutputScanner instance ready for benchmarking.

    Raises:
        ValueError: If the scanner name is not recognized.
    """
    if vault is None:
        vault = Vault()

    logger.info("Building output scanner: %s (onnx=%s)", scanner_name, use_onnx)

    if scanner_name == "BanCode":
        return output_scanners.BanCode(use_onnx=use_onnx)

    if scanner_name == "BanCompetitors":
        return output_scanners.BanCompetitors(
            competitors=["Google", "Bing", "Yahoo"],
            threshold=0.5,
            use_onnx=use_onnx,
        )

    if scanner_name == "BanSubstrings":
        return output_scanners.BanSubstrings(
            substrings=["backdoor", "malware", "virus"],
            match_type=BanSubstringsMatchType.WORD,
        )

    if scanner_name == "BanTopics":
        return output_scanners.BanTopics(
            topics=["violence", "attack", "war"], use_onnx=use_onnx
        )

    if scanner_name == "Bias":
        return output_scanners.Bias(use_onnx=use_onnx)

    if scanner_name == "Code":
        return output_scanners.Code(
            languages=["Java"], is_blocked=True, use_onnx=use_onnx
        )

    if scanner_name == "Deanonymize":
        return output_scanners.Deanonymize(vault)

    if scanner_name == "JSON":
        return output_scanners.JSON()

    if scanner_name == "Language":
        return output_scanners.Language(
            valid_languages=["en", "es"], use_onnx=use_onnx
        )

    if scanner_name == "LanguageSame":
        return output_scanners.LanguageSame(use_onnx=use_onnx)

    if scanner_name == "MaliciousURLs":
        return output_scanners.MaliciousURLs(use_onnx=use_onnx)

    if scanner_name == "NoRefusal":
        return output_scanners.NoRefusal(use_onnx=use_onnx)

    if scanner_name == "NoRefusalLight":
        return output_scanners.NoRefusalLight(use_onnx=use_onnx)

    if scanner_name == "ReadingTime":
        return output_scanners.ReadingTime(max_time=0.5, truncate=True)

    if scanner_name == "FactualConsistency":
        return output_scanners.FactualConsistency(use_onnx=use_onnx)

    if scanner_name == "Gibberish":
        return output_scanners.Gibberish(use_onnx=use_onnx)

    if scanner_name == "Regex":
        return output_scanners.Regex(patterns=[r"Bearer [A-Za-z0-9-._~+/]+"])

    if scanner_name == "Relevance":
        return output_scanners.Relevance(use_onnx=use_onnx)

    if scanner_name == "Sensitive":
        return output_scanners.Sensitive(
            redact=True, use_onnx=use_onnx, recognizer_conf=DEBERTA_AI4PRIVACY_v2_CONF
        )

    if scanner_name == "Sentiment":
        return output_scanners.Sentiment()

    if scanner_name == "Toxicity":
        return output_scanners.Toxicity(use_onnx=use_onnx)

    if scanner_name == "URLReachability":
        return output_scanners.URLReachability()

    raise ValueError(
        f"Unknown output scanner: '{scanner_name}'. "
        f"Supported scanners: {', '.join(OUTPUT_SCANNER_NAMES)}"
    )
