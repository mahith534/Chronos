"""Ask the same question about two dates, and about what Chronos knew at the time.

Needs the "models" packages. Run from the project folder: python examples/search_claims.py
"""

import sys
from datetime import UTC, date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from evaluation.temporal_retrieval import load_claims
from retrieval.embedding import MODELS, Embedder, SemanticIndex
from retrieval.search import ClaimSearch, Filters

embedder = Embedder(MODELS["minilm"])
search = ClaimSearch(load_claims(), [lambda texts: SemanticIndex(texts, embedder)])


def show(title, question, filters):
    print(f"\n{title}\n  {question}")
    result = search.search(question, filters, limit=1)
    for hit in result.matches:
        evidence = hit.claim.evidence
        print(f"  match: {hit.claim.object}")
        print(f"         {evidence.quote!r}")
        print(f"         {evidence.source_id} {evidence.document_version}, characters {evidence.start}-{evidence.end}")
    for hit in result.uncertain:
        print(f"  uncertain: {hit.claim.object} ({', '.join(hit.unknown)})")
    if not result.matches and not result.uncertain:
        print("  nothing found")


august = date(2025, 8, 15)
remote = "How many days can people work from home?"
show("In March 2025", remote, Filters(valid_on=date(2025, 3, 15)))
show("In August 2025, knowing what we know now", remote, Filters(valid_on=august))
show("In August 2025, as Chronos understood it then", remote,
     Filters(valid_on=august, known_at=datetime(2025, 8, 15, tzinfo=UTC)))
show("A claim with no date", "What was the timeout in January 2025?",
     Filters(subject="Library X", scope={"library_version": "2.0"}, valid_on=date(2025, 1, 15)))
show("A version Chronos has never seen", "What is the timeout?",
     Filters(subject="Library X", scope={"library_version": "9.0"}))
