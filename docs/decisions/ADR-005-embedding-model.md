# ADR-005: Start with all-MiniLM-L6-v2 for embeddings

**Status:** Accepted for prototyping, 2026-12-30

## Context

Semantic search needs an embedding model. It should run locally on a CPU, so that documents stay on the computer, and its licence should allow any use.

## Decision

Use `sentence-transformers/all-MiniLM-L6-v2`, pinned to an exact commit. Embed the claim's subject and scope together with its quote.

Load it with Transformers and do the pooling ourselves. It is a few lines, and it shows how token vectors become one text vector.

## Alternatives

Measured in [experiment 02](../experiments/02-semantic-search.md):

| Model | Right claim first | ms per question | Licence |
|---|---|---|---|
| MiniLM | 87% | 6.6 | Apache 2.0 |
| E5 small | 87% | 12.6 | MIT |
| BGE small | 80% | 13.7 | MIT |

- **Sentence Transformers library:** named in the PRD and does the pooling for us, but hides the step we want to learn.
- **Hosted embedding APIs:** not tested. They would send document text to another company.

MiniLM ties for the best score and is about twice as fast. The benchmark is too small to prove that it is more accurate.

## Consequences

- PyTorch is an optional dependency. On Windows it needs the Microsoft Visual C++ Redistributable.
- Changing the model means embedding every claim again, so stored vectors must record the model and commit.

## Revisit when

- There are at least 100 questions, including some written by other people.
- Documents are in languages other than English.
