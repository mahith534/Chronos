import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from extraction.extractor import Document, extract_claims

DATA = Path(__file__).parents[1] / "datasets" / "benchmarks" / "library_x"
NOW = datetime(2025, 10, 1, tzinfo=UTC)


def load(version):
    text = (DATA / f"{version}.txt").read_text(encoding="utf-8")
    labels = (DATA / f"{version}.labels.json").read_text(encoding="utf-8")
    return Document(source_id="library-x-notes", version=version, text=text), labels


@pytest.mark.parametrize("version", ["v1", "v2"])
def test_every_labelled_claim_is_grounded(version):
    document, labels = load(version)
    # The fake model answers perfectly, so this tests our code and not an LLM.
    result = extract_claims(document, lambda prompt: labels, NOW)

    assert result.rejections == []
    assert len(result.claims) == len(json.loads(labels))
    for claim in result.claims:
        evidence = claim.evidence
        assert document.text[evidence.start : evidence.end] == evidence.quote
        assert evidence.document_version == version
        assert claim.observed_at == NOW
        assert claim.status == "unverified"


def test_bad_items_do_not_discard_good_ones():
    document, labels = load("v1")
    good = json.loads(labels)[0]
    invented = {**good, "object": "3.12", "quote": "Library X 1.0 supports Python 3.12."}
    malformed = {"subject": "Library X"}
    output = json.dumps([invented, good, malformed])

    result = extract_claims(document, lambda prompt: output, NOW)

    assert [claim.object for claim in result.claims] == ["3.9"]
    assert len(result.rejections) == 2
    assert "quote not found" in result.rejections[0].reason


def test_non_json_output_is_a_rejection():
    document, _ = load("v1")
    result = extract_claims(document, lambda prompt: "Sure! Here are the claims:", NOW)
    assert result.claims == []
    assert "invalid JSON" in result.rejections[0].reason
