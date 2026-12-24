import pytest
from pydantic import ValidationError

from claims.models import ClaimDraft

BASE = {"subject": "Library X", "predicate": "supports_python_version", "object": "3.10", "quote": "q"}


def test_open_ended_interval_is_allowed():
    assert ClaimDraft(**BASE, valid_from="2025-01-01").valid_to is None


def test_forward_interval_is_allowed():
    ClaimDraft(**BASE, valid_from="2025-01-01", valid_to="2025-01-02")


@pytest.mark.parametrize("valid_to", ["2024-12-31", "2025-01-01"])
def test_backwards_or_empty_interval_is_rejected(valid_to):
    with pytest.raises(ValidationError):
        ClaimDraft(**BASE, valid_from="2025-01-01", valid_to=valid_to)


def test_invented_field_is_rejected():
    with pytest.raises(ValidationError):
        ClaimDraft(**BASE, certainty="very")
