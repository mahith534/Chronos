"""Rerank a shortlist with a model that reads the question and the claim together.

An embedding model reads each text alone, so its vectors can be prepared in advance.
A cross-encoder reads the pair, which can be more accurate but must run for every
question and claim. Needs the optional "models" packages.
"""

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

NAME = "cross-encoder/ms-marco-MiniLM-L6-v2"
REVISION = "233902d25c440f23af6f7d6e94d2946bac0bee0a"


class CrossEncoder:
    def __init__(self) -> None:
        self.tokenizer = AutoTokenizer.from_pretrained(NAME, revision=REVISION)
        self.model = AutoModelForSequenceClassification.from_pretrained(NAME, revision=REVISION).eval()

    @torch.inference_mode()
    def __call__(self, query: str, texts: list[str]) -> list[float]:
        batch = self.tokenizer([query] * len(texts), texts, padding=True, truncation=True, return_tensors="pt")
        return self.model(**batch).logits[:, 0].tolist()
