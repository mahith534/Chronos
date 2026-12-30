"""Can a small pretrained model tell a contradiction from an update?

The model does natural language inference (NLI): given two statements, does the first
support the second, contradict it, or neither?
Run from the project folder: python experiments/transformer/contradiction.py
"""

import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).parents[1]))

from pretrained import load_model, load_tokenizer

MODEL = "cross-encoder/nli-MiniLM2-L6-H768"

# (first statement, second statement, the relation Chronos should record, NLI label a person would give)
PAIRS = [
    ("The timeout is 30 seconds.", "The timeout is 60 seconds.", "contradiction", "contradiction"),
    ("Refunds are allowed.", "Refunds are not allowed.", "contradiction", "contradiction"),
    ("The timeout is 60 seconds.", "The timeout is one minute.", "same fact", "entailment"),
    ("Passwords need at least 14 characters.", "Passwords must be 14 characters or longer.", "same fact", "entailment"),
    ("The timeout is 30 seconds.", "Audit logs are kept for a year.", "unrelated", "neutral"),
    ("Library X supports Python 3.10.", "Library X is released under the MIT license.", "unrelated", "neutral"),
    ("In version 1.0 the timeout is 30 seconds.", "In version 2.0 the timeout is 60 seconds.", "different scope", "neutral"),
    ("On the Free plan, storage is 5 GB.", "On the Team plan, storage is 500 GB.", "different scope", "neutral"),
    ("Until June 2025, refunds took 30 days.", "From July 2025, refunds take 14 days.", "update", "neutral"),
    ("In 2024 the limit was 100 requests.", "In 2025 the limit was 600 requests.", "update", "neutral"),
]


@torch.inference_mode()
def main() -> None:
    tokenizer = load_tokenizer(MODEL)
    model = load_model(MODEL, "classifier")
    batch = tokenizer(
        [first for first, *_ in PAIRS], [second for _, second, *_ in PAIRS], padding=True, return_tensors="pt"
    )
    rows = model(**batch).logits.softmax(dim=-1)
    correct = 0
    for (first, second, relation, expected), row in zip(PAIRS, rows):
        label = model.config.id2label[row.argmax().item()]
        correct += label == expected
        print(f"{'ok   ' if label == expected else 'WRONG'} {relation:16} model: {label} {row.max():.0%}")
        print(f"        {first}  /  {second}")
    print(f"\n{correct} of {len(PAIRS)} match the label a person would give")


if __name__ == "__main__":
    main()
