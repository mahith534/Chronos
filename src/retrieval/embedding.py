"""Semantic search: turn texts into vectors, and compare their directions.

Needs the optional "models" packages. Models run locally, so no text leaves the computer.
"""

from dataclasses import dataclass

import torch
from transformers import AutoModel, AutoTokenizer


@dataclass(frozen=True)
class EmbeddingModel:
    name: str
    revision: str  # an exact commit, so a changed upstream model can't change results
    pooling: str  # "mean" or "first", whichever the model was trained with
    query_prefix: str = ""
    text_prefix: str = ""


MODELS = {
    "minilm": EmbeddingModel("sentence-transformers/all-MiniLM-L6-v2", "1110a243fdf4706b3f48f1d95db1a4f5529b4d41", "mean"),
    "bge": EmbeddingModel(
        "BAAI/bge-small-en-v1.5", "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a", "first",
        query_prefix="Represent this sentence for searching relevant passages: ",
    ),
    "e5": EmbeddingModel(
        "intfloat/e5-small-v2", "ffb93f3bd4047442299a41ebb6fa998a38507c52", "mean", query_prefix="query: ", text_prefix="passage: ",
    ),
}


def pool(hidden: torch.Tensor, mask: torch.Tensor, pooling: str) -> torch.Tensor:
    """Combine one vector per token into one vector per text, scaled to length 1.

    hidden: (texts, tokens, size). mask: (texts, tokens), 0 where a token is only padding.
    """
    if pooling == "first":
        vectors = hidden[:, 0]
    elif pooling == "mean":
        weights = mask.unsqueeze(-1).to(hidden.dtype)
        vectors = (hidden * weights).sum(dim=1) / weights.sum(dim=1)
    else:
        raise ValueError(f"unknown pooling: {pooling}")
    return torch.nn.functional.normalize(vectors, dim=-1)


class Embedder:
    def __init__(self, model: EmbeddingModel) -> None:
        self.config = model
        self.tokenizer = AutoTokenizer.from_pretrained(model.name, revision=model.revision)
        self.model = AutoModel.from_pretrained(model.name, revision=model.revision).eval()

    def embed_queries(self, queries: list[str]) -> torch.Tensor:
        return self._embed([self.config.query_prefix + query for query in queries])

    def embed_texts(self, texts: list[str]) -> torch.Tensor:
        return self._embed([self.config.text_prefix + text for text in texts])

    @torch.inference_mode()
    def _embed(self, texts: list[str]) -> torch.Tensor:
        batch = self.tokenizer(texts, padding=True, truncation=True, return_tensors="pt")
        hidden = self.model(**batch).last_hidden_state
        return pool(hidden, batch["attention_mask"], self.config.pooling)


class SemanticIndex:
    def __init__(self, texts: list[str], embedder: Embedder) -> None:
        self.embedder = embedder
        self.vectors = embedder.embed_texts(texts)

    def scores(self, query: str) -> list[float]:
        # The vectors have length 1, so this dot product is the cosine similarity.
        return (self.vectors @ self.embedder.embed_queries([query])[0]).tolist()
