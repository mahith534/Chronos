"""Measure search on questions about a version, a date, or what Chronos knew at the time.

Run with: python -m evaluation.temporal_retrieval [--misses]
"""

import json
import math
import sys
import time
from datetime import date, datetime

from claims.models import Claim
from claims.temporal import revise_validity
from evaluation.extraction import BENCHMARKS
from extraction.extractor import Document, build_claim
from retrieval.ranking import position_of
from retrieval.search import ClaimSearch, Filters, SearchResult

FOLDER = BENCHMARKS / "temporal_search"


def load_claims() -> list[Claim]:
    """Build claims the way Chronos does, so every quote is found in its document."""
    claims = []
    for item in json.loads((FOLDER / "claims.json").read_text(encoding="utf-8")):
        source, version = item["source_id"], item["document_version"]
        text = (FOLDER / "documents" / f"{source}.{version}.txt").read_text(encoding="utf-8")
        claim = build_claim(
            {**item["claim"], "quote": item["quote"]},
            Document(source_id=source, version=version, text=text),
            datetime.fromisoformat(item["observed_at"]),
        )
        if not isinstance(claim, Claim):
            raise ValueError(f"{item['id']}: {claim.reason}")
        claim = claim.model_copy(update={"claim_id": item["id"]})
        if ends := item.get("ends"):
            # Chronos learned later that this claim had stopped being true.
            claims += revise_validity(
                claim,
                valid_from=claim.valid_from,
                valid_to=date.fromisoformat(ends["valid_to"]),
                at=datetime.fromisoformat(ends["learned_at"]),
            )
        else:
            claims.append(claim)
    return claims


def load_queries() -> list[dict]:
    return json.loads((FOLDER / "queries.json").read_text(encoding="utf-8"))


def position(result: SearchResult, query: dict, filtered: bool) -> float:
    """Where the right claim came, or infinity if it is missing or in the wrong list."""
    hits = result.uncertain if filtered and query["kind"] == "date not stated" else result.matches
    ids = [hit.claim.claim_id for hit in hits]
    if query["answer"] not in ids:
        return math.inf
    return position_of([hit.score for hit in hits], ids.index(query["answer"]))


def main() -> None:
    from retrieval.embedding import MODELS, Embedder, SemanticIndex
    from retrieval.keyword import KeywordIndex
    from retrieval.reranker import CrossEncoder

    show_misses = "--misses" in sys.argv
    claims, queries = load_claims(), load_queries()
    answerable = [query for query in queries if query["answer"]]
    unanswerable = [query for query in queries if not query["answer"]]
    kinds = list(dict.fromkeys(query["kind"] for query in answerable))

    embedder = Embedder(MODELS["minilm"])
    semantic = lambda texts: SemanticIndex(texts, embedder)
    searches = {
        "keyword": ClaimSearch(claims, [KeywordIndex]),
        "semantic": ClaimSearch(claims, [semantic]),
        "hybrid": ClaimSearch(claims, [KeywordIndex, semantic]),
        "semantic + rerank": ClaimSearch(claims, [semantic], CrossEncoder()),
        "hybrid + rerank": ClaimSearch(claims, [KeywordIndex, semantic], CrossEncoder()),
    }

    print(f"{len(claims)} claim versions, {len(answerable)} questions with an answer. Right claim first:\n")
    print(f"{'search':28}{'all':>7}{'top 3':>7}{'MRR':>6}" + "".join(f"{kind:>17}" for kind in kinds) + "    ms")
    for filtered in (False, True):
        for name, search in searches.items():
            start = time.perf_counter()
            results = [
                search.search(query["query"], Filters(**query["filters"]) if filtered else None, limit=len(claims))
                for query in answerable
            ]
            milliseconds = (time.perf_counter() - start) * 1000 / len(answerable)
            positions = [position(result, query, filtered) for result, query in zip(results, answerable)]
            columns = ""
            for kind in kinds:
                group = [p for p, query in zip(positions, answerable) if query["kind"] == kind]
                columns += f"{f'{sum(p == 1 for p in group)}/{len(group)}':>17}"
            total = len(positions)
            print(f"{name + (', filtered' if filtered else ''):28}"
                  f"{f'{sum(p == 1 for p in positions)}/{total}':>7}{f'{sum(p <= 3 for p in positions)}/{total}':>7}"
                  f"{sum(1 / p for p in positions) / total:>6.2f}{columns}{milliseconds:>6.0f}")
            if show_misses and filtered:
                for query, result, p in zip(answerable, results, positions):
                    if p > 1:
                        first = [hit.claim.claim_id for hit in result.matches[:3]]
                        print(f"    #{p} {query['query']}  wanted {query['answer']}, got {first}")

    print("\nQuestions with no answer: did filtering leave no matches?")
    for query in unanswerable:
        result = searches["semantic"].search(query["query"], Filters(**query["filters"]))
        found = f"{result.matches[0].claim.claim_id} ({result.matches[0].score:.2f})" if result.matches else "nothing"
        print(f"  {query['kind']:24}{query['query']:58}{found}")
    best = sorted(
        searches["semantic"].search(query["query"], Filters(**query["filters"])).matches[0].score
        for query in answerable if query["kind"] != "date not stated"
    )
    print(f"  For comparison, the best match for questions with an answer scores {best[0]:.2f} to {best[-1]:.2f}")


if __name__ == "__main__":
    main()
