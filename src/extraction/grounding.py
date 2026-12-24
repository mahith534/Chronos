"""Check that a quote really appears in the source text."""

import re


def locate_quote(text: str, quote: str) -> tuple[int, int] | None:
    """Return (start, end) of the first match of quote in text, or None.

    Any run of whitespace in the quote matches any run of whitespace in the text,
    because models often turn a line break into a space. Everything else, including
    case and punctuation, must match exactly. A blank quote returns None.
    """
    words = quote.split()
    if not words:
        return None
    # re.escape makes "3.10" match a literal dot, not "any character".
    pattern = r"\s+".join(re.escape(word) for word in words)
    match = re.search(pattern, text)
    return match.span() if match else None
