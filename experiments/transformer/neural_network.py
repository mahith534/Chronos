"""How a neural network learns, using the smallest problem that needs one.

XOR (true when exactly one input is true) can't be solved by a single layer.
Run from the project folder: python experiments/transformer/neural_network.py
"""

import torch

INPUTS = torch.tensor([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]])
TARGETS = torch.tensor([[0.0], [1.0], [1.0], [0.0]])


def forward(x, w1, b1, w2, b2):
    """Two layers. tanh bends the straight lines that w1 draws, which makes XOR possible."""
    hidden = torch.tanh(x @ w1 + b1)
    return hidden, torch.sigmoid(hidden @ w2 + b2)


def loss_of(output, target):
    """Cross-entropy: small when a high probability was given to the right answer."""
    return -(target * output.log() + (1 - target) * (1 - output).log()).mean()


def gradients_by_hand(x, target, w1, b1, w2, b2):
    """Backpropagation: the chain rule, applied from the loss back to each weight."""
    hidden, output = forward(x, w1, b1, w2, b2)
    output_error = (output - target) / len(x)
    hidden_error = (output_error @ w2.T) * (1 - hidden**2)
    return x.T @ hidden_error, hidden_error.sum(0), hidden.T @ output_error, output_error.sum(0)


def start_weights(seed: int = 0, hidden: int = 4):
    random = torch.Generator().manual_seed(seed)
    shapes = [(2, hidden), (hidden,), (hidden, 1), (1,)]
    return [torch.randn(shape, generator=random).requires_grad_() for shape in shapes]


def train(steps: int = 1000, rate: float = 0.5, report=lambda step, loss: None):
    weights = start_weights()
    for step in range(steps + 1):
        loss = loss_of(forward(INPUTS, *weights)[1], TARGETS)
        if step % 200 == 0:
            report(step, loss.item())
        gradients = torch.autograd.grad(loss, weights)
        with torch.no_grad():
            for weight, gradient in zip(weights, gradients):
                weight -= rate * gradient  # step downhill
    return weights


def main() -> None:
    weights = start_weights()
    automatic = torch.autograd.grad(loss_of(forward(INPUTS, *weights)[1], TARGETS), weights)
    by_hand = gradients_by_hand(INPUTS, TARGETS, *weights)
    gap = max((a - b).abs().max().item() for a, b in zip(automatic, by_hand))
    print(f"Largest difference between our gradients and PyTorch's: {gap:.1e}\n")

    weights = train(report=lambda step, loss: print(f"step {step:4}  loss {loss:.4f}"))
    print()
    for x, output in zip(INPUTS.tolist(), forward(INPUTS, *weights)[1].flatten().tolist()):
        print(f"{x} -> {output:.3f}")


if __name__ == "__main__":
    main()
