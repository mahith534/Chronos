import pytest

torch = pytest.importorskip("torch")
pytest.importorskip("transformers")

from transformer.attention import attention, gpt2_attention
from transformer.generation import generate, probabilities
from transformer.neural_network import INPUTS, TARGETS, forward, gradients_by_hand, loss_of, start_weights, train


@pytest.fixture(scope="module")
def tiny_gpt2():
    """Random weights and no download: enough to check the arithmetic."""
    from transformers import GPT2Config, GPT2LMHeadModel

    torch.manual_seed(0)
    config = GPT2Config(
        vocab_size=50, n_positions=32, n_embd=16, n_layer=2, n_head=4,
        bos_token_id=None, eos_token_id=None, attn_implementation="eager",
    )
    return GPT2LMHeadModel(config).eval()


def test_our_gradients_match_pytorch():
    weights = start_weights()
    automatic = torch.autograd.grad(loss_of(forward(INPUTS, *weights)[1], TARGETS), weights)
    for ours, theirs in zip(gradients_by_hand(INPUTS, TARGETS, *weights), automatic):
        assert torch.allclose(ours, theirs, atol=1e-6)


def test_network_learns_xor():
    output = forward(INPUTS, *train())[1]
    assert torch.equal(output.round(), TARGETS)


def test_attention_matches_pytorch():
    query, key, value = torch.randn(3, 5, 8, generator=torch.Generator().manual_seed(0))
    ours, weights = attention(query, key, value, causal=True)
    theirs = torch.nn.functional.scaled_dot_product_attention(query, key, value, is_causal=True)
    assert torch.allclose(ours, theirs, atol=1e-6)
    assert torch.allclose(weights.sum(dim=-1), torch.ones(5))


def test_causal_attention_ignores_later_tokens():
    x = torch.randn(5, 8, generator=torch.Generator().manual_seed(0))
    changed = x.clone()
    changed[-1] = 100.0
    before, after = (attention(t, t, t, causal=True)[0] for t in (x, changed))
    assert torch.equal(before[:-1], after[:-1])


@torch.inference_mode()
def test_gpt2_attention_matches_the_library(tiny_gpt2):
    result = tiny_gpt2(torch.tensor([[1, 2, 3, 4]]), output_attentions=True, output_hidden_states=True)
    block = tiny_gpt2.transformer.h[0]
    normalised = block.ln_1(result.hidden_states[0])
    output, weights = gpt2_attention(block.attn, normalised[0])
    assert torch.allclose(weights, result.attentions[0][0], atol=1e-6)
    # Finish the block with our attention output, and expect what the whole model got.
    hidden = result.hidden_states[0][0] + output
    hidden = hidden + block.mlp(block.ln_2(hidden))
    assert torch.allclose(hidden, result.hidden_states[1][0], atol=1e-6)


def test_low_temperature_favours_the_top_choice():
    logits = torch.tensor([2.0, 1.0, 0.0])
    assert probabilities(logits, 0.5)[0] > probabilities(logits, 1.0)[0] > probabilities(logits, 2.0)[0]


@torch.inference_mode()
def test_cache_does_not_change_the_text(tiny_gpt2):
    ids = torch.tensor([[1, 2, 3]])
    assert torch.equal(generate(tiny_gpt2, ids, 10, False), generate(tiny_gpt2, ids, 10, True))
