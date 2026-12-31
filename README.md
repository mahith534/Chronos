# Chronos

**An AI knowledge reliability engine.** Chronos maintains an evidence-backed picture of technical knowledge as it changes, and identifies when earlier conclusions become unreliable.

## The problem

Most document question-answering systems retrieve the passages most similar to a question. Similarity doesn't tell you whether a passage is still current, applies to your version, or has been contradicted since. An outdated page can produce a confident, wrong answer.

Chronos treats **documents as evidence and claims as knowledge**. It breaks documents into single facts and records where each one came from, what it applies to, and when it was true.

For example, one release note says a library's default timeout is 30 seconds, and a later one says 60. Chronos should be able to work out whether that is a contradiction, an update, or two facts about different versions.

## Status

Chronos is an early prototype and a learning project. It can't answer questions yet.

| Capability | State |
|---|---|
| Claim schema with scope and two kinds of time | Working |
| Checking that a claim's quote appears in its source | Working |
| Turning model output into claims or recorded rejections | Working |
| Asking what was true, or what Chronos knew, on a date | Working on lists of claims |
| MCP server, so AI apps can use Chronos as a tool | Working |
| Extraction with a local model | Working, first score below |
| Searching claims by keyword or by meaning | Prototype, measured below |
| Filtering search by version, date, and what Chronos knew at the time | Prototype, measured below |
| Storage, conflict detection, cited answers | Planned |

## How it works

```text
document -> model proposes claims -> check the format -> find the quote -> claim
                                            |                  |
                                            +---- rejection ---+
```

1. A language model reads a document and proposes claims, each with a supporting quote.
2. Each proposal is checked against a strict schema.
3. Code searches the document for the quote and records its exact position.
4. Proposals that pass become claims. The rest are kept as rejections, with a reason.

Every claim starts as `unverified`. Finding the quote proves that the document contains those words, not that the claim is true or that the quote supports it.

Claims keep two kinds of time apart:

- **Valid time** (`valid_from`, `valid_to`): when the fact is true in the real world.
- **Observation time** (`observed_at`, `replaced_at`): when Chronos learned it, and when a corrected version took over.

## Getting started

You need Python 3.12 or later. In PowerShell, from the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install mcp pydantic pytest
pytest
```

### Example

Save this as `example.py` in the project folder. The lambda stands in for a language model.

```python
import json
from datetime import UTC, datetime

from extraction.extractor import Document, extract_claims

document = Document(
    source_id="library-x-notes",
    version="v1",
    text="The default request timeout is 30 seconds.",
)
proposal = {
    "subject": "Library X",
    "predicate": "default_request_timeout",
    "object": "30 seconds",
    "quote": "The default request timeout is 30 seconds.",
}

result = extract_claims(document, lambda prompt: json.dumps([proposal]), datetime.now(UTC))
print(result.model_dump_json(indent=2))
```

Then run it:

```powershell
$env:PYTHONPATH = "src"
python example.py
```

Change a word in the quote and the claim is rejected instead.

## Ask about a date

`src/claims/temporal.py` answers questions about either kind of time:

- `known_at(claims, moment)`: what did Chronos believe at that moment?
- `valid_on(claims, day)`: what was true on that day? Claims without a start date come back separately, as `unknown`.
- `revise_validity(claim, ...)`: correct a claim's dates and keep the earlier version.

To see them on a policy change that Chronos learns about late:

```powershell
python examples/temporal_queries.py
```

Chronos can't yet detect that one claim replaces another, so the example says so itself. [ADR-014](docs/decisions/ADR-014-temporal-model.md) explains the design and its limits.

## Measure a local model

Install [Ollama](https://ollama.com/), then download the default model (3.3 GB) and score it against the labelled claims:

```powershell
ollama pull qwen3.5:4b-q4_K_M
$env:PYTHONPATH = "src"
python -m evaluation.extraction
```

First result, on 28 December 2026: **F1 57%** (4 of 7 claims matched). The other 3 state the right fact under a different predicate name, such as `has_default_request_timeout` instead of `default_request_timeout`. This is two short documents that were also used to improve the prompt, so it is a starting point and not a measure of real-world quality.

## Search and experiments

These need PyTorch and download about 1.1 GB of models on first use. The models run locally. On Windows, PyTorch also needs the [Microsoft Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe).

```powershell
python -m pip install --group models
$env:PYTHONPATH = "src"
python -m evaluation.retrieval           # keyword against semantic search
python -m evaluation.temporal_retrieval  # version and date filters
python examples/search_claims.py         # see it answer
```

On 30 hand-written questions, semantic search put the right claim first **87%** of the time, and keyword search 77%. On 32 questions about versions and dates, adding filters took semantic search from 17 right to **31**. The filters were filled in by hand, and both benchmarks are small and invented, so treat these as starting points.

| Write-up | What it covers |
|---|---|
| [Tokenization](docs/experiments/01-tokenization.md) | How text becomes tokens, with a tokenizer written from scratch |
| [Semantic search](docs/experiments/02-semantic-search.md) | Keyword search against three embedding models |
| [Transformers](docs/experiments/03-transformers.md) | Learning, attention, text generation, and spotting contradictions |
| [Filtered retrieval](docs/experiments/04-filtered-retrieval.md) | Version and date filters, hybrid search, and reranking |

## Use it from an AI app (MCP)

[MCP](https://modelcontextprotocol.io/) is a standard way for AI apps to call outside tools. The Chronos server offers three:

| Tool | What it does |
|---|---|
| `list_documents` | Lists the available documents and versions |
| `read_document` | Returns the text of one version |
| `check_claims` | Checks proposed claims and returns accepted claims and rejections |

The app's own model proposes the claims, and Chronos checks them. If the app uses a hosted model, the document text is sent to that model's provider.

To see the exchange without an AI app:

```powershell
python examples/mcp_client.py
```

**Claude Code:** start `claude` in the project folder and approve the `chronos` server, which is configured in `.mcp.json` (on macOS or Linux, change the Python path there to `.venv/bin/python`). Then ask: *"Use Chronos to extract and check the claims in library_x v2."*

## Project layout

```text
src/claims/            Claim schema and date queries
src/extraction/        Prompt, quote checking, and claim building
src/retrieval/         Keyword and semantic search, filters, and reranking
src/evaluation/        Scoring for extraction and search
experiments/           Learning experiments, separate from the product code
src/mcp_server/        MCP server for AI apps
examples/              Example MCP client, date queries, and search
docs/decisions/        Why major technology choices were made
docs/experiments/      What the experiments measured
datasets/benchmarks/   Sample documents with hand-written expected claims
tests/                 Automated tests
PRD.md                 Full requirements, architecture, and roadmap
```

## Roadmap

1. Agree a shared list of predicate names, and add more labelled documents.
2. Store claims in a database, keeping both kinds of time.
3. Work out a question's version and date filters automatically (search itself works, as a prototype).
4. Tell updates, contradictions, and scope differences apart.
5. Answer questions with citations, and say when the evidence is insufficient.

[PRD.md](PRD.md) has the full plan, including evaluation targets and later deployment to Kubernetes and AWS.

## License

[MIT](LICENSE)
"# Chronos" 
