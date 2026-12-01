"""Post hoc recomputation (not used in the paper, which reports frozen scoring): control accuracy with every direct superclass and label accepted, in memory, into a scratch folder. Usage: python scripts/recompute_control_accuracy.py <scratch_dir> <out.json of check_superclass_scoring.py>"""
import json, os, sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import evaluate, report_v2, models_api_v2, models_local
from src.evaluate import read_jsonl, metrics

scratch = Path(sys.argv[1]); parents = json.load(open(sys.argv[2]))
extra = {}
for r in parents:
    extra[r["id"]] = sorted({l for p in r["parents"] for l in p["labels"]})
original = evaluate.expected_texts
def patched(q):
    texts = original(q)
    if q["template"] == "direct_superclass" and texts:
        texts = texts + [l for l in extra.get(q["id"], []) if l not in texts]
    return texts
evaluate.expected_texts = patched

def cached_graded(committed_root):
    def graded(folder, wording):
        return read_jsonl(committed_root / "graded" / f"v2-heldout-{wording}" / folder.name / "graded.jsonl")
    return graded

def pooled_control_accuracy(plan_path, runs):
    report_v2.PLAN, report_v2.RUNS = plan_path, runs
    plan = json.loads(plan_path.read_text())
    out = {}
    for wording in ("template", "natural"):
        from src.prompts_v2 import generic_abstention
        with generic_abstention():
            items = report_v2.pooled_items(report_v2.folders(plan, wording))
        t = {(r["system"], r["role"], r["metric"]): r for r in metrics(items) if r["template"] == "all"}
        out[wording] = {s: t.get((s, report_v2.CONTROL, "accuracy")) for s in report_v2.VERIFIED}
    return out

result = {}
# local
report_v2.OUT = scratch / "local"; report_v2.graded_labels = cached_graded(Path("results/report_v2"))
report_v2.build()
result["local_pooled_after"] = pooled_control_accuracy(Path("docs/benchmark_v2_heldout_plan.json"), Path("results/models_local_v2"))
# GPT-5.1
plan = json.loads(models_api_v2.PLAN.read_text()); model_string, _ = models_api_v2.checked(plan)
(scratch / "gpt51").mkdir(parents=True, exist_ok=True)
rp = scratch / "gpt51" / "report_plan.json"
rp.write_text(json.dumps({"models": [{"tag": model_string}], "primary_seed": plan["primary_seed"]}) + "\n")
report_v2.PLAN, report_v2.RUNS, report_v2.OUT = rp, models_api_v2.ROOT, scratch / "gpt51"
report_v2.graded_labels = cached_graded(Path("results/report_gpt51"))
report_v2.build()
result["gpt51_pooled_after"] = pooled_control_accuracy(rp, models_api_v2.ROOT)
# baseline pooled control accuracy with the frozen matcher
evaluate.expected_texts = original
result["local_pooled_before"] = pooled_control_accuracy(Path("docs/benchmark_v2_heldout_plan.json"), Path("results/models_local_v2"))
result["gpt51_pooled_before"] = pooled_control_accuracy(rp, models_api_v2.ROOT)
json.dump(result, open(scratch / "pooled_control_accuracy.json", "w"), indent=1, default=str)
print("done")
