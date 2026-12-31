# ADR-015: Filter claims with rules, then rank by meaning

**Status:** Accepted, 2026-12-31

## Context

Two versions of a claim are often almost the same sentence, so similarity can't choose between them. Milestone 6 asks for retrieval with metadata and temporal filters, backed by evidence.

## Decision

- **Rules first.** Subject, scope, valid date and observation time are checked in code. Only claims that pass are ranked.
- **Two lists.** Claims that meet every condition are `matches`. Claims that leave a condition open, such as a missing date, are `uncertain`, with the reason. Claims that break a condition are left out.
- **Current knowledge by default.** Replaced versions of a claim appear only when `known_at` asks about the past.
- **Semantic ranking by default.** Hybrid search and reranking are supported, but are not recommended yet.
- **The caller supplies the filters.** Search does not guess them from the question.

## Alternatives

Measured in [experiment 04](../experiments/04-filtered-retrieval.md):

- **Rank first, then filter:** the right claim can fall outside the results before the filter runs. Not measured.
- **No filters:** 17 of 32 questions right, against 31 with them.
- **Hybrid search:** 28 of 32 with filters, worse than semantic search alone.
- **Reranking:** 32 of 32, but about 10 times slower, and no better on the other benchmark.
- **Drop claims with missing dates:** simpler, but hides evidence without saying so.

## Consequences

- A result carries the whole claim, so its source, position and dates are always available to cite.
- An unknown version or an uncovered date gives no matches, instead of a similar but wrong claim.
- Inconsistent scope names send good claims to `uncertain`, so a shared list of names matters more now.
- The database chosen in milestone 7 must filter before it ranks.

## Revisit when

- Real documents and questions are available, especially ones with codes or names that keyword search should handle well.
- Something fills in filters from a question, because its mistakes will need measuring too.
