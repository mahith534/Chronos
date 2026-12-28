"""Use a local Ollama model as the extractor's language model."""

import json
from urllib.request import Request, urlopen

from pydantic import TypeAdapter

from claims.models import ClaimDraft

URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "qwen3.5:4b-q4_K_M"

# The same Pydantic model that checks the output also tells Ollama what shape to write.
OUTPUT_SCHEMA = TypeAdapter(list[ClaimDraft]).json_schema()
# Make every field required here: small models skip optional ones, such as scope.
_draft = OUTPUT_SCHEMA["$defs"]["ClaimDraft"]
_draft["required"] = list(_draft["properties"])


class OllamaModel:
    """Callable that maps a prompt to text, so it fits the extractor's Model type."""

    def __init__(self, name: str = DEFAULT_MODEL, timeout: float = 300):
        self.name = name
        self.timeout = timeout

    def __call__(self, prompt: str) -> str:
        body = {
            "model": self.name,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "think": False,  # thinking made a one-line extraction take three minutes
            "format": OUTPUT_SCHEMA,
            # temperature 0 and a fixed seed make runs as repeatable as possible.
            # num_predict stops a runaway answer.
            "options": {"temperature": 0, "seed": 0, "num_ctx": 8192, "num_predict": 2048},
        }
        request = Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urlopen(request, timeout=self.timeout) as response:
            reply = json.load(response)
        if reply.get("done_reason") == "length":
            raise RuntimeError(f"{self.name} hit the output limit, so its answer is incomplete")
        return reply["message"]["content"]
