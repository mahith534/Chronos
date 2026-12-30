# Milestone 2: Embeddings and semantic search

**Run:** `python -m evaluation.retrieval`, with `PYTHONPATH` set to `src`. Add `--misses` to see each wrong answer.
**Measured:** 30 December 2026, on a CPU.

## Question

Does searching by meaning find the right claim more often than searching by keyword?

## Method

- 28 invented claims and 30 questions, each with one right answer: 10 that reuse the claim's words, 10 that use different words, and 10 that need the right version or plan.
- Keyword search is BM25, written from scratch. Semantic search compares embeddings from three small local models.
- Each method runs twice: on the quote alone, and with the subject and scope added, as in `Library X 2.0: The default request timeout is 60 seconds.`
- Ties count against the search, so matching nothing never looks like a success.

## Results

How often the right claim came first:

| Search | Quote only | With subject and scope | Same words | Different words | Right version | ms per question |
|---|---|---|---|---|---|---|
| Keyword | 23% | 77% | 100% | 40% | 90% | 0.1 |
| MiniLM | 67% | **87%** | 100% | 70% | 90% | 6.6 |
| BGE small | 60% | 80% | 100% | 50% | 90% | 13.7 |
| E5 small | 67% | **87%** | 100% | 70% | 90% | 12.6 |

The last four columns are for the version with subject and scope.

## Conclusions

1. **What you index matters more than which model you use.** Adding subject and scope gained 20 points for every embedding model and 54 for keyword search. The quote "The default request timeout is 30 seconds." does not say which version it is about.
2. **Semantic search helps when the words differ.** "Can I get my money back?" finds the refund claim, though they share no words.
3. **Similarity is not correctness.** The wrong version of a claim is usually the closest rival. Milestone 6 should filter by version and date, not hope that ranking gets it right.
4. **Keyword search is a strong, cheap baseline.** It is worth keeping for a hybrid search.

[ADR-005](../decisions/ADR-005-embedding-model.md) records the choice of model.

## Limitations

- One question is worth about 3 points, so MiniLM and E5 are tied, and BGE is only two questions behind.
- The same author wrote the claims and the questions, so real questions will be harder.
- Every question has an answer. Knowing when to answer "nothing found" is not measured.
- Text beyond a model's length limit is cut off silently. These claims are far shorter than that.
- Claims are embedded again on every run. Storing them is milestone 7.
