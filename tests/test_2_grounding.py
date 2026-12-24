from extraction.grounding import locate_quote

TEXT = "Library X supports Python 3.9 and\nPython 3.10. It is fast."


def test_exact_quote():
    start, end = locate_quote(TEXT, "It is fast.")
    assert TEXT[start:end] == "It is fast."


def test_quote_across_a_line_break():
    start, end = locate_quote(TEXT, "Python 3.9 and Python 3.10.")
    assert TEXT[start:end] == "Python 3.9 and\nPython 3.10."


def test_invented_quote():
    assert locate_quote(TEXT, "Library X supports Python 3.12") is None


def test_dot_is_not_a_wildcard():
    assert locate_quote("Python 3x10", "Python 3.10") is None


def test_blank_quote():
    assert locate_quote(TEXT, "  ") is None
