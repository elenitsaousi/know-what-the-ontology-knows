"""Delete an asserted named-class subtree and audit all removed RDF evidence.

Besides the reduced snapshot, the audit reports two threats to the validity of
"unanswerable" questions built from the deleted classes:

* collateral damage - surviving entities that lost axioms because a whole OWL
  expression mentioning a deleted class was removed (e.g. a union-typed domain);
* residual textual mentions - surviving literals (comments, examples, change
  notes) that still name a deleted class, which a text-retrieval system can find.
"""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from rdflib import BNode, Graph, Literal, OWL, RDF, RDFS, URIRef
from rdflib.compare import isomorphic, to_canonical_graph
from rdflib.namespace import SKOS

from src.ontology import SUPPORTED_ONTOLOGIES, graph_digest, load_ontology, owner
from src.registry import blank_closure


DEFAULT_MAX_CLASSES = 10
EXCERPT_RADIUS = 60


def class_subtree(graph, root, ontology="SAREF"):
    root = URIRef(str(root))
    if (root, RDF.type, OWL.Class) not in graph and (root, RDF.type, RDFS.Class) not in graph:
        raise ValueError(f"Root must be an explicitly declared named class: {root}")
    pending = [root]
    selected = set()
    while pending:
        current = pending.pop()
        if current in selected:
            continue
        if owner(current, ontology) == "external":
            raise ValueError(f"Subtree contains an external class; refusing deletion: {current}")
        selected.add(current)
        pending.extend(
            child for child in graph.subjects(RDFS.subClassOf, current)
            if isinstance(child, URIRef)
        )
    return selected


# ---------------------------------------------------------------- leakage
def local_name(iri):
    text = str(iri).rstrip("/#")
    return re.split(r"[/#]", text)[-1]


def split_camel(name):
    """'HealthSensor' -> 'health sensor'; 'GTIN13ID' -> 'gtin13id' (kept whole)."""
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", name)
    return spaced.lower()


def surface_forms(graph, entity):
    """Strings that would reveal a deleted class if they appear in surviving text."""
    forms = {local_name(entity)}
    forms.add(split_camel(local_name(entity)))
    for predicate in (RDFS.label, SKOS.prefLabel, SKOS.altLabel):
        for value in graph.objects(entity, predicate):
            if isinstance(value, Literal):
                forms.add(str(value).strip().lower())
    return {form for form in forms if len(form) >= 3}


def form_pattern(form):
    # Whole words, case-insensitive, optional plural; prefixed CURIEs such as
    # 'saref:Sensor' also match because ':' is a word boundary.
    return re.compile(r"(?<![\w-])" + re.escape(form) + r"(?:s|es)?(?![\w-])", re.IGNORECASE)


def excerpt(text, match):
    start = max(0, match.start() - EXCERPT_RADIUS)
    end = min(len(text), match.end() + EXCERPT_RADIUS)
    snippet = " ".join(text[start:end].split())
    return ("..." if start else "") + snippet + ("..." if end < len(text) else "")


def mention_strength(text, match, entity_name):
    """How clearly a match reveals the deleted class.

    identifier - the exact class name as an identifier (``saref:Meter``, ``HealthSensor``);
    phrase     - a multi-word label or name (``health sensor``);
    word       - a single ordinary word (``meter``, ``user``), often harmless prose.
    """
    found = match.group(0)
    before = text[match.start() - 1] if match.start() > 0 else ""
    is_camel = bool(re.search(r"[a-z0-9][A-Z]", entity_name))
    if found.rstrip("s") == entity_name.rstrip("s") or found == entity_name:
        if before in ":/#" or is_camel:
            return "identifier"
    if " " in found.strip():
        return "phrase"
    return "word"


def residual_mentions(original, reduced, selected):
    """Surviving literals in `reduced` that still name a deleted class."""
    patterns = {
        str(entity): [(form, form_pattern(form))
                      for form in sorted(surface_forms(original, entity), key=lambda f: (-len(f), f))]
        for entity in selected
    }
    ontology_headers = set(reduced.subjects(RDF.type, OWL.Ontology))
    mentions = defaultdict(list)
    for subject, predicate, value in reduced:
        if not isinstance(value, Literal):
            continue
        text = str(value)
        for entity, forms in patterns.items():
            name = local_name(entity)
            best = None
            for form, pattern in forms:
                for match in pattern.finditer(text):
                    strength = mention_strength(text, match, name)
                    rank = {"identifier": 0, "phrase": 1, "word": 2}[strength]
                    if best is None or rank < best[0]:
                        best = (rank, strength, form, match)
            if best:
                _, strength, form, match = best
                mentions[entity].append({
                    "subject": str(subject) if isinstance(subject, URIRef) else "_:blank",
                    "predicate": str(predicate),
                    "matched_form": form,
                    "strength": strength,
                    "in_ontology_header": subject in ontology_headers,
                    "excerpt": excerpt(text, match),
                })
    return {
        entity: sorted(records, key=lambda r: (r["subject"], r["predicate"], r["excerpt"]))
        for entity, records in sorted(mentions.items())
    }


# ---------------------------------------------------------------- ablation
def ablate_graph(graph, root, ontology="SAREF"):
    selected = class_subtree(graph, root, ontology)
    tainted = set()
    pending = [
        subject for subject, predicate, value in graph
        if isinstance(subject, BNode) and (predicate in selected or value in selected)
    ]
    while pending:
        current = pending.pop()
        if current in tainted:
            continue
        tainted.add(current)
        pending.extend(
            subject for subject in graph.subjects(None, current)
            if isinstance(subject, BNode)
        )

    reduced = Graph()
    for prefix, namespace in graph.namespaces():
        reduced.bind(prefix, namespace)
    initially_removed = set()
    for triple in graph:
        subject, predicate, value = triple
        if (any(term in selected for term in triple)
                or subject in tainted or value in tainted
                or predicate == OWL.imports):
            initially_removed.add(triple)
        else:
            reduced.add(triple)

    candidates = blank_closure(graph, [term for triple in initially_removed for term in triple])
    live_seeds = {
        value for subject, _, value in reduced
        if isinstance(value, BNode) and value in candidates and subject not in candidates
    }
    live = blank_closure(reduced, live_seeds)
    for orphan in candidates - live:
        reduced.remove((orphan, None, None))

    if any(term in selected for triple in reduced for term in triple):
        raise AssertionError("Ablation left a reference to a deleted IRI")
    removed = Graph()
    for prefix, namespace in graph.namespaces():
        removed.bind(prefix, namespace)
    for triple in graph:
        if triple not in reduced:
            removed.add(triple)

    # Collateral: surviving named subjects that lost triples, with the predicates they lost.
    affected = Counter()
    lost_predicates = defaultdict(set)
    for subject, predicate, _ in removed:
        if isinstance(subject, URIRef) and subject not in selected and predicate != OWL.imports:
            affected[str(subject)] += 1
            lost_predicates[str(subject)].add(str(predicate))

    mentions = residual_mentions(graph, reduced, selected)
    mention_records = [record for records in mentions.values() for record in records]
    lobes = Counter(owner(entity, ontology) for entity in selected)

    audit = {
        "root": str(root),
        "ontology": ontology,
        "subtree_policy": "transitive explicit named rdfs:subClassOf edges; all lobes; no inference",
        "expression_policy": "remove whole blank-node expressions referencing a deleted class, then newly orphaned blank nodes",
        "removed_class_iris": sorted(str(entity) for entity in selected),
        "removed_class_count": len(selected),
        "removed_class_lobes": dict(sorted(lobes.items())),
        "triples_before": len(graph),
        "triples_after": len(reduced),
        "removed_triple_count": len(removed),
        "removed_imports": sorted(str(value) for value in graph.objects(None, OWL.imports)),
        "affected_surviving_named_subjects": dict(sorted(affected.items())),
        "collateral": {
            "subject_count": len(affected),
            "lost_predicates": {subject: sorted(preds) for subject, preds in sorted(lost_predicates.items())},
            "note": "questions about these surviving entities may have changed answers; "
                    "exclude or re-label them in the benchmark",
        },
        "residual_textual_mentions": mentions,
        "residual_summary": {
            "literal_count": len(mention_records),
            "distinct_subjects": len({record["subject"] for record in mention_records}),
            "in_ontology_header": sum(record["in_ontology_header"] for record in mention_records),
            "deleted_classes_mentioned": len(mentions),
            "by_strength": dict(sorted(Counter(record["strength"] for record in mention_records).items())),
            "note": "surviving text still names deleted classes; text retrieval may recover them. "
                    "Prefer roots with few mentions or label affected questions 'partially supported'.",
        },
        "unanswerability_certified": False,
        "answerability_policy": "query-specific support must be checked against this snapshot; no question labels assigned",
    }
    return reduced, removed, audit


def export_ablation(loaded, root, output, fast=False, max_classes=DEFAULT_MAX_CLASSES):
    output = Path(output)
    if output.suffix.lower() != ".ttl":
        raise ValueError("Ablation output must have a .ttl extension")
    manifest_path = output.with_suffix(".manifest.json")
    removed_path = output.with_suffix(".removed.ttl")
    if any(path.exists() for path in (output, manifest_path, removed_path)):
        raise FileExistsError("Ablation output or audit already exists; choose a new output name")

    if max_classes is not None:
        size = len(class_subtree(loaded.graph, root, loaded.ontology))
        if size > max_classes:
            raise ValueError(
                f"Subtree of {root} has {size} classes (limit {max_classes}). Large deletions "
                "distort the ontology; pick a smaller root (see src.candidates) or pass --max-classes.")

    # Canonical blank nodes make the reduced file reproducible, but are slow on large graphs.
    source = loaded.graph if fast else to_canonical_graph(loaded.graph)
    reduced, removed, audit = ablate_graph(source, root, loaded.ontology)
    serialized = reduced.serialize(format="turtle")
    if not fast:
        parsed = Graph().parse(data=serialized, format="turtle")
        if not isomorphic(reduced, parsed):
            raise AssertionError("Reduced ontology failed RDF round-trip validation")
    audit.update({
        "schema_version": 2,
        "fast_mode": fast,
        "source": loaded.manifest(with_digest=not fast),
        "reduced_graph_digest": None if fast else graph_digest(reduced),
        "removed_graph_digest": None if fast else graph_digest(removed),
        "round_trip_validated": not fast,
        "zero_deleted_iri_references": True,
        "reduced_path": str(output.resolve()),
        "removed_evidence_path": str(removed_path.resolve()),
    })
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(serialized, encoding="utf-8")
    removed_path.write_text(removed.serialize(format="turtle"), encoding="utf-8")
    manifest_path.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    return audit


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", type=Path, nargs="+", required=True)
    parser.add_argument("--root", required=True, help="Full IRI of the named class to delete")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ontology", choices=SUPPORTED_ONTOLOGIES, default="SAREF")
    parser.add_argument("--recursive", action="store_true", help="also load files in subdirectories (needed for FIBO/IOF)")
    parser.add_argument("--fast", action="store_true",
                        help="skip canonicalisation, round-trip check and graph digests (for large ontologies)")
    parser.add_argument("--max-classes", type=int, default=DEFAULT_MAX_CLASSES,
                        help=f"refuse subtrees larger than this (default {DEFAULT_MAX_CLASSES}; 0 = no limit)")
    arguments = parser.parse_args()
    try:
        loaded = load_ontology(arguments.input, arguments.ontology, arguments.recursive)
        audit = export_ablation(loaded, arguments.root, arguments.output, arguments.fast,
                                arguments.max_classes or None)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")
    residual = audit["residual_summary"]
    print(f"Removed {audit['removed_class_count']} classes across lobes {audit['removed_class_lobes']} "
          f"and {audit['removed_triple_count']} triples")
    print(f"Collateral: {audit['collateral']['subject_count']} surviving entities lost axioms")
    print(f"Residual text: {residual['literal_count']} surviving literals on "
          f"{residual['distinct_subjects']} subjects still name a deleted class "
          f"({residual['in_ontology_header']} in the ontology header; by strength {residual['by_strength']})")
    print(f"Reduced ontology: {arguments.output}")
    print("Question answerability has not been certified; check exact supporting queries.")


if __name__ == "__main__":
    main()
