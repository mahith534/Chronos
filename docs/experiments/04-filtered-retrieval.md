# Milestone 6: Retrieval with version and date filters

**Run:** `python -m evaluation.temporal_retrieval`, with `PYTHONPATH` set to `src`. Add `--misses` to see each wrong answer.
**Measured:** 31 December 2026, on a CPU.

## Question

Can search find the claim that was true for a given version, on a given date, or as Chronos understood it at the time? Do filters, combined search or reranking help?

## Method

- 8 invented documents give 31 claims. Six were corrected later, which makes 37 claim versions. Every quote is located in its document by the normal extraction code.
- 32 questions have one right answer, and 8 have none. They were written before any method was run, and nothing was adjusted to them afterwards.
- Each question comes with its filters already filled in. Without filters, a method sees only the question's words.
- **Hybrid** combines keyword and semantic positions with reciprocal rank fusion. **Rerank** has a second model read the question and each of the best 10 claims together.

## Results

Right claim first, out of 32:

| Search | No filters | With filters | ms per question, filtered |
|---|---|---|---|
| Keyword | 16 | 23 | 1 |
| Semantic (MiniLM) | 17 | **31** | 8 |
| Hybrid | 20 | 28 | 8 |
| Semantic + rerank | 23 | 32 | 81 |
| Hybrid + rerank | 24 | 32 | 83 |

The same methods on milestone 2's 30 questions, without filters:

| Search | Right claim first |
|---|---|
| Semantic | 87% |
| Hybrid | 83% |
| Semantic + rerank | 83% |
| Hybrid + rerank | 87% |

Questions with no answer:

| Why there is no answer | Returned no matches |
|---|---|
| The version, plan or date rules everything out | 4 of 4 |
| No document covers the topic | 0 of 4 |

## Conclusions

1. **Filters matter most.** They took semantic search from 17 to 31 of 32. The date is in the question's words, but similarity can't work out that March 2025 falls between two dates.
2. **Hybrid search did not help.** With filters it was worse than semantic search alone, because keyword search's mistakes count equally. "Meal limit when travelling in June 2024" matched pricing claims through common words such as "in" and "2024".
3. **Reranking is not worth it yet.** It gained one question here, lost one on milestone 2's questions when added to semantic search, and took about 10 times as long.
4. **Search can't tell that a topic is missing.** "Does Nimbus Pro offer phone support?" returned its price with a score of 0.64, while the best matches for real answers start at 0.35. No cut-off score separates the two. Whatever writes answers must check that the evidence addresses the question.

[ADR-015](../decisions/ADR-015-filter-before-ranking.md) records the decisions.

## Limitations

- **Filters were filled in by hand.** Chronos does not yet turn "in March 2025" into a filter, so these are best-case scores.
- The documents and questions are invented by one author. Differences of one or two questions prove nothing.
- With 37 claim versions, a filter often leaves only a few claims to rank. Larger collections will be harder.
- Scope values must match exactly, apart from capitals. "2" does not match "2.0", and a claim that calls its version `version` is only `uncertain` for a filter on `library_version`.
- Claims are embedded again each time the program starts.
