"""Post hoc check (not used in the paper, which reports frozen scoring): every benchmark-v2 direct_superclass question against all asserted direct superclasses and their labels in the original ontology. Usage: python scripts/check_superclass_scoring.py <out.json>"""
import glob, json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rdflib import Graph, URIRef, RDFS, OWL
from rdflib.namespace import SKOS
from profile_ontologies import production_files
from src import iof
from src.evaluate import expected_texts, normalize, read_jsonl

OUT = sys.argv[1]
def load(files):
    g = Graph()
    for f in files: g.parse(f)
    return g
graphs = {
    "SAREF": load(sorted(glob.glob("data/saref/*.ttl"))),
    "FIBO": load(production_files("data/fibo", "AboutFIBOProd.rdf")),
    "IOF": load(iof.production_files("data/iof")),
}
# labels only (never used as parents): BFO and other cached vocabularies that IOF imports
labels_extra = load([f for f in glob.glob("data/iof/cache/**/*.*", recursive=True) if f.endswith((".rdf", ".owl", ".ttl"))])

def labels(o, onto):
    out = set()
    for g in (graphs[onto], labels_extra) if onto == "IOF" else (graphs[onto],):
        for p in (RDFS.label, SKOS.prefLabel):
            out |= {str(l) for l in g.objects(URIRef(o), p) if getattr(l, "language", None) in (None, "en", "en-US")}
    return out

rows = []
for split in ("pilot", "heldout"):
    for q in read_jsonl(f"results/benchmark-v2-{split}.template.jsonl"):
        if q["template"] != "direct_superclass": continue
        onto, s = q["ontology"], URIRef(q["entity_iris"][0])
        parents = sorted(str(o) for o in graphs[onto].objects(s, RDFS.subClassOf) if isinstance(o, URIRef) and o != OWL.Thing)
        accepted_iris = {a.get("iri") for a in q["acceptable_answers"]}
        accepted_norm = {normalize(t) for t in expected_texts(q)} if q["gold_answer_by_snapshot"]["reduced"] is not None else \
                        {normalize(t) for a in q["acceptable_answers"] for t in (a["text"], a.get("iri") or "", (a.get("iri") or "").rsplit("/",1)[-1].rsplit("#",1)[-1]) if t}
        per = []
        for p in parents:
            labs = labels(p, onto)
            per.append({"iri": p, "in_acceptable": p in accepted_iris, "labels": sorted(labs),
                        "labels_not_accepted": sorted(l for l in labs if normalize(l) not in accepted_norm)})
        rows.append({"id": q["id"], "split": split, "ontology": onto, "role": q["role"], "lobe": q["lobe"],
                     "subject": str(s), "label": q["entity_label"], "n_parents": len(parents),
                     "acceptable": [a["text"] for a in q["acceptable_answers"]],
                     "reduced_gold_none": q["gold_answer_by_snapshot"]["reduced"] is None,
                     "missing_parents": [x["iri"] for x in per if not x["in_acceptable"]],
                     "extra_acceptable": sorted(i for i in accepted_iris if i and i not in parents),
                     "parents": per})
json.dump(rows, open(OUT, "w"), indent=1)
c = collections.Counter()
for r in rows:
    k = (r["split"], r["ontology"])
    c[k + ("questions",)] += 1
    c[k + ("multi-parent",)] += r["n_parents"] > 1
    c[k + ("missing parent",)] += bool(r["missing_parents"])
    c[k + ("extra acceptable",)] += bool(r["extra_acceptable"])
    c[k + ("label not accepted",)] += any(p["labels_not_accepted"] for p in r["parents"])
    c[k + ("BFO parent",)] += any("BFO_" in p["iri"] for p in r["parents"])
    c[k + ("BFO label not accepted",)] += any("BFO_" in p["iri"] and p["labels_not_accepted"] for p in r["parents"])
for k in sorted(c): print(" / ".join(k), c[k])
