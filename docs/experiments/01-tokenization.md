# Milestone 1: Tokenization

**Run:** `python experiments/tokenization/explorer.py`, or add your own text at the end.
**Measured:** 30 December 2026.

## Question

What happens to versions, dates, predicate names and exact quotes when text becomes tokens?

## Method

- `bpe.py` is a small byte-pair encoder written from scratch. It is trained on `PRD.md`.
- `explorer.py` compares it with three pretrained tokenizers: BPE (GPT-2), WordPiece (BERT) and Unigram (T5, which uses SentencePiece).

## Results

| Text | GPT-2 | BERT | T5 |
|---|---|---|---|
| `The default request timeout is 30 seconds.` | 8 | 9 | 9 |
| `default_request_timeout` | 5 | 6 | 7 |
| `समय सीमा 30 सेकंड है` | 28 | 12 | 9, mostly `<unk>` |
| PRD.md (63,269 characters) | 23,395 | 14,345 | 12,573 |
| Decodes to exactly the same text | 9 of 9 samples | 0 of 9 | 6 of 9 |

With more merges, our own BPE splits `default_request_timeout` into 23, 19, 13 and then 11 tokens (0, 100, 500 and 2,000 merges).

## Conclusions

1. **Never rebuild a quote from tokens.** BERT lowercases text and T5 drops line breaks. Chronos already searches the original text for quotes, and this is why it should.
2. **A version number is not one unit.** GPT-2 and BERT split `3.10` into `3`, `.`, `10`. Compare versions in code, not with a model.
3. **Token counts belong to one tokenizer.** The PRD is almost twice as long for GPT-2 as for T5.
4. **Long documents need splitting.** The PRD is 28 times BERT's limit of 512 tokens.
5. **These tokenizers handle other languages poorly.** GPT-2 needs 28 tokens for a short Hindi phrase, and T5 loses the words.

## Limitations

- Nine short samples, chosen by hand.
- These are older tokenizers, picked because each shows one method clearly. The Qwen model used for extraction was not tested.
- Our BPE is for learning. It is slow and is not used by Chronos.
