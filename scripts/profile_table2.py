"""Table 2 (tab:ontologies): ontology statistics for FIBO, SAREF and IOF.

Usage (from the repository root):

    .venv/bin/python scripts/profile_table2.py data <out_dir>

Writes <out_dir>/table2_lobes.csv (one row per lobe) and <out_dir>/table2.csv
(one column per ontology, the rows of the paper's table), and prints the latter.

Why this script exists. ``profile_ontologies.py`` (frozen at tag verifier-v1) finds no
IOF production file in IOF Release_202603 (commit 0c5af08): that release imports its
modules by version IRI (``.../ontology/202603/core/...``) while each file's
owl:Ontology IRI is unversioned, and the frozen ``production_files`` indexes only the
latter. The IOF file list is therefore taken from ``src.iof.production_files``, which
also indexes owl:versionIRI and is the one used by every IOF experiment (tag
benchmark-v2). Everything else (lobe ownership, counting, edges) is the unchanged
``profile_ontologies.profile``. Entities of external vocabularies (lobe 'external')
are excluded from the totals, as the table caption states.
"""
import csv
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from profile_ontologies import production_files, profile  # noqa: E402  (frozen, unchanged)
from src import iof  # noqa: E402

FIELDS = ("classes", "obj_props", "data_props", "individuals", "subClassOf_axioms",
          "classes_with_def", "edges", "cross_lobe_edges")


def lobes_of(stats):
    """Per-lobe counts without external vocabularies and FIBO's example individuals."""
    return {lobe: {k: s[k] for k in FIELDS} for lobe, s in stats.items() if lobe not in ("external", "EXMP")}


def totals(lobes):
    t = {k: sum(s[k] for s in lobes.values()) for k in FIELDS}
    sizes = [s["classes"] for s in lobes.values()]
    return {
        "Expert lobes": len(lobes),
        "Classes": t["classes"],
        "Object properties": t["obj_props"],
        "Datatype properties": t["data_props"],
        "Named individuals": t["individuals"],
        "rdfs:subClassOf axioms": t["subClassOf_axioms"],
        "Lobe size (classes, min-max)": f"{min(sizes)}-{max(sizes)}",
        "Classes with a definition (%)": round(100 * t["classes_with_def"] / t["classes"], 1),
        "Cross-lobe edges (%)": round(100 * t["cross_lobe_edges"] / t["edges"], 1),
    }


def main(base, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    fibo_files = production_files(os.path.join(base, "fibo"), "AboutFIBOProd.rdf")
    saref_files = sorted(glob.glob(os.path.join(base, "saref", "*.ttl")))
    iof_root = os.path.join(base, "iof")
    iof_files = iof.production_files(iof_root)
    print(f"files: FIBO {len(fibo_files)}, SAREF {len(saref_files)}, IOF {len(iof_files)}")

    results = {
        "FIBO": lobes_of(profile("FIBO", fibo_files)),
        "SAREF": lobes_of(profile("SAREF", saref_files)),
        "IOF": lobes_of(profile("IOF", iof_files, iof_root)),
    }
    with open(os.path.join(out_dir, "table2_lobes.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("ontology", "lobe") + FIELDS)
        for name, lobes in results.items():
            for lobe in sorted(lobes):
                w.writerow((name, lobe) + tuple(lobes[lobe][k] for k in FIELDS))

    table = {name: totals(lobes) for name, lobes in results.items()}
    rows = list(table["FIBO"])
    with open(os.path.join(out_dir, "table2.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("", "FIBO", "SAREF", "IOF"))
        for row in rows:
            w.writerow((row,) + tuple(table[n][row] for n in ("FIBO", "SAREF", "IOF")))
    width = max(map(len, rows))
    print(f"{'':{width}}  {'FIBO':>10} {'SAREF':>10} {'IOF':>10}")
    for row in rows:
        print(f"{row:{width}}  " + " ".join(f"{str(table[n][row]):>10}" for n in ("FIBO", "SAREF", "IOF")))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
