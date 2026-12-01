"""Large-scale offline evaluation of ANALOGICAL superclass prediction (offline-eval-v1).

Pre-registered in docs/offline_eval_prereg.md. No LLM is involved. For each
evaluation root, the root's subtree is deleted (src.ablate, --fast), a reduced
registry is built from the reduced snapshot only, and provenance-v1 predicts
the root's superclass from its lexical neighbours (src.verify.provenance.offline,
unchanged; k = 3, threshold = 0). Predictions are scored against the ORIGINAL
ontology: exact direct superclass, and "the predicted class is an ancestor"
(transitive asserted rdfs:subClassOf in the original registry).

Baselines on the same roots, computed on the same reduced registry:
  (a) lobe_majority  the most frequent direct parent among classes of the root's lobe;
  (b) nearest_k1     the parent of the single lexically nearest class (offline with k = 1);
  (c) random_parent  a random class of the root's lobe that has children (seeded per root).

Commands:
    python -m src.offline_eval select ...   # writes the evaluation set (no predictions)
    python -m src.offline_eval run --set docs/offline_eval_set.json --workers 6

Per-root snapshots, registries and closures live in temporary folders that are
deleted after the root is scored. Paths containing "heldout" are refused.
"""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import tempfile

import owlrl
import rdflib

from profile_ontologies import production_files
from src.ablate import class_subtree, export_ablation
from src.evaluate import read_jsonl, registry_records
from src.ontology import load_ontology, owner
from src.provenance import code_version
from src.registry import export_registry
from src.verify.provenance import DEFAULT_K, DEFAULT_THRESHOLD, VOCABULARY, offline, refuse_heldout


FROZEN = {"k": 3, "threshold": 0.0}
MAX_SUBTREE = 10
BOOTSTRAP = 10000
MIN_BIN = 30
FAILURE_SAMPLE = 10
SEED = 0
MAX_ERROR_RATE = 0.05


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def versions():
    return {"rdflib": rdflib.__version__, "owlrl": getattr(owlrl, "__version__", "unknown"),
            "python": sys.version.split()[0]}


def named_parents(record):
    return [parent for parent in record.get("parents", []) if not parent.startswith(VOCABULARY)]


def ancestors_in(records, start):
    """Transitive asserted named superclasses of `start` in a registry (excluding itself)."""
    found, pending = set(), list(named_parents(records.get(start, {})))
    while pending:
        current = pending.pop()
        if current in found:
            continue
        found.add(current)
        pending.extend(named_parents(records.get(current, {})))
    return found


# ---------------------------------------------------------------- selection
def input_files(source):
    """SAREF: the Turtle files of the folder. FIBO: the LOAN production files, i.e. files reachable
    from AboutFIBOProd.rdf via owl:imports that lie in the LOAN domain folder."""
    if source["ontology"] == "SAREF":
        return sorted(str(path) for path in Path(source["root"]).glob("*.ttl"))
    files = production_files(source["root"], "AboutFIBOProd.rdf")
    domain = f"{Path(source['root']).name}/{source['domain']}/"
    return sorted(path for path in files if f"/{source['domain']}/" in path.replace("\\", "/") or domain in path)


def select(sources, excluded, log=print):
    """Evaluation roots: candidates with subtree <= 10, no pilot/held-out class in the subtree, and a
    named direct superclass in the original registry."""
    roots, dropped = [], []
    for source in sources:
        files = input_files(source)
        loaded = load_ontology(files, source["ontology"])
        records = registry_records(source["original_registry"])
        with open(source["candidates"], newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        if source.get("lobe"):
            rows = [row for row in rows if row["lobe"] == source["lobe"]]
        for row in rows:
            root = row["root"]
            reason = None
            if int(row["subtree_size"]) > MAX_SUBTREE:
                reason = "subtree larger than 10"
            else:
                subtree = {str(item) for item in class_subtree(loaded.graph, root, source["ontology"])}
                if subtree & excluded:
                    reason = "subtree contains a pilot or held-out class"
                elif not named_parents(records.get(root, {})):
                    reason = "no named direct superclass in the original registry"
            entry = {"ontology": source["ontology"], "lobe": row["lobe"], "root": root, "label": row["label"],
                     "subtree_size": int(row["subtree_size"])}
            (dropped if reason else roots).append({**entry, "reason": reason} if reason else entry)
        log(f"{source['name']}: {len(rows)} candidates, {sum(r['ontology'] == source['ontology'] for r in roots)} kept")
    return roots, dropped


# ---------------------------------------------------------------- per-root work
_LOADED = {}


def loaded_for(source):
    key = source["name"]
    if key not in _LOADED:
        _LOADED[key] = load_ontology(input_files(source), source["ontology"])
    return _LOADED[key]


def lobe_majority(records, lobe, ontology):
    counts = Counter(parent for iri, record in records.items()
                     if "class" in record["kinds"] and owner(iri, ontology) == lobe
                     for parent in named_parents(record))
    return sorted(counts, key=lambda parent: (-counts[parent], parent))[0] if counts else None


def random_parent(records, lobe, ontology, root):
    has_children = {parent for record in records.values() if "class" in record["kinds"]
                    for parent in named_parents(record)}
    pool = sorted(iri for iri in has_children if iri in records and owner(iri, ontology) == lobe)
    if not pool:
        return None
    seed = int(hashlib.sha256(f"{SEED}|{root}".encode()).hexdigest()[:16], 16)
    return random.Random(seed).choice(pool)


def evaluate_root(item, source):
    """Ablate, build the reduced registry, predict with provenance-v1, score against the original."""
    loaded = loaded_for(source)
    with tempfile.TemporaryDirectory(prefix="offline-eval-") as directory:
        work = Path(directory)
        snapshot = work / "reduced.ttl"
        audit = export_ablation(loaded, item["root"], snapshot, fast=True)
        reduced = work / "registry"
        export_registry(load_ontology([snapshot], source["ontology"]), reduced, fast=True)
        row = {"id": item["root"], "role": "unsupported_target", "template": "direct_superclass",
               "entity_iris": [item["root"]], "entity_label": item["label"] or item["root"].rsplit("/", 1)[-1],
               "split_group": item["root"], "support": {"reduced": {"registry": str(reduced)},
                                                       "original": {"registry": source["original_registry"]}}}
        benchmark = work / "benchmark.jsonl"
        benchmark.write_text(json.dumps(row) + "\n", encoding="utf-8")
        cache = work / "closures"
        [analogical] = offline(benchmark, FROZEN["k"], cache_dir=cache)
        [nearest] = offline(benchmark, 1, cache_dir=cache)
        reduced_records = registry_records(reduced)
        original = registry_records(source["original_registry"])
        gold = named_parents(original[item["root"]])
        ancestors = ancestors_in(original, item["root"])
        if analogical["prediction"] and (analogical["prediction"] in ancestors) != analogical["correct_ancestor"]:
            raise AssertionError(f"ancestor scoring disagrees with provenance-v1 for {item['root']}")

        def scored(prediction):
            return {"prediction": prediction, "correct_direct": prediction in gold if prediction else False,
                    "correct_ancestor": prediction in ancestors if prediction else False}
        lobe = item["lobe"]
        predicted = analogical["prediction"] if analogical["confidence"] > FROZEN["threshold"] else None
        return {
            **item,
            "gold_direct": gold,
            "removed_classes": audit["removed_class_count"],
            "collateral_subjects": audit["collateral"]["subject_count"],
            "analogical": {**scored(predicted), "confidence": analogical["confidence"],
                           "neighbours": [{key: n[key] for key in ("iri", "label", "bm25", "shared_head")}
                                          for n in analogical["neighbours"]],
                           "supporting": analogical["supporting"]},
            "baselines": {
                "lobe_majority": scored(lobe_majority(reduced_records, lobe, source["ontology"])),
                "nearest_k1": {**scored(nearest["prediction"]),
                               "neighbour": nearest["neighbours"][0]["iri"] if nearest["neighbours"] else None},
                "random_parent": scored(random_parent(reduced_records, lobe, source["ontology"], item["root"])),
            },
        }


def _worker(job):
    item, source = job
    try:
        return evaluate_root(item, source)
    except Exception as error:  # recorded, never silently dropped
        return {**item, "error": f"{type(error).__name__}: {error}"}


# ---------------------------------------------------------------- statistics
def precision(rows, method, measure="correct_direct"):
    made = [row for row in rows if result(row, method)["prediction"]]
    return (sum(result(row, method)[measure] for row in made) / len(made)) if made else None, len(made)


def result(row, method):
    return row["analogical"] if method == "analogical" else row["baselines"][method]


def paired_bootstrap(rows, method_a, method_b, measure="correct_direct", samples=BOOTSTRAP, seed=SEED):
    """95% percentile CI of precision(a) - precision(b), resampling roots with replacement."""
    generator = random.Random(seed)
    differences = []
    for _ in range(samples):
        drawn = [rows[generator.randrange(len(rows))] for _ in rows]
        pa, _ = precision(drawn, method_a, measure)
        pb, _ = precision(drawn, method_b, measure)
        if pa is not None and pb is not None:
            differences.append(pa - pb)
    differences.sort()
    point = precision(rows, method_a, measure)[0] - precision(rows, method_b, measure)[0]
    return {"difference": point, "ci_low": differences[int(0.025 * (len(differences) - 1))],
            "ci_high": differences[int(0.975 * (len(differences) - 1))], "samples": len(differences)}


def confidence_bins(rows, measure="correct_direct", minimum=MIN_BIN):
    """One bin per confidence level; the smallest bin is merged into its smaller adjacent bin
    (ties: the higher-confidence neighbour) until every bin has n >= minimum."""
    made = [row for row in rows if row["analogical"]["prediction"]]
    levels = sorted({round(row["analogical"]["confidence"], 6) for row in made})
    groups = [[row for row in made if round(row["analogical"]["confidence"], 6) == level] for level in levels]
    while len(groups) > 1 and min(len(group) for group in groups) < minimum:
        smallest = min(range(len(groups)), key=lambda index: (len(groups[index]), index))
        neighbours = [index for index in (smallest - 1, smallest + 1) if 0 <= index < len(groups)]
        target = min(neighbours, key=lambda index: (len(groups[index]), -index))
        low, high = sorted((smallest, target))
        groups[low:high + 1] = [groups[low] + groups[high]]
    out = []
    for group in groups:
        confidences = [row["analogical"]["confidence"] for row in group]
        out.append({"min_confidence": min(confidences), "max_confidence": max(confidences), "n": len(group),
                    "mean_confidence": sum(confidences) / len(group),
                    "precision": sum(row["analogical"][measure] for row in group) / len(group)})
    return out


def criteria(rows):
    tests = {name: paired_bootstrap(rows, "analogical", name) for name in ("lobe_majority", "nearest_k1")}
    criterion_i = all(test["ci_low"] > 0 for test in tests.values())
    bins = confidence_bins(rows)
    testable = len(bins) >= 2 and all(item["n"] >= MIN_BIN for item in bins)
    criterion_ii = testable and all(a["precision"] <= b["precision"] for a, b in zip(bins, bins[1:]))
    covered = sum(1 for row in rows if row["analogical"]["prediction"])
    return {"i_beats_baselines": {"passed": criterion_i, "tests": tests},
            "ii_monotone_bins": {"passed": criterion_ii, "testable": testable, "bins": bins},
            "iii_coverage": {"covered": covered, "roots": len(rows), "coverage": covered / len(rows) if rows else None},
            "verdict": "positive" if criterion_i and criterion_ii else "negative result"}


# ---------------------------------------------------------------- reporting
METHODS = ("analogical", "lobe_majority", "nearest_k1", "random_parent")
SVG_STYLE = """<style>
  .surface{fill:#fcfcfb}.ink{fill:#0b0b0b}.ink2{fill:#52514e}.grid{stroke:#e4e3df}.axis{stroke:#8c8b86}
  .s1{stroke:#2a78d6;fill:#2a78d6}.ref{stroke:#8c8b86}.ring{stroke:#fcfcfb}
  @media (prefers-color-scheme: dark){.surface{fill:#1a1a19}.ink{fill:#ffffff}.ink2{fill:#c3c2b7}
    .grid{stroke:#34332f}.axis{stroke:#6e6d68}.s1{stroke:#3987e5;fill:#3987e5}.ring{stroke:#1a1a19}}
  text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;font-size:12px}
</style>"""


def reliability_svg(title, bins, n_total, width=560, height=420):
    left, top, right, bottom = 56, 64, 24, 48
    plot_w, plot_h = width - left - right, height - top - bottom
    xy = lambda x, y: (left + plot_w * x, top + plot_h * (1 - y))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
             f'role="img" aria-label="{title}">', SVG_STYLE, f'<rect class="surface" width="{width}" height="{height}"/>',
             f'<text class="ink" x="{left}" y="22" font-weight="600" font-size="14px">{title}</text>',
             f'<text class="ink2" x="{left}" y="40">{n_total} predictions; marker area ∝ n; hover for counts</text>']
    for tick in (0, 0.25, 0.5, 0.75, 1.0):
        x, y = xy(tick, tick)
        parts += [f'<line class="grid" x1="{left}" x2="{left + plot_w}" y1="{y:.1f}" y2="{y:.1f}" stroke-width="1"/>',
                  f'<text class="ink2" x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{tick:.2f}</text>',
                  f'<text class="ink2" x="{x:.1f}" y="{top + plot_h + 18}" text-anchor="middle">{tick:.2f}</text>']
    (x0, y0), (x1, y1) = xy(0, 0), xy(1, 1)
    parts += [f'<line class="axis" x1="{left}" x2="{left + plot_w}" y1="{y0:.1f}" y2="{y0:.1f}" stroke-width="1"/>',
              f'<line class="ref" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke-width="1.5" stroke-dasharray="4 4"/>',
              f'<text class="ink2" x="{x1 - 4:.1f}" y="{y1 + 14:.1f}" text-anchor="end">perfect calibration</text>',
              f'<text class="ink2" x="{left + plot_w / 2}" y="{height - 8}" text-anchor="middle">mean confidence in bin</text>',
              f'<text class="ink2" transform="translate(14 {top + plot_h / 2}) rotate(-90)" text-anchor="middle">'
              f'precision (exact direct superclass)</text>']
    if bins:
        path = " ".join(f'{"M" if i == 0 else "L"}{xy(b["mean_confidence"], b["precision"])[0]:.1f},'
                        f'{xy(b["mean_confidence"], b["precision"])[1]:.1f}' for i, b in enumerate(bins))
        parts.append(f'<path class="s1" d="{path}" style="fill:none" stroke-width="2"/>')
    for item in bins:
        x, y = xy(item["mean_confidence"], item["precision"])
        radius = 4 + 1.2 * math.sqrt(item["n"])
        parts.append(f'<circle class="s1 ring" cx="{x:.1f}" cy="{y:.1f}" r="{radius:.1f}" stroke-width="2">'
                     f'<title>confidence {item["min_confidence"]:.2f}–{item["max_confidence"]:.2f}: n={item["n"]}, '
                     f'precision {item["precision"]:.2f}</title></circle>')
        parts.append(f'<text class="ink" x="{x + radius + 4:.1f}" y="{y + 4:.1f}">n={item["n"]}</text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def fmt(value):
    return "–" if value is None else f"{value:.3f}"


def method_table(rows):
    lines = ["| method | predictions | coverage | exact precision | ancestor precision |", "|---|---|---|---|---|"]
    for method in METHODS:
        exact, made = precision(rows, method, "correct_direct")
        ancestor, _ = precision(rows, method, "correct_ancestor")
        lines.append(f"| {method} | {made}/{len(rows)} | {fmt(made / len(rows) if rows else None)} | "
                     f"{fmt(exact)} | {fmt(ancestor)} |")
    return "\n".join(lines)


def bins_table(bins):
    lines = ["| confidence | n | mean confidence | exact precision |", "|---|---|---|---|"]
    lines += [f"| {b['min_confidence']:.2f}–{b['max_confidence']:.2f} | {b['n']} | {b['mean_confidence']:.3f} | "
              f"{b['precision']:.3f} |" for b in bins]
    return "\n".join(lines)


def report(rows, errors, meta, folder):
    groups = {"pooled": rows}
    for ontology in sorted({row["ontology"] for row in rows}):
        groups[ontology] = [row for row in rows if row["ontology"] == ontology]
    results = {name: criteria(group) for name, group in groups.items() if group}
    lobes = defaultdict(list)
    for row in rows:
        lobes[(row["ontology"], row["lobe"])].append(row)
    total = len(rows) + len(errors)
    valid = total > 0 and len(errors) <= MAX_ERROR_RATE * total
    samples = {}
    for ontology in sorted({row["ontology"] for row in rows}):
        failures = [row for row in rows if row["ontology"] == ontology and row["analogical"]["prediction"]
                    and not row["analogical"]["correct_direct"]]
        samples[ontology] = random.Random(SEED).sample(failures, min(FAILURE_SAMPLE, len(failures)))
    md = [f"# Offline evaluation of ANALOGICAL superclass prediction ({meta['run']})", "",
          f"Pre-registration: `{meta['prereg']}` (sha256 {meta['prereg_sha256']}). Code: {meta['code_version']}. "
          f"Versions: {meta['versions']}. Roots: {len(rows)} scored, {len(errors)} errors.", ""]
    if not valid:
        md += [f"**INVALID RUN: {len(errors)}/{total} roots failed (> {MAX_ERROR_RATE:.0%}); the criteria below are "
               "not interpreted.**", ""]
    for name, outcome in results.items():
        group = groups[name]
        md += [f"## {name}", "", f"**Verdict: {outcome['verdict']}.** "
               f"(i) beats baselines: {outcome['i_beats_baselines']['passed']}; "
               f"(ii) non-decreasing bins: {outcome['ii_monotone_bins']['passed']} "
               f"(testable: {outcome['ii_monotone_bins']['testable']}); "
               f"(iii) coverage {outcome['iii_coverage']['covered']}/{outcome['iii_coverage']['roots']}.", "",
               method_table(group), "", "Paired bootstrap (exact precision, ANALOGICAL minus baseline, "
               f"{BOOTSTRAP} resamples of roots):", ""]
        for baseline, test in outcome["i_beats_baselines"]["tests"].items():
            md.append(f"- vs {baseline}: {test['difference']:+.3f} [{test['ci_low']:+.3f}, {test['ci_high']:+.3f}]")
        md += ["", "Confidence bins (merged until n >= 30):", "", bins_table(outcome["ii_monotone_bins"]["bins"]), "",
               f"Reliability diagram: `reliability-{name}.svg`.", ""]
        (folder / f"reliability-{name}.svg").write_text(
            reliability_svg(f"ANALOGICAL reliability: {name}", outcome["ii_monotone_bins"]["bins"],
                            outcome["iii_coverage"]["covered"]), encoding="utf-8")
    md += ["## Per lobe (descriptive; bins not merged; no criteria)", ""]
    for (ontology, lobe), group in sorted(lobes.items()):
        bins = confidence_bins(group, minimum=0)
        md += [f"### {ontology} / {lobe} ({len(group)} roots)", "", method_table(group), "", bins_table(bins) if bins
               else "No ANALOGICAL predictions.", "", f"Reliability diagram: `reliability-{ontology}-{lobe}.svg`.", ""]
        (folder / f"reliability-{ontology}-{lobe}.svg").write_text(
            reliability_svg(f"ANALOGICAL reliability: {ontology} / {lobe} (bins not merged)", bins,
                            sum(item["n"] for item in bins)), encoding="utf-8")
    tail = lambda iri: (iri or "–").rsplit("/", 1)[-1].rsplit("#", 1)[-1]
    for ontology, sample in samples.items():
        md += ["", f"## {len(sample)} random ANALOGICAL failures in {ontology} (exact superclass wrong; seed {SEED})", "",
               "| root | label | predicted | gold | ancestor? | confidence | neighbours |", "|---|---|---|---|---|---|---|"]
        for row in sample:
            md.append(f"| {tail(row['root'])} | {row['label']} | {tail(row['analogical']['prediction'])} | "
                      f"{', '.join(tail(g) for g in row['gold_direct'])} | {row['analogical']['correct_ancestor']} | "
                      f"{row['analogical']['confidence']:.2f} | {'; '.join(n['label'] for n in row['analogical']['neighbours'])} |")
    if errors:
        md += ["", "## Errors", ""] + [f"- {row['root']}: {row['error']}" for row in errors]
    (folder / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    summary = {**meta, "valid": valid, "roots": len(rows), "errors": errors, "results": results,
               "per_lobe": {f"{o}/{l}": {method: precision(g, method)[0] for method in METHODS} | {"roots": len(g)}
                            for (o, l), g in sorted(lobes.items())},
               "failure_samples": {ontology: [row["root"] for row in sample] for ontology, sample in samples.items()}}
    (folder / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return results


# ---------------------------------------------------------------- commands
def run(set_path, prereg, workers, name=None, log=print):
    set_path, prereg = Path(set_path), Path(prereg)
    refuse_heldout(set_path)
    evaluation = json.loads(set_path.read_text(encoding="utf-8"))
    if evaluation.get("sha256_roots") != hashlib.sha256(json.dumps(evaluation["roots"], sort_keys=True).encode()).hexdigest():
        raise ValueError("evaluation set roots do not match their recorded hash")
    if (DEFAULT_K, DEFAULT_THRESHOLD) != (FROZEN["k"], FROZEN["threshold"]):
        raise ValueError(f"provenance-v1 defaults changed: k={DEFAULT_K}, threshold={DEFAULT_THRESHOLD}")
    version = code_version()
    if version["tag"] != "offline-eval-v1" or version["dirty"]:
        log(f"Warning: code is not the clean tag offline-eval-v1 ({version})")
    folder = Path("results/offline_eval") / (name or f"run-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
    if folder.exists():
        raise FileExistsError(f"{folder} exists")
    folder.mkdir(parents=True)
    sources = {source["name"]: source for source in evaluation["sources"]}
    jobs = [(item, sources[item["source"]]) for item in evaluation["roots"]]
    rows, errors = [], []
    out = (folder / "predictions.jsonl").open("x", encoding="utf-8")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_worker, job) for job in jobs]
        for done, future in enumerate(as_completed(futures), 1):
            row = future.result()
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            (errors if "error" in row else rows).append(row)
            if done % 10 == 0 or done == len(jobs):
                log(f"  {done}/{len(jobs)} roots ({len(errors)} errors)")
    out.close()
    rows.sort(key=lambda row: (row["ontology"], row["root"]))
    meta = {"run": folder.name, "created_at": datetime.now(timezone.utc).isoformat(), "code_version": version,
            "versions": versions(), "frozen": FROZEN, "prereg": str(prereg), "prereg_sha256": sha256_file(prereg),
            "evaluation_set": str(set_path), "evaluation_set_sha256": sha256_file(set_path),
            "sources": evaluation["sources"]}
    return report(rows, errors, meta, folder), folder


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    choose = commands.add_parser("select", help="write the evaluation set (no predictions)")
    choose.add_argument("--sources", type=Path, required=True, help="JSON list of sources")
    choose.add_argument("--exclude", type=Path, nargs="+", required=True, help="benchmark files whose classes are excluded")
    choose.add_argument("--output", type=Path, required=True)
    execute = commands.add_parser("run")
    execute.add_argument("--set", type=Path, required=True)
    execute.add_argument("--prereg", type=Path, default=Path("docs/offline_eval_prereg.md"))
    execute.add_argument("--workers", type=int, default=4)
    execute.add_argument("--name")
    arguments = parser.parse_args()
    try:
        if arguments.command == "select":
            if arguments.output.exists():
                raise FileExistsError(f"{arguments.output} exists")
            sources = json.loads(arguments.sources.read_text(encoding="utf-8"))
            excluded = sorted({iri for path in arguments.exclude for row in read_jsonl(path)
                               for iri in [row["split_group"], *row["entity_iris"]]})
            roots, dropped = select(sources, set(excluded))
            for root in roots:
                root["source"] = next(s["name"] for s in sources if s["ontology"] == root["ontology"])
            data = {"created_at": datetime.now(timezone.utc).isoformat(), "code_version": code_version(),
                    "versions": versions(), "sources": sources, "excluded_classes": excluded,
                    "excluded_from": [str(path) for path in arguments.exclude],
                    "counts": {"roots": len(roots), "dropped": len(dropped),
                               "by_ontology": dict(Counter(root["ontology"] for root in roots)),
                               "dropped_by_reason": dict(Counter(item["reason"] for item in dropped))},
                    "roots": roots, "dropped": dropped,
                    "sha256_roots": hashlib.sha256(json.dumps(roots, sort_keys=True).encode()).hexdigest()}
            arguments.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(data["counts"], indent=2))
        else:
            results, folder = run(arguments.set, arguments.prereg, arguments.workers, arguments.name)
            for name, outcome in results.items():
                print(f"{name}: {outcome['verdict']} | coverage {outcome['iii_coverage']['coverage']:.3f}")
            print(f"written to {folder}")
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
