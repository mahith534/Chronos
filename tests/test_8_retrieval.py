import json

import pytest

from claims.models import ClaimFields
from evaluation.extraction import BENCHMARKS
from retrieval.keyword import KeywordIndex, words
from retrieval.ranking import claim_text, hit_rate, mean_reciprocal_rank, position_of, rank


def test_words_keep_versions_and_split_predicates():
    assert words("Python 3.10: default_request_timeout.") == [
        "python", "3.10", "default", "request", "timeout",
    ]


def test_keyword_search_does_not_confuse_versions():
    index = KeywordIndex(["supports Python 3.1", "supports Python 3.10"])
    assert rank(index.scores("Python 3.10"))[0] == 1


def test_rare_words_count_for_more():
    index = KeywordIndex(["the timeout", "the pool", "the retry"])
    common, rare = index.scores("the")[0], index.scores("timeout")[0]
    assert rare > common > 0


def test_unknown_words_score_nothing():
    assert KeywordIndex(["a timeout"]).scores("money back") == [0.0]


def test_claim_text_adds_subject_and_scope():
    claim = ClaimFields(subject="Library X", predicate="timeout", object="30 s", scope={"version": "1.0"})
    assert claim_text(claim, "The timeout is 30 s.") == "Library X 1.0: The timeout is 30 s."


def test_ties_count_against_the_answer():
    assert position_of([0.0, 0.0, 0.0], 0) == 3
    assert position_of([0.9, 0.1, 0.5], 2) == 2


def test_ranking_measures():
    assert hit_rate([1, 2, 4], 1) == pytest.approx(1 / 3)
    assert hit_rate([1, 2, 4], 3) == pytest.approx(2 / 3)
    assert mean_reciprocal_rank([1, 2, 4]) == pytest.approx((1 + 0.5 + 0.25) / 3)


def test_benchmark_answers_exist():
    folder = BENCHMARKS / "claim_search"
    ids = [claim["id"] for claim in json.loads((folder / "claims.json").read_text(encoding="utf-8"))]
    queries = json.loads((folder / "queries.json").read_text(encoding="utf-8"))
    assert len(ids) == len(set(ids))
    assert all(query["answer"] in ids for query in queries)


def test_mean_pooling_ignores_padding():
    torch = pytest.importorskip("torch")
    pytest.importorskip("transformers")
    from retrieval.embedding import pool

    hidden = torch.tensor([[[3.0, 0.0], [0.0, 4.0], [99.0, 99.0]]])
    mask = torch.tensor([[1, 1, 0]])
    assert torch.allclose(pool(hidden, mask, "mean"), torch.tensor([[0.6, 0.8]]))
    assert torch.allclose(pool(hidden, mask, "first"), torch.tensor([[1.0, 0.0]]))
