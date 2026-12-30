"""Tokenization Explorer: how three kinds of tokenizer split Chronos text.

Run from the project folder: python experiments/tokenization/explorer.py [text]
"""

import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments")]

from pretrained import load_tokenizer
from tokenization.bpe import BPE

TOKENIZERS = {
    "BPE (GPT-2)": "openai-community/gpt2",
    "WordPiece (BERT)": "google-bert/bert-base-uncased",
    "Unigram (T5)": "google-t5/t5-small",
}

# Each sample tests something Chronos depends on.
SAMPLES = {
    "plain sentence": "The default request timeout is 30 seconds.",
    "versions": "Python 3.9 and Python 3.10",
    "predicate": "default_request_timeout",
    "date": "1 September 2025",
    "ISO date": "2025-09-01",
    "capitals": "Library X",
    "accents and emoji": "naïve café 🙂",
    "Hindi": "समय सीमा 30 सेकंड है",
    "line break": "Python 3.9 and\nPython 3.10",
}


def encode(tokenizer, text: str) -> list[int]:
    # Special tokens such as [CLS] are left out, so counts compare the text alone.
    return tokenizer.encode(text, add_special_tokens=False)


def show_splits(tokenizers: dict, text: str) -> None:
    for name, tokenizer in tokenizers.items():
        ids = encode(tokenizer, text)
        kept = tokenizer.decode(ids, clean_up_tokenization_spaces=False) == text
        # Byte-level tokens look garbled when printed raw, so decode them one at a time.
        if name.startswith("BPE"):
            pieces = [tokenizer.decode([i]) for i in ids]
        else:
            pieces = tokenizer.convert_ids_to_tokens(ids)
        print(f"  {name:17} {len(ids):3} tokens  {'exact  ' if kept else 'CHANGED'}  {pieces}")


def show_learning(corpus: str, text: str) -> None:
    print("\nOur own BPE, trained on PRD.md")
    for merge_count in (0, 100, 500, 2000):
        bpe = BPE()
        bpe.train(corpus, merge_count)
        tokens = bpe.tokens(text)
        print(f"  {len(bpe.merges):4} merges  {len(tokens):3} tokens  {tokens}")


def show_lengths(tokenizers: dict, documents: dict[str, str]) -> None:
    print("\nTokens per document")
    for name, tokenizer in tokenizers.items():
        # verbose=False: we only count here, so a document over the limit is fine.
        counts = {
            title: len(tokenizer.encode(text, add_special_tokens=False, verbose=False))
            for title, text in documents.items()
        }
        print(f"  {name:17} limit {tokenizer.model_max_length:5}  {counts}")
    print(f"  {'characters':30}  { {title: len(text) for title, text in documents.items()} }")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles may not default to it
    tokenizers = {name: load_tokenizer(model) for name, model in TOKENIZERS.items()}
    samples = {"your text": " ".join(sys.argv[1:])} if len(sys.argv) > 1 else SAMPLES
    for title, text in samples.items():
        print(f"\n{title}: {text!r}")
        show_splits(tokenizers, text)
    if len(sys.argv) > 1:
        return

    prd = (ROOT / "PRD.md").read_text(encoding="utf-8")
    notes = (ROOT / "datasets/benchmarks/library_x/v2.txt").read_text(encoding="utf-8")
    show_learning(prd, SAMPLES["predicate"])
    show_lengths(tokenizers, {"v2.txt": notes, "PRD.md": prd})


if __name__ == "__main__":
    main()
