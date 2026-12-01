"""Profile FIBO, SAREF and IOF per expert module (lobe).

Corrections over the first draft:
  * FIBO and IOF: only the *production* release (files reachable from AboutFIBOProd.rdf /
    AboutIOFProd.rdf via owl:imports) is profiled.
  * Every entity is counted once, in the lobe that *owns* its IRI namespace
    (e.g. .../fibo/ontology/SEC/... -> SEC, saref.etsi.org/saref4ener/ -> SAREF4ENER).
    Entities from external vocabularies (BFO, geo, foaf, schema, ...) are reported as 'external'.
  * Cross-lobe edges: subClassOf / domain / range / restriction links whose two ends
    are owned by different lobes.

Usage: python3 -I profile_ontologies.py <ontologies_dir> <out_csv>
"""
import sys, os, re, glob, csv
from collections import defaultdict
from rdflib import Graph, RDF, RDFS, OWL, URIRef, BNode
import logging
logging.getLogger("rdflib").setLevel(logging.CRITICAL)

DEF_SUFFIXES = ("definition", "comment")


# ---------------------------------------------------------------- file selection
def ontology_iri_index(root):
    idx = {}
    for f in glob.glob(os.path.join(root, "**", "*.rdf"), recursive=True):
        if "/cache/" in f or "/.git/" in f:
            continue
        with open(f, encoding="utf-8", errors="ignore") as fh:
            head = fh.read(20000)
        m = re.search(r'<owl:Ontology rdf:about="([^"]+)"', head)
        if m:
            idx[m.group(1).rstrip("/") + "/"] = f
    return idx


def production_files(root, about_file):
    idx = ontology_iri_index(root)
    todo, seen, files = [os.path.join(root, about_file)], set(), set()
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen.add(f)
        with open(f, encoding="utf-8", errors="ignore") as fh:
            txt = fh.read()
        for iri in re.findall(r'owl:imports rdf:resource="([^"]+)"', txt):
            tgt = idx.get(iri.rstrip("/") + "/")
            if tgt:
                todo.append(tgt)
        if not os.path.basename(f).startswith(("About", "Metadata")):
            files.add(f)
    return sorted(files)


# ---------------------------------------------------------------- lobe assignment
def lobe_of(iri, ontology):
    s = str(iri)
    if ontology == "FIBO":
        m = re.match(r"https://spec\.edmcouncil\.org/fibo/ontology/([A-Z]+)/", s)
        return m.group(1) if m else None
    if ontology == "IOF":
        m = re.match(r"https://spec\.industrialontologies\.org/ontology/([a-z]+)/", s)
        return m.group(1) if m else None
    if ontology == "SAREF":
        m = re.match(r"https://saref\.etsi\.org/(core|saref4[a-z]+)/", s)
        return (m.group(1).upper() if m.group(1) != "core" else "CORE") if m else None
    return None


# ---------------------------------------------------------------- profiling
def file_owner_map(files, root):
    """IOF puts all modules in one namespace, so ownership = module directory of the
    file that *defines* the entity (declares it and gives it an rdfs:label)."""
    own = {}
    for f in files:
        gf = Graph()
        try:
            gf.parse(f)
        except Exception:
            continue
        module = os.path.relpath(f, root).split(os.sep)[0]
        for s in set(gf.subjects(RDFS.label, None)):
            if isinstance(s, URIRef) and any(True for _ in gf.objects(s, RDF.type)):
                own.setdefault(s, module)
    return own


def profile(name, files, root=None):
    g = Graph()
    for f in files:
        try:
            g.parse(f)
        except Exception as e:
            print(f"  [skip] {f}: {e}", file=sys.stderr)
    file_owner = file_owner_map(files, root) if name == "IOF" else {}

    kinds = {"classes": OWL.Class, "obj_props": OWL.ObjectProperty,
             "data_props": OWL.DatatypeProperty, "individuals": OWL.NamedIndividual}
    stats = defaultdict(lambda: defaultdict(int))
    owner = {}
    for key, t in kinds.items():
        for s in set(g.subjects(RDF.type, t)):
            if not isinstance(s, URIRef):
                continue
            lobe = file_owner.get(s) or lobe_of(s, name) or "external"
            if name == "IOF" and lobe == "construct":
                lobe = "external"  # declared but never defined in a production file
            owner[s] = lobe
            stats[lobe][key] += 1
            if key == "classes":
                has_def = any(str(p).lower().endswith(DEF_SUFFIXES) for p, _ in g.predicate_objects(s))
                stats[lobe]["classes_with_def"] += int(has_def)

    # edges between named entities (subClassOf incl. through restrictions, domain, range)
    def named_targets(o):
        if isinstance(o, URIRef):
            return [o]
        if isinstance(o, BNode):
            return [x for p in (OWL.someValuesFrom, OWL.allValuesFrom, OWL.onClass, OWL.onProperty, OWL.hasValue)
                    for x in g.objects(o, p) if isinstance(x, URIRef)]
        return []

    for p in (RDFS.subClassOf, OWL.equivalentClass, RDFS.domain, RDFS.range):
        for s, o in g.subject_objects(p):
            if not isinstance(s, URIRef) or s not in owner or owner[s] == "external":
                continue
            ls = owner[s]
            if p == RDFS.subClassOf:
                stats[ls]["subClassOf_axioms"] += 1
            for t in named_targets(o):
                lt = owner.get(t, lobe_of(t, name) or "external")
                stats[ls]["edges"] += 1
                if lt != ls:
                    stats[ls]["cross_lobe_edges"] += 1
                    if lt == "external":
                        stats[ls]["edges_to_external"] += 1
    return stats


def rows_for(name, stats, release):
    out = []
    for lobe in sorted(stats, key=lambda l: (l == "external", l)):
        s = stats[lobe]
        if lobe == "EXMP":  # FIBO example individuals, not a domain lobe
            continue
        c = s["classes"]
        out.append(dict(
            ontology=name, release=release, lobe=lobe,
            classes=c, obj_props=s["obj_props"], data_props=s["data_props"], individuals=s["individuals"],
            subClassOf_axioms=s["subClassOf_axioms"],
            pct_classes_with_definition=round(100 * s["classes_with_def"] / c, 1) if c else "",
            edges=s["edges"], cross_lobe_edges=s["cross_lobe_edges"],
            pct_cross_lobe_edges=round(100 * s["cross_lobe_edges"] / s["edges"], 1) if s["edges"] else "",
        ))
    return out


if __name__ == "__main__":
    base, out_csv = sys.argv[1], sys.argv[2]
    rows = []

    fibo = production_files(os.path.join(base, "fibo"), "AboutFIBOProd.rdf")
    print(f"FIBO production files: {len(fibo)}")
    rows += rows_for("FIBO", profile("FIBO", fibo), "production")

    iof = production_files(os.path.join(base, "iof"), "AboutIOFProd.rdf")
    print(f"IOF production files: {len(iof)}")
    rows += rows_for("IOF", profile("IOF", iof, os.path.join(base, "iof")), "production")

    saref = sorted(glob.glob(os.path.join(base, "saref", "*.ttl")))
    print(f"SAREF files: {len(saref)}")
    rows += rows_for("SAREF", profile("SAREF", saref), "core v4.1.1 + extensions")

    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out_csv}")
