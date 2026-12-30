"""How a language model writes: one token at a time, from a list of probabilities.

Run from the project folder: python experiments/transformer/generation.py
"""

import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).parents[1]))

from pretrained import load_model, load_tokenizer

MODEL = "distilbert/distilgpt2"


def probabilities(logits, temperature: float):
    """Low temperature favours the top choice. High temperature evens the choices out."""
    return (logits / temperature).softmax(dim=-1)


def generate(model, ids, count: int, use_cache: bool):
    """Always pick the most likely token. The cache avoids re-reading earlier tokens."""
    cache, step_input = None, ids
    for _ in range(count):
        result = model(step_input, cache=cache, use_cache=use_cache)
        next_id = result.logits[:, -1].argmax(dim=-1, keepdim=True)
        ids = torch.cat([ids, next_id], dim=1)
        if use_cache:
            cache, step_input = result.cache, next_id
        else:
            step_input = ids
    return ids


@torch.inference_mode()
def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    tokenizer = load_tokenizer(MODEL)
    model = load_model(MODEL, "causal")

    def encode(text):
        return tokenizer(text, return_tensors="pt").input_ids

    prompt = "The default request timeout is"
    logits = model(encode(prompt)).logits[0, -1]
    print(f"{prompt!r}: most likely next tokens")
    for temperature in (0.5, 1.0, 1.5):
        top = probabilities(logits, temperature).topk(5)
        choices = ", ".join(f"{tokenizer.decode([i])!r} {p:.0%}" for p, i in zip(top.values.tolist(), top.indices.tolist()))
        print(f"  temperature {temperature}: {choices}")

    # The model fills in a number whether or not it was told one.
    for text in (prompt, "In version 2.0 the timeout is 60 seconds. " + prompt):
        ids = encode(text)
        written = generate(model, ids, 8, use_cache=True)[0, ids.shape[1]:]
        print(f"\n{text!r}\n  continues: {tokenizer.decode(written)!r}")

    print("\nWriting 50 tokens after a 200-token prompt (best of 3)")
    long_prompt = encode("Library X supports Python 3.10. " * 40)[:, :200]
    outputs = {}
    generate(model, long_prompt, 5, use_cache=True)  # warm up
    for use_cache in (False, True):
        times = []
        for _ in range(3):
            start = time.perf_counter()
            outputs[use_cache] = generate(model, long_prompt, 50, use_cache)
            times.append(time.perf_counter() - start)
        print(f"  cache {'on ' if use_cache else 'off'}: {min(times):.2f}s")
    print(f"  same text either way: {torch.equal(outputs[False], outputs[True])}")


if __name__ == "__main__":
    main()
