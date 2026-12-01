"""Post-hoc analysis of benchmark v2 held-out without the sample-review exclusions.

Usage (from the repository root; no model call):

    .venv/bin/python scripts/report_v2_exclusions.py

Runs the unchanged report code (src.report_v2.build) with the two annotators' sample decisions,
so that every item rejected by either annotator is excluded, and writes everything into
results/report_v2_exclusions/ instead of results/report_v2/ (which src.report_v2 would
overwrite):

    results/report_v2_exclusions/report.md, summary.json, graded/   five local models, pooled
    results/report_v2_exclusions/gpt51/report.md, summary.json, graded/   GPT-5.1 alone

The GPT-5.1 part mirrors src.models_api_v2.report (which takes no annotator files and writes
into results/report_gpt51/); its one-model report plan is written into the output folder, so
no existing file is touched. results/report_v2_exclusions/comparison.md compares the main
quantities with and without the exclusions.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import models_api_v2, report_v2  # noqa: E402  (tagged code, unchanged)

OUT = Path("results/report_v2_exclusions")
ANNOTATORS = (Path("results/benchmark_v2/review-sample.annotator1.csv"),
              Path("results/benchmark_v2/review-sample.annotator2.csv"))
BASELINES = {"local": Path("results/report_v2/summary.json"), "gpt51": Path("results/report_gpt51/summary.json")}


def run_local():
    report_v2.OUT = OUT
    report_v2.build(*ANNOTATORS)


def run_gpt51():
    plan = json.loads(models_api_v2.PLAN.read_text(encoding="utf-8"))
    model_string, _ = models_api_v2.checked(plan)
    out = OUT / "gpt51"
    out.mkdir(parents=True, exist_ok=True)
    report_plan = out / "report_plan.json"
    report_plan.write_text(json.dumps({"models": [{"tag": model_string}], "primary_seed": plan["primary_seed"]}) + "\n")
    report_v2.PLAN, report_v2.RUNS, report_v2.OUT = report_plan, models_api_v2.ROOT, out
    text = report_v2.build(*ANNOTATORS).replace("All five models pooled unless stated.",
                                                f"Single model: {model_string} (analysed separately, not pooled).")
    (out / "report.md").write_text(text + "\n", encoding="utf-8")


def verdicts(summary):
    """{(wording, subset, hypothesis): holds} for H1–H3 and {(wording, reading, subset): verdict} for H4."""
    out = {}
    for wording, w in summary["wordings"].items():
        for subset, hs in w["h1_h3"].items():
            for h, v in hs.items():
                out[(wording, subset, h)] = v["holds"]
        for key, value in flatten(w["h4"], (wording, "H4")):
            if key[-1] in ("verdict", "holds"):
                out[key] = value
    return out


def flatten(obj, prefix):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from flatten(v, prefix + (str(k),))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from flatten(v, prefix + (str(i),))
    else:
        yield prefix, obj


def compare(name, before_path, after_path):
    before = json.loads(before_path.read_text(encoding="utf-8"))
    after = json.loads(after_path.read_text(encoding="utf-8"))
    lines = [f"## {name}", "", f"Before: `{before_path}`. After: `{after_path}`.", ""]
    vb, va = verdicts(before), verdicts(after)
    changed = [k for k in sorted(set(vb) | set(va)) if vb.get(k) != va.get(k)]
    lines += [f"Verdicts compared: {len(set(vb) | set(va))}; changed: {len(changed)}."]
    lines += [f"- {' / '.join(k)}: {vb.get(k)} → {va.get(k)}" for k in changed]
    fb = dict(flatten(before["wordings"], ()))
    fa = dict(flatten(after["wordings"], ()))
    diffs = [k for k in sorted(set(fb) | set(fa)) if fb.get(k) != fa.get(k)]
    lines += ["", f"Values that differ (all fields of the per-wording summary): {len(diffs)}.", "",
              "| field | before | after |", "|---|---|---|"]
    lines += [f"| {' / '.join(k)} | {fb.get(k)} | {fa.get(k)} |" for k in diffs]
    return lines + [""]


def main():
    run_local()
    run_gpt51()
    lines = ["# Benchmark v2 held-out: with and without the sample-review exclusions", "",
             "Exclusions: items rejected by either annotator (results/benchmark_v2/review-sample.agreement.txt).", ""]
    lines += compare("Five local models (pooled)", BASELINES["local"], OUT / "summary.json")
    lines += compare("GPT-5.1", BASELINES["gpt51"], OUT / "gpt51" / "summary.json")
    (OUT / "comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
