"""The claim schema.

There are two claim types because they have different levels of trust:

  ClaimDraft  what a language model proposes. It includes a quote we have not checked.
  Claim       what Chronos stores. Its evidence has been found in the source text.
"""

from datetime import date
from typing import Literal, Self

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


class ClaimFields(BaseModel):
    """What a claim says, and when and where it applies."""

    # Reject unknown fields, so a model inventing keys is an error, not silent data loss.
    model_config = ConfigDict(extra="forbid")

    subject: str = Field(min_length=1)
    predicate: str = Field(pattern=r"^[a-z][a-z0-9_]*$")  # snake_case
    object: str = Field(min_length=1)
    scope: dict[str, str] = Field(default_factory=dict)

    # Valid time: when this is true in the real world. None means unknown or open-ended.
    # valid_from is included and valid_to is excluded, so one claim can end on the
    # same day its replacement starts without the two overlapping.
    valid_from: date | None = None
    valid_to: date | None = None

    @model_validator(mode="after")
    def check_valid_interval(self) -> Self:
        if self.valid_from and self.valid_to and self.valid_to <= self.valid_from:
            raise ValueError("valid_to must be after valid_from")
        return self


class ClaimDraft(ClaimFields):
    quote: str = Field(min_length=1)


class Evidence(BaseModel):
    """A passage in one document version: text[start:end] == quote."""

    source_id: str
    document_version: str
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    quote: str = Field(min_length=1)


class Claim(ClaimFields):
    claim_id: str
    evidence: Evidence
    # Observation time: when Chronos learned this. Must include a timezone.
    observed_at: AwareDatetime
    status: Literal["unverified", "verified", "superseded", "rejected"] = "unverified"
    # Stays None until we have a defined process for producing it (PRD 7.2).
    confidence: float | None = Field(default=None, ge=0, le=1)
