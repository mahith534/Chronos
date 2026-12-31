"""Search claims: apply exact rules first, then rank what is left.

Version and date are facts that code can check, so they are never left to a
similarity score. Each result is a whole Claim, so it carries its own evidence.
"""

from collections.abc import Callable
from datetime import date
from typing import Protocol

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from claims.models import Claim
from claims.temporal import known_at, validity_on
from retrieval.ranking import claim_text, fuse, rank


class Index(Protocol):
    """Anything that scores every text against a query, in the order it was given them."""

    def scores(self, query: str) -> list[float]: ...


# Scores how well each text answers a query. Slower and more careful than an index.
Reranker = Callable[[str, list[str]], list[float]]


class Filters(BaseModel):
    """Conditions a claim must meet. Leaving one out means it is not checked."""

    # Reject unknown names, so a misspelled filter is an error and not silently ignored.
    model_config = ConfigDict(extra="forbid")

    subject: str | None = None
    scope: dict[str, str] = Field(default_factory=dict)
    valid_on: date | None = None
    # What Chronos believed at this moment. None means what it believes now.
    known_at: AwareDatetime | None = None


class Hit(BaseModel):
    claim: Claim
    score: float  # only for ordering: it is not a probability that the claim is right
    unknown: list[str] = []  # conditions that the claim says nothing about


class SearchResult(BaseModel):
    matches: list[Hit] = []
    # Kept apart from matches, so a missing version or date is never presented as a fit.
    uncertain: list[Hit] = []


def check(claim: Claim, filters: Filters) -> list[str] | None:
    """Return None if the claim breaks a condition, or else the conditions it leaves open."""
    if filters.subject and claim.subject.casefold() != filters.subject.casefold():
        return None

    unknown = []
    scope = {name.casefold(): value.casefold() for name, value in claim.scope.items()}
    for name, wanted in filters.scope.items():
        value = scope.get(name.casefold())
        if value is None:
            unknown.append(f"{name} is not stated")
        elif value != wanted.casefold():
            return None

    if filters.valid_on:
        validity = validity_on(claim, filters.valid_on)
        if validity == "not_valid":
            return None
        if validity == "unknown":
            unknown.append("start date is not stated")
    return unknown


class ClaimSearch:
    def __init__(
        self,
        claims: list[Claim],
        make_indexes: list[Callable[[list[str]], Index]],
        reranker: Reranker | None = None,
        rerank_count: int = 10,
    ) -> None:
        self.claims = claims
        self.texts = [claim_text(claim, claim.evidence.quote) for claim in claims]
        self.indexes = [make_index(self.texts) for make_index in make_indexes]
        self.reranker = reranker
        self.rerank_count = rerank_count

    def search(self, query: str, filters: Filters | None = None, limit: int = 5) -> SearchResult:
        """Return up to `limit` matches and up to `limit` uncertain claims, best first.

        With a reranker, each list also stops at `rerank_count`.
        """
        filters = filters or Filters()
        allowed = self._allowed(filters)
        if not allowed:
            return SearchResult()

        positions = list(allowed)
        score_lists = []
        for index in self.indexes:
            scores = index.scores(query)
            score_lists.append([scores[i] for i in positions])
        # One index keeps its own scores. Several are combined by position.
        scores = score_lists[0] if len(score_lists) == 1 else fuse(score_lists)

        result = SearchResult()
        # Matches and uncertain claims are ranked separately, so a crowd of uncertain
        # claims can't use up the places that the reranker looks at.
        for certain, hits in ((True, result.matches), (False, result.uncertain)):
            group = [n for n, i in enumerate(positions) if (not allowed[i]) == certain]
            for n, score in self._best(query, positions, scores, group)[:limit]:
                i = positions[n]
                hits.append(Hit(claim=self.claims[i], score=score, unknown=allowed[i]))
        return result

    def _allowed(self, filters: Filters) -> dict[int, list[str]]:
        """Positions of the claims that break no condition, with what each leaves open."""
        if filters.known_at:
            held = {id(claim) for claim in known_at(self.claims, filters.known_at)}
        else:
            held = {id(claim) for claim in self.claims if claim.replaced_at is None}
        allowed = {}
        for i, claim in enumerate(self.claims):
            unknown = check(claim, filters) if id(claim) in held else None
            if unknown is not None:
                allowed[i] = unknown
        return allowed

    def _best(self, query, positions, scores, group) -> list[tuple[int, float]]:
        ordered = [(group[j], scores[group[j]]) for j in rank([scores[n] for n in group])]
        if not self.reranker or not ordered:
            return ordered
        # Only the first few are reranked, because the reranker reads each one in full.
        shortlist = [n for n, _ in ordered[: self.rerank_count]]
        better = self.reranker(query, [self.texts[positions[n]] for n in shortlist])
        return [(shortlist[j], better[j]) for j in rank(better)]
