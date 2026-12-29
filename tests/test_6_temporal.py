from datetime import UTC, date, datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from claims.models import Claim
from claims.temporal import known_at, revise_validity, valid_on, validity_on

JANUARY = datetime(2025, 1, 15, tzinfo=UTC)
AUGUST = datetime(2025, 8, 15, tzinfo=UTC)
SEPTEMBER = datetime(2025, 9, 10, tzinfo=UTC)
JULY_1 = date(2025, 7, 1)


def make_claim(object="30 days", observed_at=JANUARY, **fields):
    return Claim(
        claim_id=object,
        subject="Refund policy",
        predicate="refund_window",
        object=object,
        observed_at=observed_at,
        evidence={"source_id": "policy", "document_version": "1", "start": 0, "end": 1, "quote": "q"},
        **fields,
    )


def objects(claims):
    return [claim.object for claim in claims]


@pytest.mark.parametrize(
    ("valid_from", "valid_to", "day", "expected"),
    [
        ("2025-01-01", "2025-07-01", "2024-12-31", "not_valid"),
        ("2025-01-01", "2025-07-01", "2025-01-01", "valid"),  # the start is included
        ("2025-01-01", "2025-07-01", "2025-06-30", "valid"),
        ("2025-01-01", "2025-07-01", "2025-07-01", "not_valid"),  # the end is excluded
        ("2025-01-01", None, "2030-01-01", "valid"),  # no known end
        ("2025-01-01", None, "2024-12-31", "not_valid"),
        (None, "2025-07-01", "2025-06-30", "unknown"),  # it may not have started
        (None, "2025-07-01", "2025-07-01", "not_valid"),
        (None, None, "2025-07-01", "unknown"),
    ],
)
def test_validity_on(valid_from, valid_to, day, expected):
    claim = make_claim(valid_from=valid_from, valid_to=valid_to)
    assert validity_on(claim, date.fromisoformat(day)) == expected


def test_valid_on_separates_unknown_and_drops_not_valid():
    claims = [
        make_claim("current", valid_from="2025-01-01"),
        make_claim("undated"),
        make_claim("ended", valid_to="2025-01-01"),
    ]
    result = valid_on(claims, JULY_1)
    assert objects(result.valid) == ["current"]
    assert objects(result.unknown) == ["undated"]


def test_known_at_starts_when_observed_and_ends_when_replaced():
    claim = make_claim(replaced_at=SEPTEMBER)
    tick = timedelta(microseconds=1)
    assert known_at([claim], JANUARY - tick) == []
    assert known_at([claim], JANUARY) == [claim]
    assert known_at([claim], SEPTEMBER - tick) == [claim]
    assert known_at([claim], SEPTEMBER) == []


def test_known_at_compares_moments_across_timezones():
    india = timezone(timedelta(hours=5, minutes=30))
    claim = make_claim(observed_at=datetime(2025, 1, 15, 5, 30, tzinfo=india))  # midnight UTC
    assert known_at([claim], JANUARY) == [claim]


def test_times_without_a_timezone_are_rejected():
    naive = datetime(2025, 1, 15)
    with pytest.raises(ValidationError):
        make_claim(observed_at=naive)
    with pytest.raises(ValidationError):
        make_claim(replaced_at=datetime(2025, 9, 10))
    with pytest.raises(TypeError):
        known_at([make_claim()], naive)


def test_change_learned_late_answers_both_prd_questions():
    """PRD 7.3: a change takes effect in July, but Chronos only learns in September."""
    original = make_claim("30 days", valid_from="2025-01-01")
    old, ended = revise_validity(
        original, valid_from=original.valid_from, valid_to=JULY_1, at=SEPTEMBER
    )
    amended = make_claim("14 days", observed_at=SEPTEMBER, valid_from=JULY_1)
    claims = [old, ended, amended]
    day = AUGUST.date()

    # What did Chronos know in August?
    assert objects(valid_on(known_at(claims, AUGUST), day).valid) == ["30 days"]
    # Based on what we know now, what was valid in August?
    assert objects(valid_on(known_at(claims, SEPTEMBER), day).valid) == ["14 days"]
    # The old policy is still the right answer for June.
    assert objects(valid_on(known_at(claims, SEPTEMBER), date(2025, 6, 1)).valid) == ["30 days"]


def test_revision_keeps_the_original_and_its_identity():
    original = make_claim(valid_from="2025-01-01")
    before = original.model_copy(deep=True)
    old, new = revise_validity(original, valid_from=None, valid_to=JULY_1, at=SEPTEMBER)

    assert original == before
    assert old == original.model_copy(update={"replaced_at": SEPTEMBER})
    assert new.claim_id == original.claim_id
    assert new.evidence == original.evidence
    assert (new.valid_from, new.valid_to) == (None, JULY_1)
    assert (new.observed_at, new.replaced_at) == (SEPTEMBER, None)


def test_invalid_revisions_are_refused():
    claim = make_claim(valid_from="2025-01-01")
    with pytest.raises(ValidationError):  # the dates run backwards
        revise_validity(claim, valid_from=JULY_1, valid_to=date(2025, 1, 1), at=SEPTEMBER)
    with pytest.raises(ValidationError):  # corrected before it was first observed
        revise_validity(claim, valid_from=None, valid_to=None, at=JANUARY)

    old, _ = revise_validity(claim, valid_from=None, valid_to=None, at=AUGUST)
    with pytest.raises(ValueError, match="already replaced"):
        revise_validity(old, valid_from=None, valid_to=None, at=SEPTEMBER)
