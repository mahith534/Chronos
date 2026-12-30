"""Turn scores into a ranking, and measure how good a ranking is."""

from claims.models import ClaimFields


def claim_text(claim: ClaimFields, quote: str) -> str:
    """The text to search. A quote often leaves out what it is about and which version."""
    scope = " ".join(claim.scope.values())
    return f"{claim.subject} {scope}: {quote}" if scope else f"{claim.subject}: {quote}"


def rank(scores: list[float]) -> list[int]:
    """Positions from best score to worst. Ties keep their original order."""
    return sorted(range(len(scores)), key=lambda i: -scores[i])


def position_of(scores: list[float], answer: int) -> int:
    """Where the right answer came, counting from 1.

    Ties count against the answer. Otherwise a search that matched nothing, and scored
    every text 0, could look right by luck.
    """
    return sum(score >= scores[answer] for score in scores)


def hit_rate(positions: list[int], k: int) -> float:
    """How often the right answer was in the first k results."""
    return sum(position <= k for position in positions) / len(positions)


def mean_reciprocal_rank(positions: list[int]) -> float:
    """1.0 if the answer always came first, 0.5 if it always came second, and so on."""
    return sum(1 / position for position in positions) / len(positions)
