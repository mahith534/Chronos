"""Score a local model's extracted claims against the hand-written labels.

Run with: python -m evaluation.extraction [model name]
"""

import json
import sys
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel

from claims.models import ClaimDraft, ClaimFields
from extraction.extractor import Document, extract_claims
from extraction.ollama_model import DEFAULT_MODEL, OllamaModel

BENCHMARKS = Path(__file__).parents[2] / "datasets" / "benchmarks"


class Score(BaseModel):
    correct: int = 0
    predicted: int = 0
    expected: int = 0

    def __add__(self, other: "Score") -> "Score":
        return Score(
            correct=self.correct + other.correct,
            predicted=self.predicted + other.predicted,
            expected=self.expected + other.expected,
        )

    @property
    def precision(self) -> float:
        """Of the claims the model made, how many were right?"""
        return self.correct / self.predicted if self.predicted else 0.0

    @property
    def recall(self) -> float:
        """Of the claims it should have found, how many did it find?"""
        return self.correct / self.expected if self.expected else 0.0

    @property
    def f1(self) -> float:
        """One number that is only high when precision and recall both are."""
        total = self.precision + self.recall
        return 2 * self.precision * self.recall / total if total else 0.0


def fact_key(claim: ClaimFields) -> tuple:
    return (claim.subject.casefold(), claim.predicate, claim.object.casefold())


def full_key(claim: ClaimFields) -> tuple:
    scope = tuple(sorted((name.casefold(), value.casefold()) for name, value in claim.scope.items()))
    return (*fact_key(claim), scope, claim.valid_from, claim.valid_to)


def score(predicted: list, expected: list, key) -> Score:
    # Counter intersection pairs claims one to one, so a repeated claim scores once.
    matches = Counter(map(key, predicted)) & Counter(map(key, expected))
    return Score(correct=matches.total(), predicted=len(predicted), expected=len(expected))


def main() -> None:
    model = OllamaModel(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MODEL)
    facts, full = Score(), Score()
    print(f"Model: {model.name}")

    for path in sorted(BENCHMARKS.glob("*/*.txt")):
        document = Document(source_id=path.parent.name, version=path.stem, text=path.read_text(encoding="utf-8"))
        labels_text = path.with_suffix(".labels.json").read_text(encoding="utf-8")
        labels = [ClaimDraft.model_validate(item) for item in json.loads(labels_text)]

        start = time.perf_counter()
        result = extract_claims(document, model, datetime.now(UTC))
        seconds = time.perf_counter() - start

        facts += score(result.claims, labels, fact_key)
        full += score(result.claims, labels, full_key)

        print(f"\n{path.parent.name} {path.stem} ({seconds:.0f}s)")
        for claim in result.claims:
            wrong = full_key(claim) not in set(map(full_key, labels))
            print(f"  {'WRONG' if wrong else 'ok   '} {claim.subject} | {claim.predicate} | {claim.object}"
                  f" | {claim.scope} | {claim.valid_from} to {claim.valid_to}")
        for rejection in result.rejections:
            print(f"  REJECTED {rejection.reason.splitlines()[0]}: {rejection.raw}")

    print()
    for name, total in [("Facts only", facts), ("With scope and dates", full)]:
        print(f"{name}: precision {total.precision:.0%}, recall {total.recall:.0%}, F1 {total.f1:.0%}"
              f" ({total.correct} correct, {total.predicted} predicted, {total.expected} expected)")


if __name__ == "__main__":
    main()
