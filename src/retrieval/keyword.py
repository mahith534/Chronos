"""Keyword search with BM25, the standard baseline that semantic search has to beat."""

import math
import re
from collections import Counter

K1 = 1.5  # how quickly repeating a word stops adding to the score
B = 0.75  # how strongly long texts are penalised

# Keep version numbers such as 3.10 whole, and split snake_case names into words.
WORD = re.compile(r"\d+(?:\.\d+)+|[^\W_]+")


def words(text: str) -> list[str]:
    return WORD.findall(text.casefold())


class KeywordIndex:
    def __init__(self, texts: list[str]) -> None:
        self.counts = [Counter(words(text)) for text in texts]
        self.lengths = [count.total() for count in self.counts]
        self.average_length = sum(self.lengths) / len(texts) if texts else 0.0
        self.texts_with_word = Counter(word for count in self.counts for word in count)

    def scores(self, query: str) -> list[float]:
        return [
            sum(self._word_score(word, i) for word in words(query)) for i in range(len(self.counts))
        ]

    def _word_score(self, word: str, i: int) -> float:
        frequency = self.counts[i][word]
        if not frequency:
            return 0.0
        containing = self.texts_with_word[word]
        # Rare words say more about what a text is about than common ones.
        rarity = math.log(1 + (len(self.counts) - containing + 0.5) / (containing + 0.5))
        length = 1 - B + B * self.lengths[i] / self.average_length
        return rarity * frequency * (K1 + 1) / (frequency + K1 * length)
