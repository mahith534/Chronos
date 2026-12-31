from datetime import UTC, date, datetime

import pytest
from pydantic import ValidationError

from claims.models import Claim, Evidence
from claims.temporal import revise_validity
from evaluation.temporal_retrieval import load_claims, load_queries
from retrieval.keyword import KeywordIndex
from retrieval.ranking import fuse
from retrieval.search import ClaimSearch, Filters


def make(claim_id, quote="The timeout is 30 seconds.", **fields):
    return Claim(
        **{
            "claim_id": claim_id, "subject": "Library X", "predicate": "timeout", "object": "30 seconds",
            "observed_at": datetime(2025, 1, 1, tzinfo=UTC),
            "evidence": Evidence(source_id="s", document_version="1", start=0, end=len(quote), quote=quote),
            **fields,
        }
    )


def find(claims, query="timeout", limit=5, **filters):
    result = ClaimSearch(claims, [KeywordIndex]).search(query, Filters(**filters), limit)
    return [hit.claim.claim_id for hit in result.matches], [hit.claim.claim_id for hit in result.uncertain]


def test_wrong_version_is_removed_and_unstated_version_is_uncertain():
    claims = [make("one", scope={"version": "1.0"}), make("two", scope={"version": "2.0"}), make("none")]
    assert find(claims, scope={"version": "2.0"}) == (["two"], ["none"])


def test_uncertain_hits_say_what_is_missing():
    search = ClaimSearch([make("none")], [KeywordIndex])
    [hit] = search.search("timeout", Filters(scope={"version": "2.0"}, valid_on=date(2025, 1, 1))).uncertain
    assert hit.unknown == ["version is not stated", "start date is not stated"]


def test_scope_and_subject_ignore_capitals():
    claims = [make("pro", scope={"Plan": "Pro"}), make("other", subject="Library Y", scope={"plan": "pro"})]
    assert find(claims, subject="library x", scope={"plan": "PRO"}) == (["pro"], [])


def test_date_filter_uses_an_exclusive_end():
    claims = [
        make("old", valid_from=date(2024, 1, 1), valid_to=date(2025, 7, 1)),
        make("new", valid_from=date(2025, 7, 1)),
    ]
    assert find(claims, valid_on=date(2025, 6, 30)) == (["old"], [])
    assert find(claims, valid_on=date(2025, 7, 1)) == (["new"], [])


def test_replaced_versions_only_appear_for_the_past():
    learned = datetime(2025, 9, 10, tzinfo=UTC)
    claims = list(
        revise_validity(make("a", valid_from=date(2024, 1, 1)), valid_from=date(2024, 1, 1),
                        valid_to=date(2025, 7, 1), at=learned)
    )
    august = date(2025, 8, 15)
    assert find(claims) == (["a"], [])  # one version, not two
    assert find(claims, valid_on=august) == ([], [])
    assert find(claims, valid_on=august, known_at=datetime(2025, 8, 15, tzinfo=UTC)) == (["a"], [])


def test_limit_applies_to_each_list():
    claims = [make(f"v{n}", scope={"version": "1"}) for n in range(4)] + [make(f"n{n}") for n in range(4)]
    matches, uncertain = find(claims, limit=2, scope={"version": "1"})
    assert len(matches) == len(uncertain) == 2


def test_no_claims_is_an_empty_result():
    assert find([]) == ([], [])


def test_misspelled_filter_is_an_error():
    with pytest.raises(ValidationError):
        Filters(valid_at=date(2025, 1, 1))


def test_known_at_needs_a_timezone():
    with pytest.raises(ValidationError):
        Filters(known_at=datetime(2025, 1, 1))


def test_reranker_reorders_only_the_shortlist():
    claims = [make("a", "timeout timeout timeout"), make("b", "timeout timeout x"), make("c", "timeout x x")]
    seen = []

    def reverse(query, texts):
        seen.extend(texts)
        return [float(n) for n in range(len(texts))]

    search = ClaimSearch(claims, [KeywordIndex], reverse, rerank_count=2)
    assert [hit.claim.claim_id for hit in search.search("timeout").matches] == ["b", "a"]
    assert len(seen) == 2


def test_fusion_rewards_agreement_and_ignores_no_match():
    # The second text is near the top of both searches, and the first tops only one.
    fused = fuse([[9.0, 8.0, 0.0], [0.0, 0.9, 0.8]])
    assert fused[1] > fused[0] > 0
    assert fuse([[0.0, 0.0]]) == [0.0, 0.0]


def test_benchmark_evidence_is_real_and_answers_survive_their_filters():
    claims = load_claims()  # raises if any quote is missing from its document
    search = ClaimSearch(claims, [KeywordIndex])
    for query in load_queries():
        result = search.search(query["query"], Filters(**query["filters"]), limit=len(claims))
        hits = result.uncertain if query["kind"] == "date not stated" else result.matches
        ids = [hit.claim.claim_id for hit in hits]
        if query["answer"]:
            assert query["answer"] in ids, query["query"]
        elif query["kind"] == "no answer: ruled out":
            assert ids == [], query["query"]
