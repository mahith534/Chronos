import pytest

from claims.models import ClaimFields
from evaluation.extraction import fact_key, full_key, score
from extraction.ollama_model import OUTPUT_SCHEMA


def claim(object, **extra):
    return ClaimFields(subject="Library X", predicate="supports_python_version", object=object, **extra)


def test_precision_recall_and_f1():
    result = score([claim("3.9"), claim("3.12")], [claim("3.9"), claim("3.10"), claim("3.11")], fact_key)
    assert result.precision == pytest.approx(1 / 2)
    assert result.recall == pytest.approx(1 / 3)
    assert result.f1 == pytest.approx(2 / 5)


def test_repeating_a_claim_does_not_raise_the_score():
    assert score([claim("3.9"), claim("3.9")], [claim("3.9")], fact_key).correct == 1


def test_missing_scope_only_fails_the_full_score():
    labels = [claim("3.9", scope={"library_version": "1.0"})]
    assert score([claim("3.9")], labels, fact_key).correct == 1
    assert score([claim("3.9")], labels, full_key).correct == 0


def test_no_predictions_scores_zero():
    assert score([], [claim("3.9")], fact_key).f1 == 0


def test_model_must_write_every_field():
    draft = OUTPUT_SCHEMA["$defs"]["ClaimDraft"]
    assert set(draft["required"]) == set(draft["properties"])
