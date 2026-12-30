import pytest

from tokenization.bpe import BPE, join


@pytest.fixture
def trained():
    bpe = BPE()
    bpe.train("low low low lower lowest", merge_count=10)
    return bpe


def test_join_does_not_reuse_a_token():
    assert join([1, 1, 1], (1, 1), 9) == [9, 1]


def test_first_merge_is_the_most_common_pair():
    bpe = BPE()
    bpe.train("ab ab ab cd", merge_count=1)
    assert bpe.vocab[256] == b"ab"


def test_common_word_becomes_one_token(trained):
    assert trained.tokens(" low") == [" low"]


def test_unseen_word_uses_learned_pieces(trained):
    tokens = trained.tokens(" lowing")
    assert tokens[0] == " low"
    assert len(tokens) > 1


@pytest.mark.parametrize("text", ["", " ", "a  b\n\tc", "Python 3.10, not 3.9!", "naïve 東京 🙂", "snake_case_name"])
def test_any_text_survives_a_round_trip(trained, text):
    assert trained.decode(trained.encode(text)) == text


def test_training_stops_when_there_is_nothing_left_to_join():
    bpe = BPE()
    bpe.train("ab", merge_count=50)
    assert len(bpe.merges) == 1
