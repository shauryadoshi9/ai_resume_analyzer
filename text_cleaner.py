"""
text_cleaner.py
----------------
Cleans and normalizes raw resume text while preserving important
technical symbols (C++, C#, .NET, etc.).
"""

import re

# Technical tokens that must NOT be stripped of their special characters
PROTECTED_TOKENS = ["c++", "c#", ".net", "node.js", "asp.net", "vue.js"]


def _protect_tokens(text: str) -> str:
    """Temporarily replace protected tokens with safe placeholders."""
    for i, token in enumerate(PROTECTED_TOKENS):
        placeholder = f"__PROTECTED_{i}__"
        text = re.sub(re.escape(token), placeholder, text, flags=re.IGNORECASE)
    return text


def _restore_tokens(text: str) -> str:
    """Restore protected tokens from placeholders."""
    for i, token in enumerate(PROTECTED_TOKENS):
        placeholder = f"__protected_{i}__"
        text = text.replace(placeholder, token)
    return text


def clean_text(raw_text: str) -> str:
    """
    Clean and normalize resume text:
    - Lowercase
    - Remove extra whitespace / repeated newlines
    - Remove unnecessary symbols (bullets, special chars)
    - Preserve important technical symbols like C++, C#, .NET
    """
    if not raw_text:
        return ""

    text = raw_text

    # Step 1: protect special technical tokens
    text = _protect_tokens(text)

    # Step 2: lowercase everything
    text = text.lower()

    # Step 3: remove bullet characters and common symbols (but not . / + / # which
    # might still appear inside placeholders, so this is safe now)
    text = re.sub(r"[•●▪◦‣∙·]", " ", text)
    text = re.sub(r"[^a-z0-9\s@,.\-_/]", " ", text)

    # Step 4: collapse repeated whitespace
    text = re.sub(r"\s+", " ", text).strip()

    # Step 5: restore protected tokens
    text = _restore_tokens(text)

    return text


def split_into_lines(raw_text: str) -> list[str]:
    """Split raw text into non-empty stripped lines (useful for section detection)."""
    return [line.strip() for line in raw_text.splitlines() if line.strip()]


if __name__ == "__main__":
    sample = """
    JOHN DOE
    Email: john@example.com

    SKILLS
    • Python, C++, C#
    • Machine Learning, .NET Framework
    """
    print(clean_text(sample))
