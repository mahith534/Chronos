"""Byte-pair encoding (BPE) from scratch, to show what a tokenizer learns.

Training starts with single bytes and repeatedly joins the most common neighbouring
pair into a new token. Encoding replays those joins, in the same order, on new text.
"""

import re
from collections import Counter

# Split into words that keep their leading space, so joins never cross a word boundary.
WORDS = re.compile(r" ?\w+| ?[^\w\s]+|\s")

Pair = tuple[int, int]


def join(ids: list[int], pair: Pair, new_id: int) -> list[int]:
    """Replace each occurrence of the pair with one new token."""
    result = []
    i = 0
    while i < len(ids):
        if tuple(ids[i : i + 2]) == pair:
            result.append(new_id)
            i += 2
        else:
            result.append(ids[i])
            i += 1
    return result


class BPE:
    def __init__(self) -> None:
        # Ids 0-255 are the possible byte values, so any text can be encoded.
        self.vocab: dict[int, bytes] = {i: bytes([i]) for i in range(256)}
        self.merges: dict[Pair, int] = {}

    def train(self, text: str, merge_count: int) -> None:
        if self.merges:
            raise RuntimeError("this tokenizer is already trained")
        counts = Counter(WORDS.findall(text))
        words = [(list(word.encode()), count) for word, count in counts.items()]
        for _ in range(merge_count):
            pairs: Counter[Pair] = Counter()
            for ids, count in words:
                for pair in zip(ids, ids[1:]):
                    pairs[pair] += count
            if not pairs:
                break
            # The pair itself breaks ties, so training gives the same result every time.
            best = max(pairs, key=lambda pair: (pairs[pair], pair))
            new_id = len(self.vocab)
            self.merges[best] = new_id
            self.vocab[new_id] = self.vocab[best[0]] + self.vocab[best[1]]
            words = [(join(ids, best, new_id), count) for ids, count in words]

    def encode(self, text: str) -> list[int]:
        result = []
        for word in WORDS.findall(text):
            ids = list(word.encode())
            while len(ids) > 1:
                # Lower ids were learned earlier, so they are joined first.
                pair = min(zip(ids, ids[1:]), key=lambda p: self.merges.get(p, len(self.vocab)))
                if pair not in self.merges:
                    break
                ids = join(ids, pair, self.merges[pair])
            result.extend(ids)
        return result

    def decode(self, ids: list[int]) -> str:
        return b"".join(self.vocab[i] for i in ids).decode(errors="replace")

    def tokens(self, text: str) -> list[str]:
        return [self.vocab[i].decode(errors="replace") for i in self.encode(text)]
