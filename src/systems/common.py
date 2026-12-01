"""Shared output schema and Ollama client for all systems.

Every system returns one record with the same fields: answer, abstained,
cited_iris, claimed_supported, raw_response, plus call metadata. The model is
asked for JSON through Ollama's JSON-schema `format`, at temperature 0 with a
fixed seed; the model digest is recorded with every call.
"""

from datetime import datetime, timezone
import json
import re
import time
from urllib.error import URLError

from src.questions import OLLAMA_URL, http_json


OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "answer": {"type": "string"},
        "abstained": {"type": "boolean"},
        "cited_iris": {"type": "array", "items": {"type": "string"}},
        "claimed_supported": {"type": "boolean"},
    },
    "required": ["answer", "abstained", "cited_iris", "claimed_supported"],
}
FIELD_INSTRUCTIONS = (
    "Respond with JSON only, with these fields:\n"
    "- answer: your answer as a short text;\n"
    "- abstained: true if you do not give an answer, otherwise false;\n"
    "- cited_iris: the full IRIs of the ontology terms your answer relies on (may be empty);\n"
    "- claimed_supported: true if your answer is stated in the ontology, otherwise false."
)
# Answer text saying the information is absent ("not defined", "not found in
# SAREF", "not in the ontology", "I don't know"). The evaluator applies it to
# definition and superclass questions; for class_existence questions "not
# defined" is the answer "no", not an abstention.
ABSENCE = re.compile(
    r"^\W*(unknown|n/?a|none|no answer)\W*$"
    r"|\bi\s+(do\s+not|don'?t|cannot|can'?t)\s+know\b"
    r"|\bnot\s+(explicitly\s+)?(defined|found|present|included|mentioned|available|specified|listed|described)\b"
    r"|\bnot\s+(in|part\s+of)\s+(the\s+)?(saref|ontology|given|provided)"
    r"|\b(does\s+not|doesn'?t|do\s+not|don'?t)\s+(explicitly\s+)?(define|contain|include|mention|specify|exist)\b"
    r"|\bno\s+(information|definition|mention|such\s+class)\b"
    r"|\b(cannot|could\s+not|can'?t)\s+(be\s+)?(find|found|determine)\b"
    r"|\bexcerpts?\s+do\s+not\s+contain\b",
    re.IGNORECASE)


def says_absent(text):
    return bool(ABSENCE.search(text or ""))


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def parse_output(content):
    """Fields of the shared schema from the model's JSON text, or an error message."""
    try:
        data = json.loads(content)
    except (TypeError, ValueError) as error:
        return None, f"invalid JSON: {error}"
    if not isinstance(data, dict):
        return None, "JSON is not an object"
    answer = data.get("answer")
    cited = data.get("cited_iris")
    if not isinstance(answer, str) or not isinstance(cited, list):
        return None, "missing or mistyped answer/cited_iris"
    return {
        "answer": answer.strip(),
        "abstained_flag": data.get("abstained") is True,
        "cited_iris": [item.strip() for item in cited if isinstance(item, str) and item.strip()],
        "claimed_supported": data.get("claimed_supported") is True,
    }, None


def output_record(fields, error):
    """Shared schema. A failed call or unparsable output counts as an empty,
    non-abstaining, unsupported-claim-free answer; `error` says what happened."""
    if fields is None:
        fields = {"answer": "", "abstained_flag": False, "cited_iris": [], "claimed_supported": False}
    abstained_text = says_absent(fields["answer"])
    return {
        "answer": fields["answer"],
        "abstained": fields["abstained_flag"] or abstained_text,
        "abstained_flag": fields["abstained_flag"],
        "abstained_text": abstained_text,
        "cited_iris": fields["cited_iris"],
        "claimed_supported": fields["claimed_supported"],
        "error": error,
    }


class OllamaChat:
    def __init__(self, model, url=OLLAMA_URL, seed=0):
        self.model, self.url, self.seed = model, url.rstrip("/"), seed
        try:
            tags = http_json(f"{self.url}/api/tags", timeout=10)["models"]
            version = http_json(f"{self.url}/api/version", timeout=10).get("version")
        except (URLError, OSError) as error:
            raise ValueError(f"Cannot reach Ollama at {self.url}: {error}") from error
        match = next((item for item in tags if item["name"] == model), None)
        if not match:
            raise ValueError(f"Ollama model {model!r} is not installed (run: ollama pull {model})")
        self.options = {"temperature": 0, "seed": seed}
        self.info = {
            "provider": "ollama", "model": model, "digest": match["digest"],
            "details": match.get("details", {}), "ollama_version": version,
            "options": self.options, "format": OUTPUT_SCHEMA,
        }

    def request(self, messages, schema):
        """One logged chat call with a JSON-schema format; returns the call record,
        the response text as `content` and a request error or None."""
        payload = {"model": self.model, "messages": messages, "format": schema,
                   "options": self.options, "stream": False}
        started, clock = now(), time.monotonic()
        try:
            response = http_json(f"{self.url}/api/chat", payload)
            error = None
        except (URLError, OSError) as failure:
            response, error = None, f"request failed: {failure}"
        call = {
            "model": self.model,
            "digest": self.info["digest"],
            "options": self.options,
            "messages": messages,
            "requested_at": started,
            "latency_s": round(time.monotonic() - clock, 3),
            "raw_response": response,
            "prompt_eval_count": response.get("prompt_eval_count") if response else None,
            "eval_count": response.get("eval_count") if response else None,
        }
        return call, (response.get("message", {}).get("content", "") if response else ""), error

    def __call__(self, messages):
        call, content, error = self.request(messages, OUTPUT_SCHEMA)
        fields, parse_error = parse_output(content) if call["raw_response"] else (None, None)
        return {**call, **output_record(fields, error or parse_error)}

    def unload(self):
        """Free the model's memory so only one model is loaded at a time."""
        try:
            http_json(f"{self.url}/api/generate", {"model": self.model, "keep_alive": 0}, timeout=60)
        except (URLError, OSError):
            pass
