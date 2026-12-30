"""Load pretrained models at exact versions, so experiments give the same results later."""

from transformers import AutoTokenizer

REVISIONS = {
    "openai-community/gpt2": "607a30d783dfa663caf39e06633721c8d4cfcd7e",
    "google-bert/bert-base-uncased": "86b5e0934494bd15c9632b12f734a8a67f723594",
    "google-t5/t5-small": "df1b051c49625cf57a3d0d8d3863ed4d13564fe4",
    "distilbert/distilgpt2": "2290a62682d06624634c1f46a6ad5be0f47f38aa",
    "cross-encoder/nli-MiniLM2-L6-H768": "b95119ce93d3e065de6214e38cd4a97b0f2f2c6d",
}

def load_tokenizer(name: str):
    return AutoTokenizer.from_pretrained(name, revision=REVISIONS[name])


def load_model(name: str, kind: str, **options):
    # Imported here because tokenizers work without PyTorch, and models don't.
    from transformers import AutoModelForCausalLM, AutoModelForSequenceClassification

    kinds = {"causal": AutoModelForCausalLM, "classifier": AutoModelForSequenceClassification}
    # eval() switches off dropout, which is only for training.
    return kinds[kind].from_pretrained(name, revision=REVISIONS[name], **options).eval()
