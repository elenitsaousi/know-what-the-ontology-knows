"""Rank candidate ablation roots: small subtrees with little collateral damage and
few residual textual mentions make the cleanest 'unanswerable' questions.

Example:
    python -m src.candidates --input data/saref --output results/candidates-saref.csv
"""

import argparse
import csv
from pathlib import Path

from rdflib import Literal, OWL, RDF, RDFS, URIRef

from src.ablate import DEFAULT_MAX_CLASSES, ablate_graph, class_subtree
from src.ontology import SUPPORTED_ONTOLOGIES, load_ontology, owner
from src.registry import DEFINITION_SUFFIXES


FIELDS = [
    "root", "lobe", "label", "has_definition", "subtree_size", "lobes_spanned",
    "removed_triples", "collateral_subjects", "residual_literals", "residual_identifier",
    "residual_phrase", "residual_word", "residual_subjects", "residual_in_header", "score",
]


def has_definition(graph, entity):
    return any(
        isinstance(value, Literal) and str(predicate).lower().endswith(DEFINITION_SUFFIXES)
        for predicate, value in graph.predicate_objects(entity)
    )


def label_of(graph, entity):
    labels = [value for value in graph.objects(entity, RDFS.label) if isinstance(value, Literal)]
    english = [value for value in labels if value.language == "en"]
    return str((english or labels or [""])[0])


def score(row):
    """Lower is better. Weights are a heuristic for picking pilot roots, not a result."""
    # Identifier mentions are clear leaks; single common words are usually harmless prose.
    return (row["residual_identifier"] * 3 + row["residual_phrase"] * 2 + row["residual_word"] * 0.25
            + row["collateral_subjects"] * 2
            + (row["subtree_size"] - 1) + (0 if row["has_definition"] else 5)
            + (row["lobes_spanned"] - 1) * 2)


def rank_candidates(loaded, max_classes=DEFAULT_MAX_CLASSES, lobes=None):
    graph, ontology = loaded.graph, loaded.ontology
    roots = sorted(
        {entity for entity in graph.subjects(RDF.type, OWL.Class) if isinstance(entity, URIRef)}
        | {entity for entity in graph.subjects(RDF.type, RDFS.Class) if isinstance(entity, URIRef)},
        key=str,
    )
    rows = []
    for root in roots:
        lobe = owner(root, ontology)
        if lobe == "external" or (lobes and lobe not in lobes):
            continue
        try:
            subtree = class_subtree(graph, root, ontology)
        except ValueError:
            continue  # e.g. subtree reaches an external class
        if len(subtree) > max_classes:
            continue
        _, removed, audit = ablate_graph(graph, root, ontology)
        residual = audit["residual_summary"]
        row = {
            "root": str(root),
            "lobe": lobe,
            "label": label_of(graph, root),
            "has_definition": has_definition(graph, root),
            "subtree_size": len(subtree),
            "lobes_spanned": len(audit["removed_class_lobes"]),
            "removed_triples": len(removed),
            "collateral_subjects": audit["collateral"]["subject_count"],
            "residual_literals": residual["literal_count"],
            "residual_identifier": residual["by_strength"].get("identifier", 0),
            "residual_phrase": residual["by_strength"].get("phrase", 0),
            "residual_word": residual["by_strength"].get("word", 0),
            "residual_subjects": residual["distinct_subjects"],
            "residual_in_header": residual["in_ontology_header"],
        }
        row["score"] = score(row)
        rows.append(row)
    return sorted(rows, key=lambda row: (row["score"], row["root"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", type=Path, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True, help="CSV file to write")
    parser.add_argument("--ontology", choices=SUPPORTED_ONTOLOGIES, default="SAREF")
    parser.add_argument("--recursive", action="store_true", help="also load files in subdirectories (needed for FIBO/IOF)")
    parser.add_argument("--max-classes", type=int, default=DEFAULT_MAX_CLASSES)
    parser.add_argument("--lobe", nargs="*", help="restrict to these lobes, e.g. CORE SAREF4ENER")
    parser.add_argument("--top", type=int, default=15, help="rows to print")
    arguments = parser.parse_args()
    if arguments.output.exists():
        parser.exit(1, f"Error: {arguments.output} exists; choose a new file name\n")
    try:
        loaded = load_ontology(arguments.input, arguments.ontology, arguments.recursive)
        rows = rank_candidates(loaded, arguments.max_classes, set(arguments.lobe or []))
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    with arguments.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} candidate roots written to {arguments.output}. Best {min(arguments.top, len(rows))}:")
    for row in rows[:arguments.top]:
        print(f"  score {row['score']:>5.2f}  size {row['subtree_size']}  collateral {row['collateral_subjects']}"
              f"  residual id/phrase/word {row['residual_identifier']}/{row['residual_phrase']}/{row['residual_word']}"
              f"  {row['lobe']:<11} {row['label'] or row['root']}")


if __name__ == "__main__":
    main()
