# Milestone 3: Transformer experiments

**Measured:** 30 December 2026, on a CPU. Run each script from the project folder, for example `python experiments/transformer/attention.py`.

## How a network learns: `neural_network.py`

A two-layer network learns XOR. We work out its gradients by hand and compare them with PyTorch's.

- **Result:** the largest difference is 1.5e-08, which is rounding error. Loss falls from 0.85 to 0.005 in 1,000 steps.
- **Lesson:** training is a loop: predict, measure the error, work out each weight's share of it, and adjust.

## How attention works: `attention.py`

We write self-attention by hand and run it with DistilGPT2's trained weights.

- **Result:** our attention weights match the library's to within 3.0e-07 in all six layers.
- **Lesson:** each token takes a weighted average of the tokens before it. In "The timeout was 30 seconds, but now the timeout is", one head gives 43% of its attention from the second "timeout" to the word that followed the first. That fits a head that looks up what came next last time, but one sentence does not prove it.

## How text is generated: `generation.py`

- **Models complete text. They don't know facts.** Asked to continue "The default request timeout is", DistilGPT2 writes "set to 0". Given "In version 2.0 the timeout is 60 seconds." first, it writes "60 seconds". This is the reason to retrieve evidence before generating an answer.
- **Temperature** changes how much the top choice is favoured: " set" gets 42% at 0.5, 11% at 1.0 and 3% at 1.5.
- **Caching** earlier tokens made writing 50 tokens about 9 times faster (8.16 s to 0.90 s), with identical output.

## Can a small model spot contradictions? `contradiction.py`

A pretrained inference model labels ten pairs of statements. It matched the label a person would give on **6 of 10**.

| Relation | Correct | What went wrong |
|---|---|---|
| Contradiction | 2 of 2 | |
| Unrelated | 2 of 2 | |
| Same fact | 1 of 2 | "60 seconds" and "one minute" called a contradiction, 98% confident |
| Different scope | 1 of 2 | Free and Team plan storage called a contradiction, 94% confident |
| Update | 0 of 2 | Both called contradictions, at 52% and 57% |

**Conclusions for milestone 10:**

1. Compare scope and dates in code first, and only ask a model about claims that overlap.
2. Convert units before comparing values.
3. Don't treat a model's confidence as proof. Two of the four mistakes were made with over 90% confidence.

## Limitations

- Ten pairs, written and labelled by one author, show kinds of failure and not an accuracy rate.
- One small inference model was tried. A larger one may do better.
- DistilGPT2 is small and old. It was chosen because its parts are easy to inspect.
