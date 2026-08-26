"""Token counting with explicit tokenizer identity.

Measurement infrastructure only: counts must be attributable to a specific
tokenizer so that context-cost claims are reproducible. This module is never
used to optimize compressor behavior.
"""

from __future__ import annotations

APPROX_LABEL = "approx-words-1.3"
TIKTOKEN_LABEL = "tiktoken/cl100k_base"

_encoder = None
_label = APPROX_LABEL


def _load_encoder() -> None:
    """Try to load tiktoken's cl100k_base encoding; fall back silently."""
    global _encoder, _label
    try:
        import tiktoken

        _encoder = tiktoken.get_encoding("cl100k_base")
        _label = TIKTOKEN_LABEL
    except Exception:  # ImportError, or network failure fetching BPE files
        _encoder = None
        _label = APPROX_LABEL


_load_encoder()


def count_tokens(text: str) -> int:
    """Count tokens using the active tokenizer.

    With tiktoken available this is an exact cl100k_base count; otherwise it
    falls back to the words×1.3 heuristic. Always pair counts with
    :func:`tokenizer_label` when recording them.
    """
    if _encoder is not None:
        return len(_encoder.encode(text))
    return int(len(text.split()) * 1.3)


def tokenizer_label() -> str:
    """Identity of the active tokenizer, for metadata recording."""
    return _label
