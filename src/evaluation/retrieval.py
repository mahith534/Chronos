"""Compare keyword, semantic and combined search on hand-written questions about claims.

Run with: python -m evaluation.retrieval [--misses]
"""

import json
import sys
import time

from claims.models import ClaimFields
from evaluation.extraction import BENCHMARKS
from retrieval.embedding import MODELS, Embedder, SemanticIndex
from retrieval.keyword import KeywordIndex
from retrieval.ranking import claim_text, fuse, hit_rate, mean_reciprocal_rank, position_of, rank
from retrieval.reranker import CrossEncoder

FOLDER = BENCHMARKS / "claim_search"


class Hybrid:
    def __init__(self, *indexes) -> None:
        self.indexes = indexes

    def scores(self, query: str) -> list[float]:
        return fuse([index.scores(query) for index in self.indexes])


class Reranked:
    """Rerank the best 10 results of another search, and leave the others below them."""

    def __init__(self, index, texts: list[str], reranker: CrossEncoder) -> None:
        self.index, self.texts, self.reranker = index, texts, reranker

    def scores(self, query: str) -> list[float]:
        shortlist = rank(self.index.scores(query))[:10]
        result = [float("-inf")] * len(self.texts)
        for i, score in zip(shortlist, self.reranker(query, [self.texts[i] for i in shortlist])):
            result[i] = score
        return result


def load() -> tuple[list[str], list[str], list[str], list[dict]]:
    """Returns claim ids, quotes alone, quotes with subject and scope, and the questions."""
    ids, quotes, texts = [], [], []
    for item in json.loads((FOLDER / "claims.json").read_text(encoding="utf-8")):
        ids.append(item.pop("id"))
        quotes.append(item.pop("quote"))
        texts.append(claim_text(ClaimFields.model_validate(item), quotes[-1]))
    queries = json.loads((FOLDER / "queries.json").read_text(encoding="utf-8"))
    return ids, quotes, texts, queries


def main() -> None:
    show_misses = "--misses" in sys.argv
    ids, quotes, texts, queries = load()
    kinds = list(dict.fromkeys(query["kind"] for query in queries))
    print(f"{len(ids)} claims, {len(queries)} questions. Columns by kind show how often the answer came first.\n")
    print(f"{'search':22}{'first':>7}{'top 3':>7}{'MRR':>6}  " + "".join(f"{kind:>17}" for kind in kinds) + "   ms/question")

    def report(name, index) -> None:
        start = time.perf_counter()
        all_scores = [index.scores(query["query"]) for query in queries]
        milliseconds = (time.perf_counter() - start) * 1000 / len(queries)
        positions = [
            position_of(scores, ids.index(query["answer"])) for scores, query in zip(all_scores, queries)
        ]
        by_kind = [
            hit_rate([p for p, query in zip(positions, queries) if query["kind"] == kind], 1) for kind in kinds
        ]
        print(f"{name:22}{hit_rate(positions, 1):>7.0%}{hit_rate(positions, 3):>7.0%}"
              f"{mean_reciprocal_rank(positions):>6.2f}  " + "".join(f"{rate:>17.0%}" for rate in by_kind)
              + f"{milliseconds:>10.1f}")
        if show_misses:
            for query, scores, position in zip(queries, all_scores, positions):
                if position > 1:
                    # The best result other than the answer, which may be tied with it.
                    other = next(i for i in rank(scores) if ids[i] != query["answer"])
                    print(f"    #{position:<3}{query['query']}  wanted {query['answer']}, got {ids[other]}")

    report("keyword, quote only", KeywordIndex(quotes))
    report("keyword", KeywordIndex(texts))
    for name, model in MODELS.items():
        embedder = Embedder(model)
        report(f"{name}, quote only", SemanticIndex(quotes, embedder))
        report(name, SemanticIndex(texts, embedder))

    semantic = SemanticIndex(texts, Embedder(MODELS["minilm"]))
    hybrid = Hybrid(KeywordIndex(texts), semantic)
    reranker = CrossEncoder()
    report("keyword + minilm", hybrid)
    report("minilm, reranked", Reranked(semantic, texts, reranker))
    report("both, reranked", Reranked(hybrid, texts, reranker))


if __name__ == "__main__":
    main()
