"""Questions about time, asked of a list of claims.

  known_at(claims, moment)  what did Chronos believe at that moment?  (observation time)
  valid_on(claims, day)     what was true in the world on that day?   (valid time)

Combine them to ask both at once. "Based on what we knew in September, what was
true in August?" is valid_on(known_at(claims, september), august).
"""

from collections.abc import Iterable
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel

from claims.models import Claim


class ValidOn(BaseModel):
    """Claims that may hold on a day. Claims known not to hold are left out."""

    valid: list[Claim] = []
    # Kept apart from valid, so a missing date is never presented as a fact.
    unknown: list[Claim] = []


def known_at(claims: Iterable[Claim], moment: datetime) -> list[Claim]:
    """Return the claims Chronos held at a moment, which must include a timezone."""
    return [
        claim
        for claim in claims
        if claim.observed_at <= moment and (claim.replaced_at is None or moment < claim.replaced_at)
    ]


def validity_on(claim: Claim, day: date) -> Literal["valid", "not_valid", "unknown"]:
    """Say whether one claim holds on a day, using only the dates it states."""
    if claim.valid_to and day >= claim.valid_to:
        return "not_valid"
    if claim.valid_from is None:
        return "unknown"  # We don't know if it had started yet.
    # No valid_to means no known end, so the claim still counts as valid.
    return "valid" if day >= claim.valid_from else "not_valid"


def valid_on(claims: Iterable[Claim], day: date) -> ValidOn:
    """Return the claims that hold on a day, and those whose dates can't tell us.

    This ignores observation time. Pass the output of known_at, or replaced
    versions of a claim will be included too.
    """
    result = ValidOn()
    for claim in claims:
        validity = validity_on(claim, day)
        if validity == "valid":
            result.valid.append(claim)
        elif validity == "unknown":
            result.unknown.append(claim)
    return result


def revise_validity(
    claim: Claim, *, valid_from: date | None, valid_to: date | None, at: datetime
) -> tuple[Claim, Claim]:
    """Correct a claim's dates without losing what Chronos believed before.

    Returns (old, new). Keep both: old answers questions about moments before `at`,
    and new answers questions from `at` onwards. They share a claim_id. The original
    claim is not changed.
    """
    if claim.replaced_at is not None:
        raise ValueError("this version was already replaced; revise the current one")

    # model_validate, unlike model_copy, runs the checks on the changed values.
    fields = claim.model_dump()
    old = Claim.model_validate({**fields, "replaced_at": at})
    new = Claim.model_validate(
        {**fields, "valid_from": valid_from, "valid_to": valid_to, "observed_at": at}
    )
    return old, new
