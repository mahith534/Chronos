# ADR-014: Keep both kinds of time, and never overwrite a claim

**Status:** Accepted, 2026-12-29

## Context

PRD 7.3 asks Chronos to answer two different questions: "What did Chronos know in August?" and "Based on what we know now, what was valid in August?" It leaves open-ended intervals, corrections and time zones to be decided here.

## Decision

- **Two intervals.** Valid time is `valid_from` to `valid_to`. Observation time is `observed_at` to `replaced_at`. Both include their start and exclude their end, so one version can end exactly when the next begins.
- **Missing dates.** No `valid_from` means the start is unknown, so queries answer `unknown`, except on or after a known `valid_to`. No `valid_to` means no known end, so the claim still counts as valid.
- **Corrections add a version.** `revise_validity` closes the old version and returns a new one with the same `claim_id`. Only dates can be revised, because the quote supports the rest of the claim.
- **Time zones.** Observation times are exact moments and must include a time zone. Valid times are calendar dates, as documents usually state them.

## Alternatives

- **Overwrite the dates:** simpler, but loses what Chronos believed earlier.
- **Use `status="superseded"`:** says that a claim was replaced, but not when.
- **Treat a missing `valid_from` as "always true":** gives an answer more often, but presents a guess as a fact. Six of our seven labelled claims have no dates.
- **Use the publication date as `valid_from`:** PRD 7.3 rules this out.

## Consequences

- `claim_id` identifies a claim, not one version of it. Storage needs `claim_id` and `observed_at` together as the key.
- Callers must keep both versions that `revise_validity` returns.
- Many answers will be `unknown` until documents state dates.

## Limitations

- Chronos does not notice that one claim replaces another. The caller decides, then calls `revise_validity`.
- A revision does not record its reason or the source that prompted it.
- `status` has no history. A query about the past returns the status stored on that version.
- Partial dates such as "July 2025" can't be stored, and valid dates have no time zone.
- Publication time is not stored yet, although PRD 7.3 asks for it as source metadata.
- Queries check every claim in a list, which is fine until claims are stored in a database.

## Revisit when

- Claims are stored (milestone 7), or claims are linked to each other (milestone 10).
