# ADR-013: Expose Chronos through an MCP server

**Status:** Accepted, 2026-12-28

## Context

Chronos needs a language model to propose claims, and AI apps need a way to use Chronos. The planned local model is not set up yet.

## Decision

Provide an MCP server using the official Python SDK, over stdio, with three tools: `list_documents`, `read_document` and `check_claims`. The connected AI app's model proposes claims. Chronos checks them.

The server is a thin layer. The rules stay in `src/claims` and `src/extraction`, so an HTTP API can use the same code later.

## Alternatives

- **FastAPI only:** still planned for ordinary programs, but each AI app would need custom integration code.
- **A direct model SDK:** still needed for repeatable evaluation, but it ties extraction to our own scripts.
- **MCP over HTTP:** allows remote use, but needs authentication. Not needed on one computer.

## Consequences

- Any MCP-capable app can use Chronos, and extraction can be tried with a strong model today.
- If that app uses a hosted model, document text leaves the computer. Do not add private documents without considering this.
- Chronos does not control or record which model or prompt the app used, so results through MCP are not repeatable benchmark measurements.
- Documents may contain malicious instructions. The server only reads listed documents and has no tools that write or delete.

## Revisit when

- Claims are stored, because a tool that writes needs stricter permissions.
- Someone needs access from another computer.
