"""Export per-lobe ontology registries with asserted RDF evidence."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from rdflib import BNode, Literal, OWL, RDF, RDFS, URIRef
from rdflib.compare import to_canonical_graph
from rdflib.namespace import SKOS

from src.ontology import SUPPORTED_ONTOLOGIES, load_ontology, owner


ENTITY_TYPES = {
    OWL.Class: "class",
    RDFS.Class: "class",
    OWL.ObjectProperty: "object_property",
    OWL.DatatypeProperty: "data_property",
    OWL.AnnotationProperty: "annotation_property",
    OWL.NamedIndividual: "individual",
}
META_NAMESPACES = (str(RDF), str(RDFS), str(OWL))
DEFINITION_SUFFIXES = ("definition", "comment", "description")


def term_record(term):
    if isinstance(term, URIRef):
        return {"kind": "iri", "value": str(term)}
    if isinstance(term, BNode):
        return {"kind": "blank", "value": str(term)}
    if isinstance(term, Literal):
        return {
            "kind": "literal", "value": str(term),
            "language": term.language,
            "datatype": str(term.datatype) if term.datatype else None,
        }
    raise TypeError(f"Unsupported RDF term: {term!r}")


def blank_closure(graph, seeds):
    pending = [term for term in seeds if isinstance(term, BNode)]
    visited = set()
    while pending:
        current = pending.pop()
        if current in visited:
            continue
        visited.add(current)
        pending.extend(value for value in graph.objects(current) if isinstance(value, BNode))
    return visited


def annotation_records(graph, entity, predicates):
    return [
        {"predicate": str(predicate), **term_record(value)}
        for predicate, value in sorted(graph.predicate_objects(entity), key=lambda pair: tuple(item.n3() for item in pair))
        if predicate in predicates and isinstance(value, Literal)
    ]


def build_registry(graph, include_external=False, ontology="SAREF", canonical=True):
    # Canonical blank-node IDs make exports stable across runs, but are slow on large graphs.
    if canonical:
        graph = to_canonical_graph(graph)
    entities = defaultdict(set)
    for entity, rdf_type in graph.subject_objects(RDF.type):
        if not isinstance(entity, URIRef):
            continue
        if rdf_type in ENTITY_TYPES:
            entities[entity].add(ENTITY_TYPES[rdf_type])
        elif isinstance(rdf_type, URIRef) and not str(rdf_type).startswith(META_NAMESPACES):
            entities[entity].add("individual")

    annotation_predicates = set(graph.subjects(RDF.type, OWL.AnnotationProperty))
    definition_predicates = {
        predicate for predicate in graph.predicates()
        if str(predicate).lower().endswith(DEFINITION_SUFFIXES)
    }
    annotation_predicates.update(definition_predicates)
    annotation_predicates.update((RDFS.label, SKOS.prefLabel, RDFS.seeAlso, RDFS.isDefinedBy))
    lobes = defaultdict(list)
    for entity in sorted(entities, key=str):
        lobe = owner(entity, ontology)
        if lobe == "external" and not include_external:
            continue
        outgoing = sorted(graph.triples((entity, None, None)), key=lambda triple: tuple(term.n3() for term in triple))
        blanks = blank_closure(graph, [value for _, _, value in outgoing])
        expression_triples = sorted(
            (triple for blank in blanks for triple in graph.triples((blank, None, None))),
            key=lambda triple: tuple(term.n3() for term in triple),
        )
        labels = annotation_records(graph, entity, {RDFS.label, SKOS.prefLabel})
        definitions = annotation_records(graph, entity, definition_predicates)
        label = next((record["value"] for record in labels if record["language"] == "en"), None)
        label = label or next((record["value"] for record in labels), None)
        lobes[lobe].append({
            "iri": str(entity),
            "lobe": lobe,
            "kinds": sorted(entities[entity]),
            "label": label,
            "labels": labels,
            "definitions": definitions,
            "types": sorted(str(value) for value in graph.objects(entity, RDF.type) if isinstance(value, URIRef)),
            "parents": sorted(str(value) for value in graph.objects(entity, RDFS.subClassOf) if isinstance(value, URIRef)),
            "relations": [
                {"predicate": str(predicate), "object": term_record(value)}
                for _, predicate, value in outgoing
                if predicate not in annotation_predicates
            ],
            "asserted_triples": [[term_record(term) for term in triple] for triple in outgoing],
            "expression_triples": [[term_record(term) for term in triple] for triple in expression_triples],
        })
    return dict(sorted(lobes.items()))


def export_registry(loaded, output, include_external=False, fast=False):
    lobes = build_registry(loaded.graph, include_external, loaded.ontology, canonical=not fast)
    output = Path(output)
    targets = [output / f"{lobe}.json" for lobe in lobes] + [output / "manifest.json"]
    if any(path.exists() for path in targets) or (output.exists() and any(output.glob("*.json"))):
        raise FileExistsError(f"Registry output must not contain existing JSON files: {output}")
    output.mkdir(parents=True, exist_ok=True)
    for lobe, records in lobes.items():
        (output / f"{lobe}.json").write_text(json.dumps(records, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    manifest = loaded.manifest(with_digest=not fast)
    manifest.update({
        "schema_version": 1,
        "include_external": include_external,
        "blank_node_ids": "run-local (--fast)" if fast else "canonical",
        "definition_policy": "literal annotation ending in definition, comment or description; not audited semantic definitions",
        "lobes": {
            lobe: {
                "entities": len(records),
                "kinds": dict(sorted(Counter(kind for record in records for kind in record["kinds"]).items())),
            }
            for lobe, records in lobes.items()
        },
    })
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--include-external", action="store_true")
    parser.add_argument("--ontology", choices=SUPPORTED_ONTOLOGIES, default="SAREF")
    parser.add_argument("--recursive", action="store_true", help="also load files in subdirectories (needed for FIBO/IOF)")
    parser.add_argument("--fast", action="store_true", help="skip the slow isomorphic graph digest")
    arguments = parser.parse_args()
    try:
        loaded = load_ontology(arguments.input, arguments.ontology, arguments.recursive)
        manifest = export_registry(loaded, arguments.output, arguments.include_external, arguments.fast)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(json.dumps(manifest["lobes"], indent=2))
    if loaded.unresolved_imports:
        print(f"Unresolved imports (not fetched): {len(loaded.unresolved_imports)}; see manifest.json")


if __name__ == "__main__":
    main()