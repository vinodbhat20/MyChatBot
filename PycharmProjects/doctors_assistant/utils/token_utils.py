"""
token_utils – accurate token counting using tiktoken.

gpt-4o and gpt-4o-mini both use the "o200k_base" encoding.
Falls back gracefully if tiktoken is unavailable (rough estimate).
"""

from __future__ import annotations

try:
    import tiktoken
    _TIKTOKEN_AVAILABLE = True
except ImportError:
    _TIKTOKEN_AVAILABLE = False

from config import OPENAI_MODEL

_encoder = None


def _get_encoder():
    global _encoder
    if _encoder is None:
        try:
            _encoder = tiktoken.encoding_for_model(OPENAI_MODEL)
        except (KeyError, Exception):
            _encoder = tiktoken.get_encoding("o200k_base")
    return _encoder


def _rough_count(text: str) -> int:
    """Rough fallback: ~4 chars per token."""
    return max(1, len(text) // 4)


def count_text_tokens(text: str) -> int:
    """Return the token count for a plain string."""
    if not text:
        return 0
    if not _TIKTOKEN_AVAILABLE:
        return _rough_count(text)
    return len(_get_encoder().encode(text))


def count_messages_tokens(messages: list[dict]) -> int:
    """
    Estimate total tokens for a messages list using the ChatML format:
      - 4 tokens overhead per message
      - actual token counts for string fields
      - 2 tokens for reply priming
    """
    total = 2  # reply priming
    for msg in messages:
        total += 4  # per-message overhead
        content = msg.get("content")
        if isinstance(content, str):
            total += count_text_tokens(content)
        elif isinstance(content, list):
            for part in content:
                if isinstance(part, dict):
                    total += count_text_tokens(part.get("text", ""))

        # Tool call messages carry function name + arguments
        tool_calls = msg.get("tool_calls")
        if tool_calls:
            for tc in tool_calls:
                if isinstance(tc, dict):
                    fn = tc.get("function", {})
                    total += count_text_tokens(fn.get("name", ""))
                    total += count_text_tokens(fn.get("arguments", ""))
                else:
                    # Pydantic model (from model_dump not called yet)
                    fn = getattr(tc, "function", None)
                    if fn:
                        total += count_text_tokens(getattr(fn, "name", ""))
                        total += count_text_tokens(getattr(fn, "arguments", ""))
    return total