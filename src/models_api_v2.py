"""GPT-5.1 (OpenAI API) on the benchmark-v2 held-out set (docs/gpt51_amendment.md, plan docs/gpt51_plan.json).

Orchestration only. Questions, prompts-v2 systems, verifiers (claims extracted by the answering
model), evaluator and report are the existing code; the only new piece is the client: an OpenAI
chat-completions client with the same interface as the frozen OllamaChat (`__call__` for answers,
`request` for claim extraction), so every output record has the same format as the local runs.

* API key: only from the environment variable OPENAI_API_KEY (read by the openai package); it is
  never written to a file, a log or an error message (errors are redacted).
* Settings: the lowest reasoning effort the model accepts, temperature 0 and seed 0 if accepted;
  `check` finds out (one API call per invocation) and the run uses exactly what `check` recorded,
  with the model string the API returned.
* Structured output: the frozen JSON schemas, sent in strict mode (strict mode requires
  "additionalProperties": false on every object; nothing else changes).
* Robustness: resumable per item; transport failures (429, 5xx, timeouts, connection errors) are
  retried with exponential backoff, at most 5 attempts in all, each retry logged; anything else
  (other 4xx, refusals, invalid JSON) is a failure, scored like the local runs, never retried.
* Budget: cost per call from the plan's prices; the run stops cleanly before a call once the
  cumulative cost reaches MAX_USD, and resumes where it stopped.
* Execution modes: synchronous, or the Batch API (answers in one batch, then claim extraction in a
  second batch built from the answers); records are identical in format, the mode is recorded.

Commands (run from the repository root; check/run/batch need OPENAI_API_KEY in the environment):
    python -m src.models_api_v2 estimate                    # offline: calls, tokens, USD (no network)
    python -m src.models_api_v2 check                       # exactly one small API call
    python -m src.models_api_v2 run                         # synchronous, resumable, budget-capped
    python -m src.models_api_v2 batch-submit --stage answers|claims
    python -m src.models_api_v2 batch-collect --stage answers|claims
    python -m src.models_api_v2 report                      # pre-registered report (no API call)
"""

import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time

from src import models_local as frozen
from src.evaluate import evaluate_run, read_jsonl
from src.models_local_v2 import RunFolderV2, runner_code_version
from src.prompts_v2 import generic_abstention
from src.systems.common import OUTPUT_SCHEMA, output_record, parse_output
from src.verify.claim_check import CLAIM_SCHEMA


PLAN = Path("docs/gpt51_plan.json")
ROOT = Path("results/models_api_v2")
MAX_ATTEMPTS = 5
TIMEOUT_S = 300
TRANSPORT = "request failed"
SECRET = re.compile(r"sk-[A-Za-z0-9_\-]{8,}")
SCHEMA_NAMES = {"output": OUTPUT_SCHEMA, "claims": CLAIM_SCHEMA}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def load_plan(path=PLAN):
    plan = json.loads(Path(path).read_text(encoding="utf-8"))
    plan["path"] = str(path)
    return plan


def redact(text):
    """Remove anything that looks like an API key, and the key from the environment itself."""
    text = SECRET.sub("sk-[redacted]", str(text))
    key = os.environ.get("OPENAI_API_KEY")
    return text.replace(key, "[redacted]") if key else text


def strict(schema):
    """The frozen schema with "additionalProperties": false on every object (required by strict mode)."""
    schema = copy.deepcopy(schema)

    def walk(node):
        if isinstance(node, dict):
            if node.get("type") == "object":
                node["additionalProperties"] = False
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)
    walk(schema)
    return schema


def schema_name(schema):
    return next((name for name, known in SCHEMA_NAMES.items() if known is schema or known == schema), "output")


def usage_of(response):
    """{input, cached, output, reasoning} tokens from a chat-completions usage object or dict."""
    usage = response.get("usage") if isinstance(response, dict) else getattr(response, "usage", None)
    get = lambda obj, key: (obj.get(key) if isinstance(obj, dict) else getattr(obj, key, None)) if obj else None
    prompt_details, completion_details = get(usage, "prompt_tokens_details"), get(usage, "completion_tokens_details")
    return {"input": get(usage, "prompt_tokens") or 0, "cached": get(prompt_details, "cached_tokens") or 0,
            "output": get(usage, "completion_tokens") or 0, "reasoning": get(completion_details, "reasoning_tokens") or 0}


def usd(usage, prices):
    """Cost in USD; output tokens include reasoning tokens (billed as output)."""
    return ((usage["input"] - usage["cached"]) * prices["input"] + usage["cached"] * prices["cached_input"]
            + usage["output"] * prices["output"]) / 1e6


class BudgetExceeded(Exception):
    pass


class Ledger:
    """Append-only cost log over all API calls of this plan (results/models_api_v2/costs.jsonl)."""

    def __init__(self, path, max_usd):
        self.path, self.max_usd = Path(path), max_usd
        self.total = sum(r["usd"] for r in read_jsonl(self.path)) if self.path.is_file() else 0.0

    def check(self, upcoming=0.0):
        if self.total + upcoming >= self.max_usd:
            raise BudgetExceeded(f"cumulative cost ${self.total:.2f} has reached the cap MAX_USD ${self.max_usd:.2f}"
                                 + (f" (with ${upcoming:.2f} about to be committed)" if upcoming else ""))

    def add(self, cost, record):
        self.total += cost
        self.path.parent.mkdir(parents=True, exist_ok=True)
        frozen.append(self.path, {**record, "usd": cost, "cumulative_usd": round(self.total, 6)})


def retryable(error):
    """429, 5xx, timeouts and connection errors (transport); everything else is final."""
    import openai
    status = getattr(error, "status_code", None)
    if isinstance(status, int):
        return status == 429 or status >= 500
    return isinstance(error, (openai.APITimeoutError, openai.APIConnectionError, TimeoutError, ConnectionError))


class OpenAIChat:
    """Same interface as src.systems.common.OllamaChat: request(messages, schema) -> (call, content, error)
    and __call__(messages) -> call record plus the shared output fields."""

    def __init__(self, model, settings, prices, ledger, client=None, retries_log=None, mode="sync", sleep=time.sleep):
        import openai
        self.model, self.settings, self.prices, self.ledger, self.mode = model, dict(settings), prices, ledger, mode
        self.client = client if client is not None else openai.OpenAI(max_retries=0, timeout=TIMEOUT_S)
        self.retries_log, self.sleep = retries_log, sleep
        self.info = {"provider": "openai", "model": model, "digest": model, "settings": self.settings,
                     "openai_package": openai.__version__, "endpoint": "chat.completions", "execution_mode": mode,
                     "format": strict(OUTPUT_SCHEMA), "prices_per_million": prices}

    def body(self, messages, schema):
        return {"model": self.model, "messages": messages,
                "response_format": {"type": "json_schema",
                                    "json_schema": {"name": schema_name(schema), "schema": strict(schema), "strict": True}},
                **self.settings}

    def record(self, messages, response, started, latency, error):
        """The OllamaChat call record, plus the OpenAI provenance fields."""
        data = response if isinstance(response, dict) or response is None else response.model_dump()
        usage = usage_of(data) if data else {"input": 0, "cached": 0, "output": 0, "reasoning": 0}
        cost = usd(usage, self.prices) if data else 0.0
        return {"model": self.model, "digest": self.model, "options": self.settings, "messages": messages,
                "requested_at": started, "latency_s": latency, "raw_response": data,
                "prompt_eval_count": usage["input"] if data else None, "eval_count": usage["output"] if data else None,
                "execution_mode": self.mode, "response_id": data.get("id") if data else None,
                "model_returned": data.get("model") if data else None,
                "system_fingerprint": data.get("system_fingerprint") if data else None,
                "usage": usage, "usd": round(cost, 8)}

    @staticmethod
    def content_of(data):
        if not data:
            return ""
        message = (data.get("choices") or [{}])[0].get("message") or {}
        return message.get("content") or ""

    def request(self, messages, schema):
        self.ledger.check()
        started, clock, response, error = now(), time.monotonic(), None, None
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                response = self.client.chat.completions.create(**self.body(messages, schema))
                error = None
                break
            except Exception as failure:  # classified below; never re-raised with the key in it
                message = redact(f"{type(failure).__name__}: {failure}")
                if retryable(failure) and attempt < MAX_ATTEMPTS:
                    wait = min(60, 2 ** attempt)
                    if self.retries_log:
                        frozen.append(self.retries_log, {"at": now(), "attempt": attempt, "error": message, "wait_s": wait})
                    self.sleep(wait)
                    continue
                error = f"{TRANSPORT}: {message}" if retryable(failure) else f"request rejected: {message}"
                break
        call = self.record(messages, response, started, round(time.monotonic() - clock, 3), error)
        if response is not None:
            self.ledger.add(call["usd"], {"at": now(), "response_id": call["response_id"], "usage": call["usage"],
                                          "mode": self.mode})
        return call, self.content_of(call["raw_response"]), error

    def __call__(self, messages):
        call, content, error = self.request(messages, OUTPUT_SCHEMA)
        fields, parse_error = parse_output(content) if call["raw_response"] else (None, None)
        return {**call, **output_record(fields, error or parse_error)}


# ---------------------------------------------------------------- run folders
class RunFolderAPI(RunFolderV2):
    """results/models_api_v2/<benchmark>/<model>-s<seed>/, same layout and records as the local runs."""

    def __init__(self, plan, benchmark_name, benchmark_path, model, seed):
        super().__init__(plan, benchmark_name, benchmark_path, model, seed)
        self.folder = ROOT / benchmark_name / f"{frozen.slug(model['tag'])}-s{seed}"

    def config(self, client_info, version):
        return {"command": [redact(a) for a in sys.argv], "created_at": now(), "code_version": version,
                "plan": self.plan["path"], "plan_sha256": frozen.sha256_file(self.plan["path"]),
                "prereg": self.plan["prereg"], "prereg_sha256": frozen.sha256_file(self.plan["prereg"]),
                "benchmark": str(self.benchmark), "benchmark_sha256": frozen.sha256_file(self.benchmark),
                "reviews": str(self.reviews) if self.reviews.is_file() else None,
                "reviews_sha256": frozen.sha256_file(self.reviews) if self.reviews.is_file() else None,
                "reviewed_only": True, "questions": len(self.questions),
                "question_ids": [row["id"] for row in self.questions],
                "models": {self.model["tag"]: client_info}, "ollama_version": None,
                "execution_mode": client_info["execution_mode"], "systems": list(frozen.SYSTEMS), "seed": self.seed,
                "top_k": 5, "note": "gpt51-prereg-v1: prompts-v2 systems, frozen verifiers and scoring, OpenAI API"}

    def prepare(self, client):
        version = runner_code_version()
        if version["dirty"] or not version["commit"]:
            raise ValueError(f"refusing to run with uncommitted changes: {version}")
        config_path = self.folder / "config.json"
        if config_path.is_file():
            old = json.loads(config_path.read_text(encoding="utf-8"))
            same = (old["code_version"]["commit"] == version["commit"]
                    and old["models"][self.model["tag"]]["model"] == client.info["model"]
                    and old["models"][self.model["tag"]]["settings"] == client.info["settings"]
                    and old["execution_mode"] == client.info["execution_mode"]
                    and old["benchmark_sha256"] == frozen.sha256_file(self.benchmark))
            if not same:
                raise ValueError(f"{self.folder} was started under different code, model, settings, mode or benchmark")
            return old
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / "questions.jsonl").write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in self.questions), encoding="utf-8")
        config = self.config(client.info, version)
        config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
        return config


def checked(plan):
    """The model string and settings recorded by a successful `check`; refuses otherwise."""
    path = ROOT / "check.json"
    if not path.is_file():
        raise ValueError("run `python -m src.models_api_v2 check` first")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not data.get("ok"):
        raise ValueError(f"the last check did not succeed ({data.get('error')}); run `check` again")
    return data["model_returned"], data["settings"]


def folders(plan, model):
    return [RunFolderAPI(plan, name, path, model, plan["primary_seed"]) for name, path in plan["benchmarks"].items()]


def run(plan, client=None, sleep=time.sleep, log=print):
    model_string, settings = checked(plan)
    model = {"tag": model_string}
    ledger = Ledger(ROOT / "costs.jsonl", plan["max_usd"])
    log_path = ROOT / "progress.log"
    frozen.log_line(f"start (sync): model {model_string}, settings {settings}, spent ${ledger.total:.2f} "
                    f"of ${plan['max_usd']:.2f}", log_path)
    try:
        for folder in folders(plan, model):
            if (folder.folder / "metrics.json").is_file() and folder.complete():
                frozen.log_line(f"{folder.folder} already complete", log_path)
                continue
            chat = OpenAIChat(model_string, settings, plan["prices_per_million"]["standard"], ledger, client,
                              folder.folder / "retries.jsonl", "sync", sleep)
            folder.prepare(chat)
            folder.answer_all(chat, lambda result: None)
            folder.verify_all(chat, lambda call: None)
            evaluate_run(folder.folder)
            frozen.log_line(f"{folder.folder} complete (spent ${ledger.total:.2f})", log_path)
    except BudgetExceeded as stop:
        frozen.log_line(f"STOPPED: {stop}. Everything written so far is kept; raise max_usd in the plan "
                        "(recorded as a deviation) and run again to resume.", log_path)
        return False
    frozen.log_line(f"all folders complete (spent ${ledger.total:.2f})", log_path)
    return True


# ---------------------------------------------------------------- check (exactly one API call)
def rejected_parameter(failure):
    """The request parameter an API 400 error names, if any (openai errors carry `param`, or it is in the body)."""
    param = getattr(failure, "param", None)
    body = getattr(failure, "body", None)
    if not param and isinstance(body, dict):
        param = body.get("param") or (body.get("error") or {}).get("param")
    return param


def check(plan, client=None, log=print):
    """One small call with the preferred settings minus those rejected by earlier checks. If the API
    rejects a parameter, it is recorded and the next `check` leaves it out (or takes the next reasoning
    effort); each invocation makes exactly one call."""
    import openai
    ROOT.mkdir(parents=True, exist_ok=True)
    path = ROOT / "check.json"
    previous = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    rejected = previous.get("rejected", {})
    settings = {}
    efforts = [e for e in plan["settings_preference"]["reasoning_effort"] if e not in rejected.get("reasoning_effort", [])]
    if efforts:
        settings["reasoning_effort"] = efforts[0]
    for key in ("temperature", "seed"):
        if key in plan["settings_preference"] and key not in rejected:
            settings[key] = plan["settings_preference"][key]
    ledger = Ledger(ROOT / "costs.jsonl", plan["max_usd"])
    client = client if client is not None else openai.OpenAI(max_retries=0, timeout=TIMEOUT_S)
    chat = OpenAIChat(plan["model"], settings, plan["prices_per_million"]["standard"], ledger, client, None, "sync")
    messages = [{"role": "system", "content": "Respond with JSON only, with the fields answer, abstained, cited_iris and "
                                              "claimed_supported."},
                {"role": "user", "content": "Is this a test? Answer yes."}]
    started = now()
    try:
        response = client.chat.completions.create(**chat.body(messages, OUTPUT_SCHEMA))
        data = response if isinstance(response, dict) else response.model_dump()
        fields, parse_error = parse_output(OpenAIChat.content_of(data))
        usage = usage_of(data)
        ledger.add(usd(usage, chat.prices), {"at": now(), "response_id": data.get("id"), "usage": usage, "mode": "check"})
        result = {"ok": parse_error is None, "checked_at": started, "model_requested": plan["model"],
                  "model_returned": data.get("model"), "system_fingerprint": data.get("system_fingerprint"),
                  "response_id": data.get("id"), "settings": settings, "structured_output_valid": parse_error is None,
                  "parse_error": parse_error, "usage": usage, "rejected": rejected,
                  "not_used_because_rejected": sorted(rejected), "openai_package": openai.__version__}
    except Exception as failure:
        message = redact(f"{type(failure).__name__}: {failure}")
        param = rejected_parameter(failure)
        if getattr(failure, "status_code", None) == 400 and param in settings:
            rejected.setdefault(param, [])
            if settings[param] not in rejected[param]:
                rejected[param].append(settings[param])
        result = {"ok": False, "checked_at": started, "model_requested": plan["model"], "settings": settings,
                  "error": message, "rejected_parameter": param, "rejected": rejected,
                  "next_check_will_try": "without the rejected setting" if param in settings else "the same settings"}
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    log(json.dumps({k: v for k, v in result.items() if k != "usage"}, indent=2))
    return result


# ---------------------------------------------------------------- batch mode
class Collector:
    """Stands in for the client while the existing code builds every request; records the request bodies."""

    def __init__(self, chat):
        self.chat, self.model, self.info, self.bodies = chat, chat.model, chat.info, []

    def request(self, messages, schema):
        self.bodies.append(self.chat.body(messages, schema))
        return {"model": self.model}, "", f"{TRANSPORT}: batch request not yet answered"

    def __call__(self, messages):
        self.bodies.append(self.chat.body(messages, OUTPUT_SCHEMA))
        return {"model": self.model, **output_record(None, f"{TRANSPORT}: batch request not yet answered")}


class Pending(Exception):
    pass


class Replay(OpenAIChat):
    """Answers requests from downloaded batch results; a request without a result is left for a new batch."""

    def __init__(self, chat, results):
        self.__dict__.update(chat.__dict__)
        self.results = results

    def request(self, messages, schema):
        key = body_key(self.body(messages, schema))
        if key not in self.results:
            raise Pending(key)
        item = self.results[key]
        data, error = item.get("response"), item.get("error")
        started = item.get("completed_at") or now()
        call = self.record(messages, data, started, None, error)
        if data is not None:
            self.ledger.add(call["usd"], {"at": now(), "response_id": call["response_id"], "usage": call["usage"],
                                          "mode": "batch"})
        return call, self.content_of(data), error


def body_key(body):
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def collect_bodies(plan, stage, chat):
    """Request bodies the existing code would send next (answers, or claim extractions), skipping done items."""
    bodies = []
    for folder in folders(plan, {"tag": chat.model}):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory) / folder.folder.name
            if folder.folder.is_dir():
                shutil.copytree(folder.folder, work)
            else:
                work.mkdir()
            original, folder.folder = folder.folder, work
            collector = Collector(chat)
            if stage == "answers":
                folder.answer_all(collector, lambda result: None)
            else:
                folder.verify_all(collector, lambda call: None)
            folder.folder = original
            bodies += collector.bodies
    return bodies


def batch_submit(plan, stage, client=None, log=print):
    import openai
    model_string, settings = checked(plan)
    ledger = Ledger(ROOT / "costs.jsonl", plan["max_usd"])
    chat = OpenAIChat(model_string, settings, plan["prices_per_million"]["batch"], ledger, client, None, "batch")
    state_path = ROOT / f"batch-{stage}.json"
    if state_path.is_file() and json.loads(state_path.read_text())["status"] not in ("collected",):
        raise ValueError(f"a {stage} batch is already pending ({state_path}); run batch-collect first")
    if stage == "claims":
        for folder in folders(plan, {"tag": model_string}):
            if not (folder.folder / "outputs.jsonl").is_file():
                raise ValueError("collect the answers batch before submitting claim extraction")
    for folder in folders(plan, {"tag": model_string}):
        folder.prepare(chat)
    bodies = collect_bodies(plan, stage, chat)
    unique = {body_key(b): b for b in bodies}
    if not unique:
        log(f"nothing to submit for {stage}")
        return None
    enc = encoding(plan)
    observed = local_observations(plan, enc)
    output = observed["answer_output"] if stage == "answers" else observed["claim_output"]
    estimate = estimate_bodies(list(unique.values()), plan, "batch", output, enc)
    ledger.check(estimate["usd"])
    lines = "".join(json.dumps({"custom_id": key, "method": "POST", "url": "/v1/chat/completions", "body": body},
                               ensure_ascii=False) + "\n" for key, body in unique.items())
    client = client if client is not None else openai.OpenAI(max_retries=0, timeout=TIMEOUT_S)
    upload = client.files.create(file=(f"batch-{stage}.jsonl", lines.encode("utf-8")), purpose="batch")
    batch = client.batches.create(input_file_id=upload.id, endpoint="/v1/chat/completions", completion_window="24h")
    state = {"stage": stage, "status": "submitted", "submitted_at": now(), "batch_id": batch.id, "input_file_id": upload.id,
             "requests": len(unique), "estimated_usd": estimate["usd"], "model": model_string, "settings": settings}
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    log(json.dumps(state, indent=2))
    return state


def batch_collect(plan, stage, client=None, log=print):
    import openai
    model_string, settings = checked(plan)
    state_path = ROOT / f"batch-{stage}.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    client = client if client is not None else openai.OpenAI(max_retries=0, timeout=TIMEOUT_S)
    batch = client.batches.retrieve(state["batch_id"])
    if batch.status != "completed":
        log(f"batch {state['batch_id']} is {batch.status}; collect again later")
        return False
    results = {}
    for file_id in (batch.output_file_id, getattr(batch, "error_file_id", None)):
        if not file_id:
            continue
        for line in client.files.content(file_id).text.splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            response = (item.get("response") or {})
            status = response.get("status_code")
            if status == 200:
                results[item["custom_id"]] = {"response": response.get("body"), "error": None,
                                              "completed_at": datetime.fromtimestamp(
                                                  batch.completed_at, timezone.utc).isoformat()}
            elif status is not None and not (status == 429 or status >= 500):  # final: a failure, like sync mode
                results[item["custom_id"]] = {"response": None,
                                              "error": f"request rejected: batch item status {status}"}
            # transport-type failures stay out of `results`: the next batch-submit sends them again
    ledger = Ledger(ROOT / "costs.jsonl", plan["max_usd"])
    chat = OpenAIChat(model_string, settings, plan["prices_per_million"]["batch"], ledger, client, None, "batch")
    replay = Replay(chat, results)
    pending = 0
    for folder in folders(plan, {"tag": model_string}):
        folder.prepare(chat)
        try:
            if stage == "answers":
                answer_pending(folder, replay)
            else:
                verify_pending(folder, replay)
                with generic_abstention():
                    evaluate_run(folder.folder)
        except Pending:
            pending += 1
    state.update(status="collected", collected_at=now(), results=len(results), folders_with_pending=pending)
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    log(json.dumps(state, indent=2))
    return True


def answer_pending(folder, replay):
    """answer_all, stopping at the first request the batch did not answer (resubmitted later)."""
    folder.answer_all(replay, lambda result: None)


def verify_pending(folder, replay):
    folder.verify_all(replay, lambda call: None)


# ---------------------------------------------------------------- offline estimate
def encoding(plan):
    os.environ["TIKTOKEN_CACHE_DIR"] = str(Path(plan["tiktoken"]["cache_dir"]).resolve())
    import tiktoken
    return tiktoken.get_encoding(plan["tiktoken"]["encoding"])


def input_tokens(body, enc):
    """Messages (content + 3 per message + 3 for the reply) plus the response-format schema."""
    tokens = 3 + sum(3 + len(enc.encode(m["content"])) for m in body["messages"])
    return tokens + len(enc.encode(json.dumps(body["response_format"])))


def estimate_bodies(bodies, plan, mode, output_tokens, enc=None):
    enc = enc or encoding(plan)
    prices = plan["prices_per_million"]["batch" if mode == "batch" else "standard"]
    tokens_in = sum(input_tokens(b, enc) for b in bodies)
    tokens_out = output_tokens * len(bodies) * (1 + plan["estimate"]["reasoning_margin"])
    return {"calls": len(bodies), "input_tokens": tokens_in, "output_tokens": round(tokens_out),
            "usd": (tokens_in * prices["input"] + tokens_out * prices["output"]) / 1e6}


def local_observations(plan, enc):
    """Mean output tokens per call (o200k_base) and claim-extraction counts from the local held-out runs."""
    out = {"answer_output": [], "claim_output": [], "claim_input": [], "claim_calls": []}
    for folder in sorted(Path("results/models_local_v2").glob("v2-heldout-*/*-s0")):
        for record in read_jsonl(folder / "outputs.jsonl"):
            content = ((record.get("raw_response") or {}).get("message") or {}).get("content") or ""
            out["answer_output"].append(len(enc.encode(content)))
        calls = 0
        for record in read_jsonl(folder / "outputs.claim_check.jsonl"):
            call = record["verification"].get("extraction_call")
            if call:
                calls += 1
                out["claim_output"].append(len(enc.encode(call.get("content") or "")))
                out["claim_input"].append(3 + sum(3 + len(enc.encode(m["content"])) for m in call["messages"]))
        out["claim_calls"].append(calls)
    mean = lambda values: sum(values) / len(values) if values else 0
    return {key: mean(values) for key, values in out.items()} | {"local_folders": len(out["claim_calls"])}


def estimate(plan, log=print):
    """Every answer prompt is built by the existing code (retrieval included); claim-extraction prompts depend
    on GPT-5.1's answers, so their number and size are taken from the local held-out runs. No network."""
    import socket
    original = socket.socket.connect

    def refuse(*arguments, **keywords):
        raise RuntimeError("estimate must not use the network")
    socket.socket.connect = refuse
    try:
        enc = encoding(plan)
        observed = local_observations(plan, enc)
        chat = OpenAIChat(plan["model"], {"reasoning_effort": plan["settings_preference"]["reasoning_effort"][0]},
                          plan["prices_per_million"]["standard"], Ledger(Path(tempfile.mkdtemp()) / "c.jsonl", 1e9),
                          client=object(), mode="sync")
        model = {"tag": plan["model"]}
        answer_bodies = []
        for folder in folders(plan, model):
            with tempfile.TemporaryDirectory() as directory:
                folder.folder = Path(directory)
                collector = Collector(chat)
                folder.answer_all(collector, lambda result: None)
                answer_bodies += collector.bodies
        claim_schema_tokens = len(enc.encode(json.dumps(chat.body([], CLAIM_SCHEMA)["response_format"])))
        claim_calls = round(observed["claim_calls"] * len(plan["benchmarks"]))
        claim_in = claim_calls * (observed["claim_input"] + claim_schema_tokens)
        result = {"assumptions": {
            "answer_prompts": "built exactly as the run builds them (prompts-v2 systems, retrieval, strict schema)",
            "claim_calls": f"mean claim extractions per folder in the {observed['local_folders']} local held-out folders "
                           f"({observed['claim_calls']:.0f}) x {len(plan['benchmarks'])} wordings",
            "claim_input": f"mean input of the local extraction prompts ({observed['claim_input']:.0f} tokens) + schema "
                           f"({claim_schema_tokens})",
            "output": f"mean o200k_base length of the local outputs: answers {observed['answer_output']:.0f}, claims "
                      f"{observed['claim_output']:.0f} tokens, plus a {plan['estimate']['reasoning_margin']:.0%} margin "
                      "for reasoning tokens",
            "cached_input": "none assumed (upper bound)"}}
        for mode in ("standard", "batch"):
            answers = estimate_bodies(answer_bodies, plan, mode, observed["answer_output"], enc)
            prices = plan["prices_per_million"][mode]
            claim_out = claim_calls * observed["claim_output"] * (1 + plan["estimate"]["reasoning_margin"])
            claims_usd = (claim_in * prices["input"] + claim_out * prices["output"]) / 1e6
            result[mode] = {"calls": answers["calls"] + claim_calls, "answer_calls": answers["calls"],
                            "claim_calls": claim_calls, "input_tokens": answers["input_tokens"] + round(claim_in),
                            "output_tokens": answers["output_tokens"] + round(claim_out),
                            "usd": round(answers["usd"] + claims_usd, 2)}
        result["max_usd"] = plan["max_usd"]
    finally:
        socket.socket.connect = original
    (ROOT / "estimate.json").parent.mkdir(parents=True, exist_ok=True)
    (ROOT / "estimate.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    log(json.dumps(result, indent=2))
    return result


# ---------------------------------------------------------------- report
def report(plan, log=print):
    """The benchmark-v2 report (src.report_v2) on the GPT-5.1 folders alone (not pooled with local models)."""
    from src import report_v2
    model_string, _ = checked(plan)
    report_plan = ROOT / "report_plan.json"
    report_plan.write_text(json.dumps({"models": [{"tag": model_string}], "primary_seed": plan["primary_seed"]}) + "\n")
    report_v2.PLAN, report_v2.RUNS, report_v2.OUT = report_plan, ROOT, Path("results/report_gpt51")
    text = report_v2.build(log=log).replace("All five models pooled unless stated.",
                                            f"Single model: {model_string} (analysed separately, not pooled).")
    (report_v2.OUT / "report.md").write_text(text + "\n", encoding="utf-8")
    log(text)
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("estimate", "check", "run", "batch-submit", "batch-collect", "report"))
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--stage", choices=("answers", "claims"))
    arguments = parser.parse_args()
    plan = load_plan(arguments.plan)
    try:
        if arguments.command == "estimate":
            estimate(plan)
        elif arguments.command == "check":
            check(plan)
        elif arguments.command == "report":
            report(plan)
        else:
            if not os.environ.get("OPENAI_API_KEY"):
                raise ValueError("set OPENAI_API_KEY in the environment of this command only")
            with generic_abstention():
                if arguments.command == "run":
                    sys.exit(0 if run(plan) else 3)
                if not arguments.stage:
                    raise ValueError("--stage answers|claims is required")
                (batch_submit if arguments.command == "batch-submit" else batch_collect)(plan, arguments.stage)
    except (ValueError, OSError, BudgetExceeded) as error:
        parser.exit(1, f"Error: {redact(error)}\n")


if __name__ == "__main__":
    main()
