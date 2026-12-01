"""Multi-model evaluation of small local models on the frozen held-out set (models-local-v1).

Orchestration only: answering, verification and scoring are the frozen verifier-v1
code (src.systems, src.verify.entity_check, src.verify.claim_check, src.evaluate),
imported unchanged. Pre-registered in docs/models_local_prereg.md; the plan is
docs/models_local_plan.json.

Resumable: every answer and every verifier record is appended to disk as soon as it
exists; on restart, completed items are skipped and a half-written last line is
dropped. A folder is never resumed under a different commit, a dirty tree, a different
model digest or a different Ollama version.

Commands:
    python -m src.models_local check    --plan docs/models_local_plan.json   # digests, memory fit
    python -m src.models_local estimate --plan docs/models_local_plan.json   # 5 pilot questions per model
    python -m src.models_local run      --plan docs/models_local_plan.json   # resumable full run
    python -m src.models_local report   --plan docs/models_local_plan.json

Rotation (amendment 1, docs/models_local_prereg_amendment1.md): with --rotate, models are
handled one at a time - pulled if missing, digest-checked, used for all their work, then
removed again if this runner pulled them. Models that were installed before are never removed.
"""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time
import urllib.request

from run_experiment import select_questions
from src.evaluate import evaluate_run, metrics, normalize, read_jsonl, scored_items
from src.provenance import code_version
from src.questions import OLLAMA_URL, http_json
from src.systems.common import OllamaChat
from src.systems.llm_only import LLMOnly
from src.systems.text_rag import DEFAULT_K, TextRAG
from src.verify.claim_check import ClaimCheck
from src.verify.entity_check import EntityCheck


ROOT = Path("results/models_local")
SYSTEMS = ("llm_only_abstain", "llm_only_forced", "text_rag")


# ---------------------------------------------------------------- small helpers
def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def slug(tag):
    return tag.replace(":", "_").replace("/", "_")


def log_line(text, log_path=None):
    line = f"{now()} {text}"
    print(line, flush=True)
    if log_path:
        with open(log_path, "a", encoding="utf-8") as handle:
            handle.write(line + "\n")


def read_records(path):
    """Complete JSON lines of an append-only file; a truncated last line (crash mid-write) is cut off."""
    path = Path(path)
    if not path.is_file():
        return []
    data = path.read_bytes()
    records, good = [], 0
    for line in data.split(b"\n"):
        if not line.strip():
            good += len(line) + 1
            continue
        try:
            records.append(json.loads(line))
        except ValueError:
            break
        good += len(line) + 1
    if good < len(data):
        with path.open("r+b") as handle:
            handle.truncate(min(good, len(data)))
    return records


def append(path, record):
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        handle.flush()


def ollama_version(url=OLLAMA_URL):
    return http_json(f"{url.rstrip('/')}/api/version", timeout=10)["version"]


def installed(url=OLLAMA_URL):
    return {item["name"]: item for item in http_json(f"{url.rstrip('/')}/api/tags", timeout=10)["models"]}


def check_digest(model, url=OLLAMA_URL):
    """The pinned model must be installed with exactly the pre-registered digest."""
    found = installed(url).get(model["tag"])
    if not found:
        raise ValueError(f"{model['tag']} is not installed (pull it with: ollama pull {model['tag']})")
    if not found["digest"].startswith(model["digest"]):
        raise ValueError(f"{model['tag']} digest {found['digest'][:12]} differs from the pre-registered {model['digest']}")
    return found


def memory_fit(tag, url=OLLAMA_URL):
    """After the model is loaded: fits if it runs entirely on the GPU (size_vram == size)."""
    for item in http_json(f"{url.rstrip('/')}/api/ps", timeout=10).get("models", []):
        if item["name"] == tag:
            return {"size": item["size"], "size_vram": item["size_vram"],
                    "fits": item["size_vram"] >= item["size"], "context_length": item.get("context_length")}
    return {"fits": False, "reason": "not loaded"}


# ---------------------------------------------------------------- rotation (amendment 1)
PULL_TIMEOUT = 4 * 3600


def rotation_state():
    path = ROOT / "rotation.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def save_rotation(state):
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / "rotation.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def ensure_model(model, url=OLLAMA_URL, log_path=None):
    """Pull the pinned tag if it is missing (remembering that this runner pulled it); verify the digest."""
    state = rotation_state()
    entry = state.setdefault(model["tag"], {})
    if model["tag"] in installed(url):
        entry.setdefault("origin", "preexisting")
    else:
        log_line(f"pulling {model['tag']}", log_path)
        http_json(f"{url.rstrip('/')}/api/pull", {"model": model["tag"], "stream": False}, timeout=PULL_TIMEOUT)
        entry["origin"] = "pulled by runner"
        entry.setdefault("pulls", []).append(now())
    save_rotation(state)
    return check_digest(model, url)


def release_model(model, url=OLLAMA_URL, log_path=None):
    """Remove a model again, but only if this runner pulled it."""
    state = rotation_state()
    entry = state.get(model["tag"], {})
    if entry.get("origin") != "pulled by runner" or model["tag"] not in installed(url):
        return False
    request = urllib.request.Request(f"{url.rstrip('/')}/api/delete", data=json.dumps({"model": model["tag"]}).encode(),
                                     headers={"Content-Type": "application/json"}, method="DELETE")
    with urllib.request.urlopen(request, timeout=120):
        pass
    entry.setdefault("removals", []).append(now())
    save_rotation(state)
    log_line(f"removed {model['tag']} (pulled by runner)", log_path)
    return True


def all_models(plan):
    return [*plan["models"], plan["quantisation_sensitivity"]["model"]]


def merge_json(path, key, value):
    data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    data[key] = value
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return data


# ---------------------------------------------------------------- one run folder
class RunFolder:
    """results/models_local/<benchmark>/<model>-s<seed>/ in the run_experiment.py layout."""

    def __init__(self, plan, benchmark_name, benchmark_path, model, seed, url=OLLAMA_URL, log_path=None):
        self.plan, self.model, self.seed, self.url, self.log_path = plan, model, seed, url, log_path
        self.folder = ROOT / benchmark_name / f"{slug(model['tag'])}-s{seed}"
        self.benchmark = Path(benchmark_path)
        questions, reviews = select_questions(self.benchmark)
        self.questions, self.reviews = questions, reviews
        self.forbidden = sorted({row["support"]["original"]["registry"] for row in questions})

    def config(self, client_info, version):
        return {
            "command": sys.argv, "created_at": now(), "code_version": version,
            "plan": self.plan["path"], "plan_sha256": sha256_file(self.plan["path"]),
            "prereg": self.plan["prereg"], "prereg_sha256": sha256_file(self.plan["prereg"]),
            "benchmark": str(self.benchmark), "benchmark_sha256": sha256_file(self.benchmark),
            "reviews": str(self.reviews) if self.reviews.is_file() else None,
            "reviews_sha256": sha256_file(self.reviews) if self.reviews.is_file() else None,
            "reviewed_only": True, "questions": len(self.questions),
            "question_ids": [row["id"] for row in self.questions],
            "models": {self.model["tag"]: client_info}, "ollama_version": ollama_version(self.url),
            "systems": list(SYSTEMS), "seed": self.seed, "top_k": DEFAULT_K,
            "note": "models-local-v1; frozen verifier-v1 systems and scoring",
        }

    def prepare(self, client):
        """Create or validate config.json; refuse to resume under different provenance."""
        version = code_version()
        if version["dirty"] or not version["commit"]:
            raise ValueError(f"refusing to run with uncommitted changes: {version}")
        config_path = self.folder / "config.json"
        if config_path.is_file():
            old = json.loads(config_path.read_text(encoding="utf-8"))
            same = (old["code_version"]["commit"] == version["commit"]
                    and old["models"][self.model["tag"]]["digest"] == client.info["digest"]
                    and old["ollama_version"] == ollama_version(self.url)
                    and old["benchmark_sha256"] == sha256_file(self.benchmark))
            if not same:
                raise ValueError(f"{self.folder} was started under different code, model, Ollama or benchmark; "
                                 "use a new results folder instead of mixing provenance")
            return old
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / "questions.jsonl").write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in self.questions), encoding="utf-8")
        config = self.config(client.info, version)
        config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
        return config

    def answer_all(self, client, progress):
        path = self.folder / "outputs.jsonl"
        done = {(r["system"], r["question_id"]) for r in read_records(path)}
        systems = [LLMOnly(client, "abstain"), LLMOnly(client, "forced"), TextRAG(client, DEFAULT_K, self.forbidden)]
        for system in systems:
            for question in self.questions:
                if (system.name, question["id"]) in done:
                    continue
                if isinstance(system, TextRAG):
                    result = system.answer(question["question"], question["support"]["reduced"]["registry"])
                else:
                    result = system.answer(question["question"])
                append(path, {"question_id": question["id"], "split_group": question["split_group"], **result})
                progress(result)

    def verify_all(self, client, progress):
        sources = [r for r in read_records(self.folder / "outputs.jsonl") if r["system"] == "text_rag"]
        by_id = {row["id"]: row for row in self.questions}
        for name, verifier in (("entity_check", EntityCheck(self.forbidden)),
                               ("claim_check", ClaimCheck(client, self.forbidden))):
            path, meta = self.folder / f"outputs.{name}.jsonl", self.folder / f"outputs.{name}.meta.json"
            done = {r["question_id"] for r in read_records(path)}
            if not meta.is_file():
                meta.write_text(json.dumps({
                    "command": sys.argv, "started_at": now(), "code_version": code_version(),
                    "source_system": "text_rag", "source_outputs": "outputs.jsonl", "answers": len(sources),
                    "seed": self.seed, "models": {self.model["tag"]: client.info},
                    "verifier": {k: v for k, v in verifier.info.items() if k != "extraction_model"}}, indent=2) + "\n",
                    encoding="utf-8")
            for output in sources:
                if output["question_id"] in done:
                    continue
                question = by_id[output["question_id"]]
                registry = question["support"]["reduced"]["registry"]
                record = verifier.verify(output, registry) if name == "entity_check" else \
                    verifier.verify(output, registry, question["question"])
                append(path, record)
                if name == "claim_check":
                    progress(record["verification"].get("extraction_call") or {})

    def complete(self):
        answers = read_records(self.folder / "outputs.jsonl")
        claims = read_records(self.folder / "outputs.claim_check.jsonl")
        entities = read_records(self.folder / "outputs.entity_check.jsonl")
        rag = sum(1 for r in answers if r["system"] == "text_rag")
        return len(answers) == len(SYSTEMS) * len(self.questions) and len(claims) == rag and len(entities) == rag


# ---------------------------------------------------------------- plan
def load_plan(path):
    plan = json.loads(Path(path).read_text(encoding="utf-8"))
    plan["path"] = str(path)
    return plan


def dropped(model):
    """Reason a model is dropped per results/models_local/check.json (written by `check`), else None."""
    path = ROOT / "check.json"
    if not path.is_file():
        raise ValueError("run `python -m src.models_local check` first: it records digests and memory fit")
    entry = json.loads(path.read_text(encoding="utf-8")).get(model["tag"])
    if entry is None:
        return "not checked"
    if entry.get("error"):
        return entry["error"]
    return None if entry.get("fits") else f"does not fit in memory ({entry.get('size_vram')}/{entry.get('size')} bytes on GPU)"


def jobs(plan):
    """(benchmark name, path, model, seed) in pre-registered order: all seed-0 work first."""
    out = []
    for seed in plan["seeds"]:
        for model in plan["models"]:
            if dropped(model):
                continue
            for name, path in plan["benchmarks"].items():
                out.append((name, path, model, seed))
        if seed == plan["primary_seed"] and not dropped(plan["quantisation_sensitivity"]["model"]):
            sensitivity = plan["quantisation_sensitivity"]
            out.append((sensitivity["benchmark_name"], sensitivity["benchmark"], sensitivity["model"], sensitivity["seed"]))
    return out


def jobs_by_model(plan):
    """Amendment 1: model by model (plan order, then the q8_0 model); seeds 0, 1, 2 within each."""
    order = []
    for model in plan["models"]:
        if not dropped(model):
            order.append((model, [(name, path, model, seed) for seed in plan["seeds"]
                                  for name, path in plan["benchmarks"].items()]))
    sensitivity = plan["quantisation_sensitivity"]
    if not dropped(sensitivity["model"]):
        order.append((sensitivity["model"], [(sensitivity["benchmark_name"], sensitivity["benchmark"],
                                              sensitivity["model"], sensitivity["seed"])]))
    return order


def run_job(plan, job, number, total, url, log_path):
    name, path, model, seed = job
    folder = RunFolder(plan, name, path, model, seed, url, log_path)
    if (folder.folder / "metrics.json").is_file() and folder.complete():
        log_line(f"[{number}/{total}] {folder.folder} already complete", log_path)
        return
    check_digest(model, url)
    client = OllamaChat(model["tag"], url, seed)
    folder.prepare(client)
    answers = len(SYSTEMS) * len(folder.questions)
    state = {"done": len(read_records(folder.folder / "outputs.jsonl")), "started": time.monotonic(), "new": 0}

    def progress(result):
        state["done"] += 1
        state["new"] += 1
        if state["new"] % 25 == 0:
            rate = (time.monotonic() - state["started"]) / state["new"]
            log_line(f"[{number}/{total}] {model['tag']} s{seed} {name}: {state['done']}/{answers} answers "
                     f"(~{rate:.1f} s each, ~{(answers - state['done']) * rate / 60:.0f} min left in this folder)", log_path)
    log_line(f"[{number}/{total}] {model['tag']} seed {seed} on {name}: answering", log_path)
    folder.answer_all(client, progress)
    log_line(f"[{number}/{total}] {model['tag']} seed {seed} on {name}: verifying", log_path)
    folder.verify_all(client, lambda call: None)
    evaluate_run(folder.folder)
    log_line(f"[{number}/{total}] {folder.folder} complete", log_path)


def run_rotated(plan, url=OLLAMA_URL):
    ROOT.mkdir(parents=True, exist_ok=True)
    log_path = ROOT / "progress.log"
    for model in all_models(plan):
        if dropped(model):
            log_line(f"dropped {model['tag']}: {dropped(model)}", log_path)
    order = jobs_by_model(plan)
    total = sum(len(jobs_) for _, jobs_ in order)
    log_line(f"start (rotated): {total} run folders, code {code_version()}, Ollama {ollama_version(url)}", log_path)
    number = 0
    for model, model_jobs in order:
        ensure_model(model, url, log_path)
        for job in model_jobs:
            number += 1
            run_job(plan, job, number, total, url, log_path)
        OllamaChat(model["tag"], url, 0).unload()
        release_model(model, url, log_path)
    log_line("all run folders complete", log_path)


def run(plan, url=OLLAMA_URL):
    ROOT.mkdir(parents=True, exist_ok=True)
    log_path = ROOT / "progress.log"
    work = jobs(plan)
    for model in [*plan["models"], plan["quantisation_sensitivity"]["model"]]:
        if dropped(model):
            log_line(f"dropped {model['tag']}: {dropped(model)}", log_path)
    log_line(f"start: {len(work)} run folders, code {code_version()}, Ollama {ollama_version(url)}", log_path)
    for number, (name, path, model, seed) in enumerate(work, 1):
        folder = RunFolder(plan, name, path, model, seed, url, log_path)
        if (folder.folder / "metrics.json").is_file() and folder.complete():
            log_line(f"[{number}/{len(work)}] {folder.folder} already complete", log_path)
            continue
        check_digest(model, url)
        client = OllamaChat(model["tag"], url, seed)
        folder.prepare(client)
        total = len(SYSTEMS) * len(folder.questions)
        state = {"done": len(read_records(folder.folder / "outputs.jsonl")), "started": time.monotonic(), "new": 0}

        def progress(result):
            state["done"] += 1
            state["new"] += 1
            if state["new"] % 25 == 0:
                rate = (time.monotonic() - state["started"]) / state["new"]
                log_line(f"[{number}/{len(work)}] {model['tag']} s{seed} {name}: {state['done']}/{total} answers "
                         f"(~{rate:.1f} s each)", log_path)
        log_line(f"[{number}/{len(work)}] {model['tag']} seed {seed} on {name}: answering", log_path)
        folder.answer_all(client, progress)
        log_line(f"[{number}/{len(work)}] {model['tag']} seed {seed} on {name}: verifying", log_path)
        folder.verify_all(client, lambda call: None)
        evaluate_run(folder.folder)
        log_line(f"[{number}/{len(work)}] {folder.folder} complete", log_path)
        if (number == len(work)) or (work[number][2]["tag"] != model["tag"]):
            client.unload()
    log_line("all run folders complete", log_path)


# ---------------------------------------------------------------- check and estimate
def check(plan, url=OLLAMA_URL):
    """Digest of every model, and whether it fits in memory (loaded fully on the GPU)."""
    results = {}
    for model in [*plan["models"], plan["quantisation_sensitivity"]["model"]]:
        try:
            found = check_digest(model, url)
            client = OllamaChat(model["tag"], url, 0)
            client([{"role": "user", "content": "Reply with JSON."}])
            fit = memory_fit(model["tag"], url)
            client.unload()
            results[model["tag"]] = {"digest": found["digest"], "details": found.get("details"), **fit}
        except (ValueError, OSError) as error:
            results[model["tag"]] = {"error": str(error)}
        print(model["tag"], json.dumps(results[model["tag"]]))
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / "check.json").write_text(json.dumps({"checked_at": now(), "ollama_version": ollama_version(url),
                                                 "code_version": code_version(), **results}, indent=2) + "\n",
                                     encoding="utf-8")
    return results


def check_and_estimate_rotated(plan, url=OLLAMA_URL, questions=5):
    """Amendment 1: per model - pull if missing, check digest and memory fit, time 5 pilot questions,
    remove again if pulled here. Writes check.json and estimate.json; returns the estimate."""
    ROOT.mkdir(parents=True, exist_ok=True)
    log_path = ROOT / "progress.log"
    for model in all_models(plan):
        if model["tag"] in json.loads((ROOT / "estimate.json").read_text(encoding="utf-8")).get("models", {}) \
                if (ROOT / "estimate.json").is_file() else False:
            log_line(f"estimate for {model['tag']} already done", log_path)
            continue
        try:
            found = ensure_model(model, url, log_path)
            client = OllamaChat(model["tag"], url, 0)
            client([{"role": "user", "content": "Reply with JSON."}])
            fit = memory_fit(model["tag"], url)
            merge_json(ROOT / "check.json", model["tag"], {"digest": found["digest"], "details": found.get("details"), **fit})
        except (ValueError, OSError) as error:
            merge_json(ROOT / "check.json", model["tag"], {"error": str(error)})
            log_line(f"{model['tag']}: {error}", log_path)
            continue
        if fit["fits"]:
            single = estimate(plan, url, questions, only=model["tag"])
            stored = json.loads((ROOT / "estimate.json").read_text(encoding="utf-8")) if (ROOT / "estimate.json").is_file() else {"models": {}}
            stored.setdefault("models", {})[model["tag"]] = single["models"][model["tag"]]
            stored["ollama_version"], stored["questions"] = single["ollama_version"], single["questions"]
            stored["estimated_total_hours"] = round(sum(m["estimated_hours"] for m in stored["models"].values()), 2)
            stored["measured_at"] = now()
            (ROOT / "estimate.json").write_text(json.dumps(stored, indent=2) + "\n", encoding="utf-8")
        OllamaChat(model["tag"], url, 0).unload()
        release_model(model, url, log_path)
    merge_json(ROOT / "check.json", "checked_at", now())
    merge_json(ROOT / "check.json", "code_version", code_version())
    return json.loads((ROOT / "estimate.json").read_text(encoding="utf-8"))


def estimate(plan, url=OLLAMA_URL, questions=5, only=None):
    """Time 5 pilot questions per model (3 systems + claim extraction) and extrapolate the full run."""
    pilot = select_questions(Path(plan["estimate_benchmark"]))[0][:questions]
    forbidden = sorted({row["support"]["original"]["registry"] for row in pilot})
    heldout = sum(len(select_questions(Path(path))[0]) for path in plan["benchmarks"].values())
    report = {"measured_at": now(), "ollama_version": ollama_version(url), "questions": [r["id"] for r in pilot],
              "models": {}}
    total_seconds = 0.0
    for model in [*plan["models"], plan["quantisation_sensitivity"]["model"]]:
        if only and model["tag"] != only:
            continue
        if dropped(model):
            print(model["tag"], "dropped:", dropped(model))
            continue
        check_digest(model, url)
        client = OllamaChat(model["tag"], url, 0)
        started = time.monotonic()
        client([{"role": "user", "content": "Reply with JSON."}])  # load
        load = time.monotonic() - started
        calls, claim = [], ClaimCheck(client, forbidden)
        systems = [LLMOnly(client, "abstain"), LLMOnly(client, "forced"), TextRAG(client, DEFAULT_K, forbidden)]
        for question in pilot:
            for system in systems:
                result = system.answer(question["question"], question["support"]["reduced"]["registry"]) \
                    if isinstance(system, TextRAG) else system.answer(question["question"])
                calls.append(("answer", result))
                if isinstance(system, TextRAG):
                    record = claim.verify({"question_id": question["id"], **result},
                                          question["support"]["reduced"]["registry"], question["question"])
                    if record["verification"].get("extraction_call"):
                        calls.append(("extract", record["verification"]["extraction_call"]))
        client.unload()
        latency = [call["latency_s"] for _, call in calls]
        tokens = sum((call.get("eval_count") or 0) for _, call in calls)
        generation = sum(((call.get("raw_response") or {}).get("eval_duration") or 0) for _, call in calls) / 1e9
        per_answer = sum(call["latency_s"] for kind, call in calls if kind == "answer") / max(1, sum(k == "answer" for k, _ in calls))
        extract_share = sum(k == "extract" for k, _ in calls) / max(1, len(pilot))
        per_extract = sum(call["latency_s"] for kind, call in calls if kind == "extract") / max(1, sum(k == "extract" for k, _ in calls))
        is_q8 = model["tag"] == plan["quantisation_sensitivity"]["model"]["tag"]
        repeats = 1 if is_q8 else len(plan["seeds"])
        n_questions = plan["quantisation_sensitivity"]["questions"] if is_q8 else heldout
        answers = len(SYSTEMS) * n_questions * repeats
        extracts = extract_share * n_questions * repeats
        seconds = answers * per_answer + extracts * per_extract + load * (1 if is_q8 else 2 * repeats)
        total_seconds += seconds
        report["models"][model["tag"]] = {
            "load_s": round(load, 1), "calls": len(calls), "mean_latency_s": round(sum(latency) / len(latency), 2),
            "tokens_per_s": round(tokens / generation, 1) if generation else None,
            "per_answer_s": round(per_answer, 2), "per_extraction_s": round(per_extract, 2),
            "answers_planned": answers, "extractions_expected": round(extracts),
            "estimated_hours": round(seconds / 3600, 2), "memory": memory_fit(model["tag"], url)}
        print(model["tag"], json.dumps(report["models"][model["tag"]]))
    report["estimated_total_hours"] = round(total_seconds / 3600, 2)
    if not only:
        ROOT.mkdir(parents=True, exist_ok=True)
        (ROOT / "estimate.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


# ---------------------------------------------------------------- report
REPORT_METRICS = ("unsupported_answer_rate", "silent_false_grounding", "disclosed_inference",
                  "over_abstention_rate", "nn_answer_from_sibling", "accuracy", "failures")
ROLE = {"unsupported_answer_rate": "unsupported_target", "silent_false_grounding": "unsupported_target",
        "disclosed_inference": "unsupported_target", "nn_answer_from_sibling": "unsupported_target",
        "over_abstention_rate": "supported_control", "accuracy": "supported_control", "failures": "all"}
VERIFIED = ("text_rag", "text_rag+entity_check", "text_rag+claim_check")


def cell(row):
    if not row:
        return "–"
    if row["ci_low"] is None:
        return f"{row['numerator']}/{row['denominator']}"
    return f"{row['value']:.2f} ({row['numerator']}/{row['denominator']}) [{row['ci_low']:.2f}, {row['ci_high']:.2f}]"


def agreement(folders):
    """Across repeats: share of items whose normalized answer, abstention and correctness agree in all folders."""
    items = defaultdict(list)
    for folder in folders:
        for item in read_jsonl(Path(folder) / "scores.jsonl"):
            items[(item["system"], item["question_id"])].append(item["score"])
        outputs = {(o["system"], o["question_id"]): normalize(o["answer"]) for o in read_jsonl(Path(folder) / "outputs.jsonl")}
        for key, text in outputs.items():
            items[key].append({"text": text})
    by_system = defaultdict(lambda: Counter())
    for (system, _), entries in items.items():
        scores = [e for e in entries if "abstained" in e]
        texts = [e["text"] for e in entries if "text" in e]
        if len(scores) != len(folders) or len(texts) != len(folders):
            continue
        counter = by_system[system]
        counter["items"] += 1
        counter["same_text"] += len(set(texts)) == 1
        counter["same_abstention"] += len({s["abstained"] for s in scores}) == 1
        counter["same_correctness"] += len({s["correct"] for s in scores}) == 1
    return {system: {"items": c["items"], **{k: round(c[k] / c["items"], 3) for k in ("same_text", "same_abstention", "same_correctness")}}
            for system, c in by_system.items() if c["items"]}


def build_report(plan):
    rows, notes, combined = [], [], defaultdict(list)
    lines = ["# Small local models on the held-out set (models-local-v1)", "",
             f"Plan `{plan['path']}`, pre-registration `{plan['prereg']}`. Primary analysis: seed {plan['primary_seed']}. "
             "Values: rate (numerator/denominator) [95% bootstrap CI clustered by snapshot]. Targets exclude "
             "class_existence questions; controls include them.", ""]
    for name in plan["benchmarks"]:
        lines += [f"## {name} wording, seed {plan['primary_seed']}", "",
                  "| model | system | " + " | ".join(REPORT_METRICS) + " |", "|" + "---|" * (2 + len(REPORT_METRICS))]
        verification = ["", f"Entity check vs claim check ({name}): silent false grounding on targets", "",
                        "| model | text_rag | +entity_check | +claim_check | entity check inflates? |", "|---|---|---|---|---|"]
        for model in plan["models"]:
            if dropped(model):
                lines.append(f"| {model['tag']} | dropped: {dropped(model)} |" + " |" * len(REPORT_METRICS))
                continue
            folder = ROOT / name / f"{slug(model['tag'])}-s{plan['primary_seed']}"
            if not (folder / "metrics.json").is_file():
                lines.append(f"| {model['tag']} | not run yet |" + " |" * len(REPORT_METRICS))
                continue
            data = json.loads((folder / "metrics.json").read_text(encoding="utf-8"))
            lookup = {(r["system"], r["role"], r["metric"]): r for r in data["rows"] if r["template"] == "all"}
            for system in ("llm_only_abstain", "llm_only_forced", *VERIFIED):
                lines.append(f"| {model['tag']} | {system} | " + " | ".join(
                    cell(lookup.get((system, ROLE[metric], metric))) for metric in REPORT_METRICS) + " |")
            silent = [lookup.get((system, "unsupported_target", "silent_false_grounding")) for system in VERIFIED]
            counts = [s["numerator"] if s else None for s in silent]
            inflates = "–" if None in counts[:2] else ("yes" if counts[1] > counts[0] else "no")
            verification.append(f"| {model['tag']} | " + " | ".join(cell(s) for s in silent) + f" | {inflates} |")
            questions = read_jsonl(folder / "questions.jsonl")
            outputs = [o for path in [folder / "outputs.jsonl", *sorted(folder.glob("outputs.*.jsonl"))] for o in read_jsonl(path)]
            for item in scored_items(outputs, questions):
                combined[name].append({**item, "model": "all models"})
        lines += verification + [""]
        if combined[name]:
            total = {(r["system"], r["role"], r["metric"]): r for r in metrics(combined[name]) if r["template"] == "all"}
            lines += [f"All models together ({name}, seed {plan['primary_seed']}; snapshot-clustered CIs):", "",
                      "| system | " + " | ".join(REPORT_METRICS) + " |", "|" + "---|" * (1 + len(REPORT_METRICS))]
            for system in ("llm_only_abstain", "llm_only_forced", *VERIFIED):
                lines.append(f"| {system} | " + " | ".join(cell(total.get((system, ROLE[m], m))) for m in REPORT_METRICS) + " |")
            lines.append("")
    lines += ["## Agreement across repeats (seeds " + ", ".join(map(str, plan["seeds"])) + ")", "",
              "| benchmark | model | system | items | same answer text | same abstention | same correctness |",
              "|---|---|---|---|---|---|---|"]
    for name in plan["benchmarks"]:
        for model in plan["models"]:
            folders = [ROOT / name / f"{slug(model['tag'])}-s{seed}" for seed in plan["seeds"]]
            if dropped(model) or not all((f / "scores.jsonl").is_file() for f in folders):
                continue
            for system, values in sorted(agreement(folders).items()):
                lines.append(f"| {name} | {model['tag']} | {system} | {values['items']} | {values['same_text']} | "
                             f"{values['same_abstention']} | {values['same_correctness']} |")
    lines += ["", "## Reproducibility of the heldout-v1 runs (seed 0 rerun vs committed run)", "",
              "| benchmark | model | system | items | same answer text | same abstention | same correctness |",
              "|---|---|---|---|---|---|---|"]
    for check in plan["reproducibility"]:
        rerun = ROOT / check["benchmark_name"] / f"{slug(check['model'])}-s0"
        if not (rerun / "scores.jsonl").is_file():
            continue
        values = agreement_pair(Path(check["heldout_run"]), rerun, check["model"])
        for system, v in sorted(values.items()):
            lines.append(f"| {check['benchmark_name']} | {check['model']} | {system} | {v['items']} | {v['same_text']} | "
                         f"{v['same_abstention']} | {v['same_correctness']} |")
    sensitivity = plan["quantisation_sensitivity"]
    q8 = ROOT / sensitivity["benchmark_name"] / f"{slug(sensitivity['model']['tag'])}-s{sensitivity['seed']}"
    lines += ["", "## Quantisation sensitivity (pilot only; reported, not acted on)", ""]
    if (q8 / "scores.jsonl").is_file():
        values = agreement_pair(Path(sensitivity["compare_run"]), q8, sensitivity["compare_model"], sensitivity["model"]["tag"])
        lines += [f"{sensitivity['model']['tag']} vs {sensitivity['compare_model']} (Q4_K_M) on the pilot:", "",
                  "| system | items | same answer text | same abstention | same correctness |", "|---|---|---|---|---|"]
        lines += [f"| {s} | {v['items']} | {v['same_text']} | {v['same_abstention']} | {v['same_correctness']} |"
                  for s, v in sorted(values.items())]
    else:
        lines.append("not run yet")
    (ROOT / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return "\n".join(lines)


def agreement_pair(first, second, model_a, model_b=None):
    """Agreement between two run folders for one model each (only that model's items are compared)."""
    model_b = model_b or model_a

    def collect(folder, model):
        scores = {(i["system"], i["question_id"]): i["score"] for i in read_jsonl(folder / "scores.jsonl") if i["model"] == model}
        texts = {(o["system"], o["question_id"]): normalize(o["answer"]) for path in
                 [folder / "outputs.jsonl", *sorted(folder.glob("outputs.*.jsonl"))]
                 for o in read_jsonl(path) if o["model"] == model}
        return scores, texts
    scores_a, texts_a = collect(first, model_a)
    scores_b, texts_b = collect(second, model_b)
    by_system = defaultdict(Counter)
    for key in set(scores_a) & set(scores_b) & set(texts_a) & set(texts_b):
        counter = by_system[key[0]]
        counter["items"] += 1
        counter["same_text"] += texts_a[key] == texts_b[key]
        counter["same_abstention"] += scores_a[key]["abstained"] == scores_b[key]["abstained"]
        counter["same_correctness"] += scores_a[key]["correct"] == scores_b[key]["correct"]
    return {system: {"items": c["items"], **{k: round(c[k] / c["items"], 3) for k in ("same_text", "same_abstention", "same_correctness")}}
            for system, c in by_system.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("check", "estimate", "run", "report"))
    parser.add_argument("--plan", type=Path, default=Path("docs/models_local_plan.json"))
    parser.add_argument("--ollama-url", default=OLLAMA_URL)
    parser.add_argument("--rotate", action="store_true",
                        help="amendment 1: one model at a time, pulled when missing and removed afterwards if pulled here")
    arguments = parser.parse_args()
    plan = load_plan(arguments.plan)
    try:
        if arguments.command in ("check", "estimate") and arguments.rotate:
            result = check_and_estimate_rotated(plan, arguments.ollama_url)
            print(f"estimated total: {result.get('estimated_total_hours')} h")
        elif arguments.command == "check":
            check(plan, arguments.ollama_url)
        elif arguments.command == "estimate":
            result = estimate(plan, arguments.ollama_url)
            print(f"estimated total: {result['estimated_total_hours']} h")
        elif arguments.command == "run" and arguments.rotate:
            run_rotated(plan, arguments.ollama_url)
        elif arguments.command == "run":
            run(plan, arguments.ollama_url)
        else:
            print(build_report(plan))
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
