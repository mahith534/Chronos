"""Ask what was true, and what Chronos knew, when a change is learned late.

A policy changes on 1 July, but Chronos only reads about it on 10 September.
Run from the project folder: python examples/temporal_queries.py
"""

import json
import sys
from datetime import UTC, date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from claims.temporal import known_at, revise_validity, valid_on
from extraction.extractor import Document, extract_claims


def read(version, text, days, valid_from, observed_at):
    """Extract one claim. The lambda stands in for a language model."""
    proposal = {
        "subject": "Refund policy", "predicate": "refund_window", "object": days,
        "valid_from": valid_from, "quote": text,
    }
    document = Document(source_id="refund-policy", version=version, text=text)
    [claim] = extract_claims(document, lambda prompt: json.dumps([proposal]), observed_at).claims
    return claim


january = datetime(2025, 1, 15, tzinfo=UTC)
august = datetime(2025, 8, 15, tzinfo=UTC)
september = datetime(2025, 9, 10, tzinfo=UTC)

first = read("1", "From 1 January 2025, refunds are allowed for 30 days.", "30 days", "2025-01-01", january)
second = read("2", "From 1 July 2025, refunds are allowed for 14 days.", "14 days", "2025-07-01", september)

# Chronos can't yet notice that the second claim replaces the first, so we say so here.
old, ended = revise_validity(
    first, valid_from=first.valid_from, valid_to=second.valid_from, at=september
)
claims = [old, ended, second]


def show(question, known, day):
    answer = valid_on(known_at(claims, known), day)
    print(question, "->", ", ".join(claim.object for claim in answer.valid))


show("In August, what did Chronos think the policy was?      ", august, august.date())
show("Knowing what we know now, what was it in August?       ", september, august.date())
show("Knowing what we know now, what was it in June?         ", september, date(2025, 6, 1))
