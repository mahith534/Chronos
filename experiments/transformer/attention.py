"""Self-attention written out by hand, then checked against a real model.

Run from the project folder: python experiments/transformer/attention.py
"""

import math
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).parents[1]))

from pretrained import load_model, load_tokenizer

MODEL = "distilbert/distilgpt2"
TEXT = "The timeout was 30 seconds, but now the timeout is"


def attention(query, key, value, causal: bool):
    """Each token takes a weighted average of the values of the tokens it attends to.

    Shapes are (..., tokens, size). Returns the averages and the weights.
    """
    # How well does each token's query match every token's key?
    scores = query @ key.transpose(-2, -1) / math.sqrt(key.shape[-1])
    if causal:
        # A model that predicts the next token must not look at later tokens.
        later = torch.ones(scores.shape[-2:], dtype=torch.bool).triu(diagonal=1)
        scores = scores.masked_fill(later, -math.inf)
    weights = scores.softmax(dim=-1)
    return weights @ value, weights


def gpt2_attention(layer, hidden):
    """One GPT-2 attention layer, using its trained weights but our own arithmetic."""
    tokens, size = hidden.shape
    projected = hidden @ layer.c_attn.weight + layer.c_attn.bias
    # Several heads run side by side, each on its own slice, so each can look for
    # something different. (tokens, size) -> (heads, tokens, size / heads)
    query, key, value = (
        part.view(tokens, layer.num_heads, -1).transpose(0, 1) for part in projected.split(size, dim=-1)
    )
    output, weights = attention(query, key, value, causal=True)
    joined = output.transpose(0, 1).reshape(tokens, size)
    return joined @ layer.c_proj.weight + layer.c_proj.bias, weights


@torch.inference_mode()
def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    tokenizer = load_tokenizer(MODEL)
    # "eager" makes the library return its attention weights, so we can compare.
    model = load_model(MODEL, "causal", attn_implementation="eager")
    ids = tokenizer(TEXT, return_tensors="pt").input_ids
    result = model(ids, output_attentions=True, output_hidden_states=True)

    print("Largest difference between our attention weights and the library's")
    ours = []
    for number, block in enumerate(model.transformer.h):
        _, weights = gpt2_attention(block.attn, block.ln_1(result.hidden_states[number][0]))
        ours.append(weights)
        gap = (weights - result.attentions[number][0]).abs().max().item()
        print(f"  layer {number}: {gap:.1e}")

    words = [tokenizer.decode([i]) for i in ids[0].tolist()]
    second = len(words) - 1 - words[::-1].index(" timeout")
    first = words.index(" timeout")
    # Heads that find an earlier copy of a word look at the token that followed it.
    print(f"\nFrom the second ' timeout', the heads that look most at {words[first + 1]!r}, which followed the first:")
    heads = [
        (weights[head, second, first + 1].item(), layer, head)
        for layer, weights in enumerate(ours)
        for head in range(weights.shape[0])
    ]
    for weight, layer, head in sorted(heads, reverse=True)[:3]:
        print(f"  layer {layer} head {head}: {weight:.0%} of its attention")


if __name__ == "__main__":
    main()
