"""Log normalization utilities matching internal/normalizer."""

import re

_ANSI_PATTERN = re.compile(r"\x1b\[[0-9;]*[a-zA-Z]")


def normalize(raw_input: str) -> str:
    """Strip ANSI escape sequences and normalize line endings and outer whitespace."""
    cleaned = _ANSI_PATTERN.sub("", raw_input)
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")
    return cleaned.strip()
