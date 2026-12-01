"""Runs with prompts-v2 (docs/prompts_v2_amendment.md): the bridge run on heldout-v1, later benchmark v2.

Orchestration only. The frozen models-local runner (src.models_local: run folders,
resumption, provenance checks, rotation, verifiers, evaluator) is reused; the only
differences are the prompts-v2 systems (src.prompts_v2.LLMOnlyV2, TextRAGV2), the
prompts-v2 abstention patterns (installed for answering, verification and scoring),
and the results folder (results/models_local_v2/).

Commands (one model at a time, pulled when missing and removed afterwards only if
this runner pulled it, as amendment 1 of models-local-v1):
    python -m src.models_local_v2 check  --plan docs/prompts_v2_bridge_plan.json
    python -m src.models_local_v2 run    --plan docs/prompts_v2_bridge_plan.json
    python -m src.models_local_v2 report --plan docs/prompts_v2_bridge_plan.json
    python -m src.models_local_v2 rescore-v1 --plan docs/prompts_v2_bridge_plan.json  # evaluator-only effect
"""

import argparse
from collections import Counter, OrderedDict, defaultdict
import gc
import json
from pathlib import Path
import shutil
import sys
import tempfile

from src import models_local as frozen
from src.evaluate import evaluate_run, metrics, normalize, read_jsonl, scored_items
from src.prompts_v2 import VERSION, LLMOnlyV2, TextRAGV2, generic_abstention, ontology_of, scope_words
from src.provenance import code_version, git
from src.questions import OLLAMA_URL
from src.systems.common import OllamaChat
from src.systems.text_rag import DEFAULT_K, ReducedRegistryIndex
from src.verify.claim_check import ClaimCheck, Snapshot
from src.verify.entity_check import EntityCheck
from src.evaluate import snapshot_prefixes


ROOT = Path("results/models_local_v2")
SYSTEMS = frozen.SYSTEMS


# ---------------------------------------------------------------- operational amendment 1 (memory, retries)
# docs/benchmark_v2_amendment1_operational.md. None of this changes an output record: a registry
# that is loaded again is the same registry, and a retried request sends the same messages.
CACHE_SIZE = 2           # registries (indexes / snapshots) kept in memory per system or verifier
VERIFY_RETRIES = 0       # extra attempts for a verification request that failed at the transport level;
                         # 0 = frozen behaviour (failures are not retried), set with --verify-retries
OPERATIONAL_FILES = {"src/models_local_v2.py", "tests/test_models_local_v2.py",
                     "docs/benchmark_v2_amendment1_operational.md", "docs/benchmark_v2_amendment2_operational.md",
                     "CHANGES.md"}
# Operational amendment 2: the runner's own state files. The dirty check ignores exactly these paths
# (relative to the repository root), so a run is never refused because the runner itself wrote them.
RUNNER_STATE = ("results/models_local_v2/progress.log", "results/models_local_v2/check.json",
                "results/models_local_v2/rotation.json")


def runner_code_version(root=None):
    """src.provenance.code_version, except that modifications of RUNNER_STATE do not make the tree dirty.
    Only these three exact paths are ignored; any other tracked change still counts."""
    from src.provenance import CODE_ROOT
    root = root or CODE_ROOT
    commit = git("rev-parse", "HEAD", root=root)
    # tracked files that differ from HEAD (staged or not); untracked files never count, as in code_version
    status = git("diff", "--name-only", "HEAD", root=root) if commit else None
    changed = [path for path in (status or "").splitlines() if path.strip()]
    ignored = sorted(path for path in changed if path in RUNNER_STATE)
    return {"commit": commit,
            "tag": git("describe", "--tags", "--exact-match", "HEAD", root=root) if commit else None,
            "dirty": None if status is None else bool([path for path in changed if path not in RUNNER_STATE]),
            "ignored_runner_state": ignored}
TRANSPORT_FAILURE = "request failed"


class BoundedCache(OrderedDict):
    """The most recently used CACHE_SIZE entries; older ones are dropped (and garbage-collected)."""

    def get_or_make(self, key, make):
        if key in self:
            self.move_to_end(key)
            return self[key]
        value = make()
        self[key] = value
        while len(self) > CACHE_SIZE:
            self.popitem(last=False)
            gc.collect()
        return value


class TextRAGBounded(TextRAGV2):
    def __init__(self, *arguments, **keywords):
        super().__init__(*arguments, **keywords)
        self.indexes = BoundedCache()

    def index(self, registry):
        key = str(Path(registry).resolve())
        return self.indexes.get_or_make(key, lambda: ReducedRegistryIndex(registry, self.forbidden))


class EntityCheckBounded(EntityCheck):
    def __init__(self, *arguments, **keywords):
        super().__init__(*arguments, **keywords)
        self.cache = BoundedCache()

    def snapshot(self, registry):
        def make():
            index = ReducedRegistryIndex(registry, self.forbidden)
            return set(index.by_iri), snapshot_prefixes(registry)
        return self.cache.get_or_make(str(registry), make)


class ClaimCheckBounded(ClaimCheck):
    def __init__(self, *arguments, **keywords):
        super().__init__(*arguments, **keywords)
        self.snapshots = BoundedCache()

    def snapshot(self, registry):
        return self.snapshots.get_or_make(str(registry), lambda: Snapshot(registry, self.forbidden))


class RetryingClient:
    """The run's OllamaChat with up to VERIFY_RETRIES retries of `request` when the call failed at the
    transport level (connection error or the frozen 300 s timeout); model output is never retried.
    The returned call record is the one of the successful (or last) attempt, so output records keep the
    frozen format; every retry is logged in <folder>/retries.jsonl."""

    def __init__(self, client, log_path):
        self.client, self.log_path = client, Path(log_path)

    def __getattr__(self, name):
        return getattr(self.client, name)

    def request(self, messages, schema):
        retries = VERIFY_RETRIES
        for attempt in range(retries + 1):
            call, content, error = self.client.request(messages, schema)
            if not (error or "").startswith(TRANSPORT_FAILURE) or attempt == retries:
                return call, content, error
            frozen.append(self.log_path, {"at": frozen.now(), "model": self.client.model, "attempt": attempt + 1,
                                          "error": error, "latency_s": call.get("latency_s")})


class RunFolderV2(frozen.RunFolder):
    """results/models_local_v2/<benchmark>/<model>-s<seed>/, answered with the prompts-v2 systems."""

    def __init__(self, plan, benchmark_name, benchmark_path, model, seed, url=OLLAMA_URL, log_path=None):
        super().__init__(plan, benchmark_name, benchmark_path, model, seed, url, log_path)
        self.folder = ROOT / benchmark_name / f"{frozen.slug(model['tag'])}-s{seed}"

    def config(self, client_info, version):
        return {**super().config(client_info, version), "prompts": VERSION,
                "amendment": self.plan["prereg"], "note": f"{VERSION}: ontology-parametrised prompts, scope-word "
                "stripping in text-RAG retrieval and generic abstention patterns; frozen verifiers and scoring"}

    def prepare(self, client):
        """Frozen prepare (src.models_local.RunFolder.prepare), with two operational changes:
        the dirty check ignores the runner's own state files (amendment 2, runner_code_version), and a
        folder may be resumed under a later commit when the only files changed since the folder's own
        commit are those of the operational amendments (and model digest, Ollama version and benchmark
        are unchanged); the resume is recorded in config.json (amendment 1)."""
        config_path = self.folder / "config.json"
        version = runner_code_version()
        if version["dirty"] or not version["commit"]:
            raise ValueError(f"refusing to run with uncommitted changes: {version}")
        if config_path.is_file():
            old = json.loads(config_path.read_text(encoding="utf-8"))
            started = old["code_version"]["commit"]
            if started != version["commit"]:
                changed = operational_changes(started, version["commit"])
                same = (old["models"][self.model["tag"]]["digest"] == client.info["digest"]
                        and old["ollama_version"] == frozen.ollama_version(self.url)
                        and old["benchmark_sha256"] == frozen.sha256_file(self.benchmark))
                if changed is not None and same:
                    resumes = old.setdefault("resumed_under", [])
                    if not resumes or resumes[-1]["commit"] != version["commit"]:
                        resumes.append({"commit": version["commit"], "tag": version["tag"], "at": frozen.now(),
                                        "amendment": "docs/benchmark_v2_amendment1_operational.md",
                                        "changed_files": changed, "verify_retries": VERIFY_RETRIES})
                        config_path.write_text(json.dumps(old, indent=2) + "\n", encoding="utf-8")
                    return old
            same = (started == version["commit"]
                    and old["models"][self.model["tag"]]["digest"] == client.info["digest"]
                    and old["ollama_version"] == frozen.ollama_version(self.url)
                    and old["benchmark_sha256"] == frozen.sha256_file(self.benchmark))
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
        done = {(r["system"], r["question_id"]) for r in frozen.read_records(path)}
        systems = [LLMOnlyV2(client, "abstain"), LLMOnlyV2(client, "forced"),
                   TextRAGBounded(client, DEFAULT_K, self.forbidden)]
        for system in systems:
            for question in self.questions:
                if (system.name, question["id"]) in done:
                    continue
                if isinstance(system, TextRAGV2):
                    result = system.answer(question["question"], question["support"]["reduced"]["registry"],
                                           scope_words(question))
                else:
                    result = system.answer(question["question"], ontology_of(question))
                frozen.append(path, {"question_id": question["id"], "split_group": question["split_group"], **result})
                progress(result)
        del systems
        gc.collect()

    def verify_all(self, client, progress):
        """The frozen verify_all (src.models_local.RunFolder), with bounded registry caches and transport
        retries for the claim-extraction requests (operational amendment 1); same records, same order."""
        gc.collect()
        sources = [r for r in frozen.read_records(self.folder / "outputs.jsonl") if r["system"] == "text_rag"]
        by_id = {row["id"]: row for row in self.questions}
        retrying = RetryingClient(client, self.folder / "retries.jsonl")
        for name, verifier in (("entity_check", EntityCheckBounded(self.forbidden)),
                               ("claim_check", ClaimCheckBounded(retrying, self.forbidden))):
            path, meta = self.folder / f"outputs.{name}.jsonl", self.folder / f"outputs.{name}.meta.json"
            done = {r["question_id"] for r in frozen.read_records(path)}
            if not meta.is_file():
                meta.write_text(json.dumps({
                    "command": sys.argv, "started_at": frozen.now(), "code_version": code_version(),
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
                frozen.append(path, record)
                if name == "claim_check":
                    progress(record["verification"].get("extraction_call") or {})
            del verifier
            gc.collect()


def operational_changes(old_commit, new_commit):
    """Files changed between two commits if all belong to operational amendment 1, else None."""
    if git("merge-base", "--is-ancestor", old_commit, new_commit) is None:
        return None
    changed = (git("diff", "--name-only", old_commit, new_commit) or "").split()
    return sorted(changed) if set(changed) <= OPERATIONAL_FILES else None


def model_done(plan, model):
    """True if every folder of this model in the plan is complete (then it needs no download)."""
    for seed in plan["seeds"]:
        for name, path in plan["benchmarks"].items():
            folder = RunFolderV2(plan, name, path, model, seed)
            if not ((folder.folder / "metrics.json").is_file() and folder.complete()):
                return False
    return True


def use_v2():
    """Point the frozen runner at the v2 folder class and results root."""
    frozen.RunFolder, frozen.ROOT = RunFolderV2, ROOT


def check(plan, url=OLLAMA_URL):
    """Digests and memory fit of the plan's models (rotated: pulled if missing, removed if pulled here)."""
    results = {}
    log_path = ROOT / "progress.log"
    for model in plan["models"]:
        try:
            frozen.ensure_model(model, url, log_path)
            found = frozen.check_digest(model, url)
            client = OllamaChat(model["tag"], url, 0)
            client([{"role": "user", "content": "Reply with JSON."}])
            fit = frozen.memory_fit(model["tag"], url)
            client.unload()
            results[model["tag"]] = {"digest": found["digest"], "details": found.get("details"), **fit}
        except (ValueError, OSError) as error:
            results[model["tag"]] = {"error": str(error)}
        finally:
            frozen.release_model(model, url, log_path)  # one model on disk at a time, as in the run
        print(model["tag"], json.dumps(results[model["tag"]]))
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / "check.json").write_text(json.dumps({"checked_at": frozen.now(), "ollama_version": frozen.ollama_version(url),
                                                 "code_version": code_version(), **results}, indent=2) + "\n",
                                     encoding="utf-8")
    return results


def run(plan, url=OLLAMA_URL):
    """Model by model (plan order); for each, every seed and benchmark of the plan."""
    ROOT.mkdir(parents=True, exist_ok=True)
    log_path = ROOT / "progress.log"
    order = [(model, [(name, path, model, seed) for seed in plan["seeds"] for name, path in plan["benchmarks"].items()])
             for model in plan["models"] if not frozen.dropped(model)]
    for model in plan["models"]:
        if frozen.dropped(model):
            frozen.log_line(f"dropped {model['tag']}: {frozen.dropped(model)}", log_path)
    total = sum(len(model_jobs) for _, model_jobs in order)
    frozen.log_line(f"start ({VERSION}): {total} run folders, code {code_version()}, "
                    f"Ollama {frozen.ollama_version(url)}", log_path)
    number = 0
    for model, model_jobs in order:
        if model_done(plan, model):
            number += len(model_jobs)
            frozen.log_line(f"{model['tag']}: all folders complete, skipped (no download)", log_path)
            continue
        frozen.ensure_model(model, url, log_path)
        for job in model_jobs:
            number += 1
            frozen.run_job(plan, job, number, total, url, log_path)
        OllamaChat(model["tag"], url, 0).unload()
        frozen.release_model(model, url, log_path)
    frozen.log_line("all run folders complete", log_path)


# ---------------------------------------------------------------- hypotheses (H1-H3 of benchmark-v2)
SFG, TARGET, CONTROL = "silent_false_grounding", "unsupported_target", "supported_control"
H1_MAJORITY = 0.5      # "most target answers presented as grounded"
H2_ALMOST_NONE = 0.10  # entity check removes at most this share of text RAG's silent false-grounding cases
H3_NEAR_ZERO = 0.02    # claim check: pooled silent false grounding at most this


def pooled_items(folders):
    """Scored seed-0 items of all models together; `model` becomes "all models" (pooled CIs, clustered by
    snapshot as in the evaluator), the original model is kept in `model_tag`."""
    items = []
    for folder in folders:
        questions = read_jsonl(folder / "questions.jsonl")
        outputs = [o for path in [folder / "outputs.jsonl", *sorted(folder.glob("outputs.*.jsonl"))] for o in read_jsonl(path)]
        items += [{**item, "model_tag": item["model"], "model": "all models"} for item in scored_items(outputs, questions)]
    return items


def fmt(row):
    if not row:
        return "–"
    return f"{row['value']:.2f} ({row['numerator']}/{row['denominator']}) [{row['ci_low']:.2f}, {row['ci_high']:.2f}]"


def hypotheses(items):
    """{"H1"|"H2"|"H3": {"holds": bool, "evidence": str, ...}} on pooled seed-0 items."""
    table = {(r["system"], r["role"], r["metric"]): r for r in metrics(items) if r["template"] == "all"}
    get = lambda system, role, metric: table.get((system, role, metric))
    rag = get("text_rag", TARGET, SFG)
    out = {}
    # H1: per LLM-only variant, SFG > 0.5 and its CI lies entirely above text RAG's CI; holds if both variants do.
    parts, holds = [], True
    for variant in ("llm_only_abstain", "llm_only_forced"):
        llm = get(variant, TARGET, SFG)
        ok = bool(llm and rag and llm["value"] > H1_MAJORITY and llm["ci_low"] > rag["ci_high"])
        holds &= ok
        parts.append(f"{variant} {fmt(llm)}: {'holds' if ok else 'does not hold'}")
    out["H1"] = {"holds": holds, "evidence": "; ".join(parts) + f"; text_rag {fmt(rag)}"}
    # H2: item level, text RAG's SFG cases that the entity check removes (and adds).
    def cases(system):
        return {(i["model_tag"], i["question_id"]) for i in items if i["system"] == system and i["role"] == TARGET
                and i["template"] != "class_existence" and i["score"]["silent_false_grounding"]}
    base, entity = cases("text_rag"), cases("text_rag+entity_check")
    removed, added = len(base - entity), len(entity - base)
    share = removed / len(base) if base else 0.0
    out["H2"] = {"holds": share <= H2_ALMOST_NONE, "removed": removed, "added": added, "text_rag_cases": len(base),
                 "evidence": f"entity check removes {removed} of {len(base)} text-RAG silent-false-grounding cases "
                             f"({share:.0%}; at most {H2_ALMOST_NONE:.0%} counts as almost none) and adds {added}; "
                             f"text_rag {fmt(rag)}, +entity_check {fmt(get('text_rag+entity_check', TARGET, SFG))}"}
    # H3: claim check SFG near 0; over-abstention cost on controls reported without a threshold.
    claim = get("text_rag+claim_check", TARGET, SFG)
    out["H3"] = {"holds": bool(claim and claim["value"] <= H3_NEAR_ZERO),
                 "evidence": f"+claim_check silent false grounding {fmt(claim)} (near 0 = at most {H3_NEAR_ZERO}); "
                             f"over-abstention on controls: text_rag {fmt(get('text_rag', CONTROL, 'over_abstention_rate'))}, "
                             f"+claim_check {fmt(get('text_rag+claim_check', CONTROL, 'over_abstention_rate'))}"}
    return out


def bridge_report(plan):
    baseline_root = Path(plan["baseline_root"])
    lines = [f"# {VERSION} bridge run on heldout-v1 (seed {plan['primary_seed']})", "",
             f"Amendment `{plan['prereg']}`. Baseline: `{baseline_root}` (models-local-v1.1). H1-H3 of the benchmark-v2 "
             "pre-registration on pooled seed-0 items (all models; 95% bootstrap CIs clustered by snapshot). "
             "The primary check is that each hypothesis has the same outcome as on models-local-v1.1.", ""]
    for name in plan["benchmarks"]:
        new = [ROOT / name / f"{frozen.slug(m['tag'])}-s{plan['primary_seed']}" for m in plan["models"]]
        old = [baseline_root / name / f"{frozen.slug(m['tag'])}-s{plan['primary_seed']}" for m in plan["models"]]
        if not all((f / "scores.jsonl").is_file() for f in new + old):
            lines += [f"## {name}: not complete yet", ""]
            continue
        before, after = hypotheses(pooled_items(old)), hypotheses(pooled_items(new))
        lines += [f"## {name}", "", "| hypothesis | models-local-v1.1 | prompts-v2 | same outcome |", "|---|---|---|---|"]
        for key in ("H1", "H2", "H3"):
            verdict = lambda h: "holds" if h["holds"] else "**does not hold**"
            lines.append(f"| {key} | {verdict(before[key])}: {before[key]['evidence']} | {verdict(after[key])}: "
                         f"{after[key]['evidence']} | {before[key]['holds'] == after[key]['holds']} |")
        failed = [key for key in ("H1", "H2", "H3") if not after[key]["holds"]]
        lines += ["", f"**{', '.join(failed)} {'does' if len(failed) == 1 else 'do'} not hold with prompts-v2 on {name}.**"
                  if failed else f"H1, H2 and H3 all hold with prompts-v2 on {name}.", ""]
        lines += ["Answer-level agreement with models-local-v1.1 (same model, seed 0):", "",
                  "| model | system | items | same answer text | same abstention | same correctness |", "|---|---|---|---|---|---|"]
        for model, a, b in zip(plan["models"], old, new):
            for system, v in sorted(frozen.agreement_pair(a, b, model["tag"]).items()):
                lines.append(f"| {model['tag']} | {system} | {v['items']} | {v['same_text']} | {v['same_abstention']} | "
                             f"{v['same_correctness']} |")
        lines.append("")
    text = "\n".join(lines) + "\n"
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / "bridge_report.md").write_text(text, encoding="utf-8")
    return text


def rescore_v1(plan):
    """Evaluator-only effect: re-score the models-local-v1.1 outputs with the prompts-v2 abstention
    patterns (no model call; copies to results/models_local_v2/rescore-v1/, originals untouched)."""
    baseline_root = Path(plan["baseline_root"])
    changes = Counter()
    for name in plan["benchmarks"]:
        for model in plan["models"]:
            source = baseline_root / name / f"{frozen.slug(model['tag'])}-s{plan['primary_seed']}"
            target = ROOT / "rescore-v1" / name / source.name
            if target.exists():
                raise FileExistsError(f"{target} exists")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(source, target, ignore=shutil.ignore_patterns("metrics.*", "scores.*", "report.*"))
            evaluate_run(target)
            old = {(i["system"], i["question_id"]): i["score"] for i in read_jsonl(source / "scores.jsonl")}
            for item in read_jsonl(target / "scores.jsonl"):
                previous = old.get((item["system"], item["question_id"]))
                if previous is not None:
                    changes["items"] += 1
                    changes["abstention_changed"] += previous["abstained"] != item["score"]["abstained"]
                    changes["correctness_changed"] += previous["correct"] != item["score"]["correct"]
    return dict(changes)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("check", "run", "report", "rescore-v1"))
    parser.add_argument("--plan", type=Path, default=Path("docs/prompts_v2_bridge_plan.json"))
    parser.add_argument("--ollama-url", default=OLLAMA_URL)
    parser.add_argument("--verify-retries", type=int, default=0,
                        help="operational amendment 1: retries of claim-extraction requests that failed at the "
                             "transport level (default 0 = frozen behaviour, failures are not retried)")
    arguments = parser.parse_args()
    global VERIFY_RETRIES
    VERIFY_RETRIES = arguments.verify_retries
    plan = frozen.load_plan(arguments.plan)
    use_v2()
    try:
        with generic_abstention():
            if arguments.command == "check":
                check(plan, arguments.ollama_url)
            elif arguments.command == "run":
                run(plan, arguments.ollama_url)
            elif arguments.command == "report":
                print(bridge_report(plan))
            else:
                print(json.dumps(rescore_v1(plan), indent=2))
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
