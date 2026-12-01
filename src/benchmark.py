"""Build a multi-snapshot benchmark: one ablation per root, template questions
for each, merged into one JSON Lines file.

For every root listed in --roots (one IRI per line, # for comments):

1. check the candidates CSV: subtree size 1, no collateral damage and no
   identifier or phrase residual mentions; failing roots are reported and
   never deleted;
2. reuse data/ablated/<lobe>-without-<class>.ttl if it exists for this root,
   otherwise ablate with --fast; re-check the same criteria in the manifest;
3. reuse results/registry-<snapshot> if it was built from this snapshot,
   otherwise build it with --fast;
4. generate template-only questions (src.questions) into a per-run folder.

The merged file keeps split_group = ablation root. Nothing is overwritten.

Example:
    python -m src.benchmark --input data/saref --candidates results/candidates-saref.csv \\
        --roots docs/pilot-roots-saref.txt --original-registry results/registry-saref \\
        --output results/benchmark-saref-pilot.template.jsonl
"""

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

from src.ablate import export_ablation
from src.ontology import SUPPORTED_ONTOLOGIES, load_ontology
from src.questions import count_rows, generate
from src.registry import export_registry


ABLATED = Path("data/ablated")
RESULTS = Path("results")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def ablation_name(root):
    """'https://saref.etsi.org/saref4agri/Pluviometer' -> 'agri-without-pluviometer'."""
    parts = re.split(r"[/#]", root.rstrip("/#"))
    namespace = parts[-2] if root.count("/") > 3 else "root"
    return f"{slug(re.sub(r'^saref4', '', namespace))}-without-{slug(parts[-1])}"


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_roots(path):
    roots = [line.split("#", 1)[0].strip() for line in Path(path).read_text(encoding="utf-8").splitlines()]
    roots = [root for root in roots if root]
    duplicates = sorted(root for root, count in Counter(roots).items() if count > 1)
    if duplicates:
        raise ValueError(f"Duplicate roots in {path}: {duplicates}")
    return roots


def clean_problems(subtree_size, collateral, identifier, phrase):
    problems = []
    if subtree_size != 1:
        problems.append(f"subtree size {subtree_size} (need 1)")
    if collateral:
        problems.append(f"{collateral} collateral subjects")
    if identifier or phrase:
        problems.append(f"residual mentions identifier/phrase {identifier}/{phrase}")
    return problems


def candidate_problems(row):
    if row is None:
        return ["not in the candidates file"]
    return clean_problems(int(row["subtree_size"]), int(row["collateral_subjects"]),
                          int(row["residual_identifier"]), int(row["residual_phrase"]))


def manifest_problems(manifest):
    residual = manifest["residual_summary"]["by_strength"]
    return clean_problems(manifest["removed_class_count"], manifest["collateral"]["subject_count"],
                          residual.get("identifier", 0), residual.get("phrase", 0))


def ensure_snapshot(root, loader, ablated, log):
    """Existing manifest for this root, or a new --fast ablation."""
    output = ablated / f"{ablation_name(root)}.ttl"
    manifest_path = output.with_suffix(".manifest.json")
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest["root"] != root:
            raise ValueError(f"{manifest_path} belongs to {manifest['root']}, not {root}")
        log(f"  snapshot exists: {output}")
        return manifest_path, manifest
    log(f"  ablating -> {output}")
    return manifest_path, export_ablation(loader(), root, output, fast=True)


def ensure_registry(manifest, results, ontology, log):
    """Registry built from exactly this reduced snapshot."""
    reduced = Path(manifest["reduced_path"])
    directory = results / f"registry-{reduced.stem}"
    if (directory / "manifest.json").is_file():
        sources = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))["sources"]
        if [source["sha256"] for source in sources] != [sha256_file(reduced)]:
            raise ValueError(f"{directory} exists but was not built from {reduced}")
        log(f"  registry exists: {directory}")
        return directory
    log(f"  building registry -> {directory}")
    export_registry(load_ontology([reduced], ontology), directory, fast=True)
    return directory


def build_benchmark(arguments, log=print):
    output = arguments.output
    meta_path = output.with_suffix(".meta.json")
    folder = output.with_suffix("")  # results/benchmark-saref-pilot.template/
    if output.exists() or meta_path.exists() or folder.exists():
        raise FileExistsError(f"{output}, its .meta.json or {folder}/ exists; choose a new output name")
    with Path(arguments.candidates).open(newline="", encoding="utf-8") as handle:
        candidates = {row["root"]: row for row in csv.DictReader(handle)}

    loaded = None

    def loader():
        nonlocal loaded
        if loaded is None:
            log(f"  loading {', '.join(map(str, arguments.input))} ...")
            loaded = load_ontology(arguments.input, arguments.ontology, arguments.recursive)
        return loaded

    rejected, snapshots, rows = [], [], []
    for root in read_roots(arguments.roots):
        log(root)
        problems = candidate_problems(candidates.get(root))
        if problems:
            log(f"  REJECTED before deletion: {'; '.join(problems)}")
            rejected.append({"root": root, "stage": "candidates", "problems": problems})
            continue
        manifest_path, manifest = ensure_snapshot(root, loader, arguments.ablated, log)
        problems = manifest_problems(manifest)
        if problems:
            log(f"  REJECTED after deletion (manifest disagrees with candidates file): {'; '.join(problems)}")
            rejected.append({"root": root, "stage": "manifest", "problems": problems})
            continue
        registry = ensure_registry(manifest, arguments.results, arguments.ontology, log)
        questions = folder / f"questions-{manifest_path.name[:-len('.manifest.json')]}.template.jsonl"
        snapshot_rows, _ = generate(arguments.original_registry, registry, manifest_path, questions,
                                    controls=None, seed=arguments.seed, command=sys.argv)
        counts = count_rows(snapshot_rows)
        log(f"  {counts['unsupported_target']} target + {counts['supported_control']} control questions -> {questions}")
        snapshots.append({"root": root, "manifest": str(manifest_path), "manifest_sha256": sha256_file(manifest_path),
                          "registry": str(registry), "questions": str(questions),
                          "questions_sha256": sha256_file(questions), "counts": counts})
        rows.extend(snapshot_rows)

    duplicates = sorted(key for key, count in Counter(row["id"] for row in rows).items() if count > 1)
    if duplicates:
        raise ValueError(f"Question ids occur in more than one snapshot: {duplicates}")
    with output.open("x", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    counts = count_rows(rows)
    counts["by_lobe_role_template"] = [
        {"lobe": lobe, "role": role, "template": template, "questions": number}
        for (lobe, role, template), number in sorted(Counter(
            (row["lobe"], row["role"], row["template"]) for row in rows).items())
    ]
    meta = {
        "schema_version": 1,
        "command": sys.argv,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "roots_file": str(arguments.roots),
        "roots_file_sha256": sha256_file(arguments.roots),
        "candidates": str(arguments.candidates),
        "candidates_sha256": sha256_file(arguments.candidates),
        "original_registry": str(arguments.original_registry),
        "selection_criteria": "subtree size 1, no collateral subjects, no identifier or phrase residual mentions; "
                              "checked in the candidates file before deletion and in the manifest after",
        "wording": "template only",
        "seed": arguments.seed,
        "snapshots": snapshots,
        "rejected_roots": rejected,
        "counts": counts,
        "note": "benchmark artifact: never give this file, the original registry or the manifests to a system under test",
    }
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return rows, meta


def print_counts(rows, log=print):
    lobes = sorted({row["lobe"] for row in rows})
    columns = sorted({(row["role"], row["template"]) for row in rows})
    counts = Counter((row["lobe"], row["role"], row["template"]) for row in rows)
    short = {"unsupported_target": "target", "supported_control": "control"}
    headers = [f"{short[role]}/{template}" for role, template in columns]
    width = max(len("lobe"), *(len(lobe) for lobe in lobes)) if lobes else 4
    log("  ".join(["lobe".ljust(width), *headers, "total"]))
    for lobe in lobes + ["TOTAL"]:
        cells = [sum(number for (row_lobe, role, template), number in counts.items()
                     if (lobe == "TOTAL" or row_lobe == lobe) and (role, template) == column) for column in columns]
        log("  ".join([lobe.ljust(width), *(str(cell).rjust(len(header)) for cell, header in zip(cells, headers)),
                       str(sum(cells)).rjust(5)]))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", type=Path, nargs="+", required=True, help="original ontology files or folder")
    parser.add_argument("--candidates", type=Path, required=True, help="CSV written by src.candidates")
    parser.add_argument("--roots", type=Path, required=True, help="text file with one root IRI per line")
    parser.add_argument("--original-registry", type=Path, required=True, help="registry of the original ontology")
    parser.add_argument("--output", type=Path, required=True, help="merged JSON Lines file to write")
    parser.add_argument("--ontology", choices=SUPPORTED_ONTOLOGIES, default="SAREF")
    parser.add_argument("--recursive", action="store_true")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--ablated", type=Path, default=ABLATED, help=argparse.SUPPRESS)
    parser.add_argument("--results", type=Path, default=RESULTS, help=argparse.SUPPRESS)
    arguments = parser.parse_args()
    try:
        rows, meta = build_benchmark(arguments)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(f"\n{len(rows)} questions from {len(meta['snapshots'])} snapshots written to {arguments.output}")
    for item in meta["rejected_roots"]:
        print(f"Rejected {item['root']} ({item['stage']}): {'; '.join(item['problems'])}")
    print()
    print_counts(rows)


if __name__ == "__main__":
    main()
