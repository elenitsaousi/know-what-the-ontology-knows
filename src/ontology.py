"""Load explicitly supplied ontology documents without resolving network imports."""

from dataclasses import dataclass, field
import hashlib
from pathlib import Path

from rdflib import Graph, OWL, RDF, URIRef
from rdflib.compare import to_isomorphic

from profile_ontologies import lobe_of


SUPPORTED_ONTOLOGIES = ("SAREF", "FIBO", "IOF")
FORMATS = {".ttl": "turtle", ".rdf": "xml", ".owl": "xml", ".nt": "nt"}


@dataclass
class LoadedOntology:
    graph: Graph
    sources: list[dict]
    unresolved_imports: list[str]
    ontology: str = "SAREF"
    _digest: str | None = field(default=None, repr=False)

    def digest(self):
        """Isomorphism-invariant graph digest. Slow on large graphs, so computed once."""
        if self._digest is None:
            self._digest = graph_digest(self.graph)
        return self._digest

    def manifest(self, with_digest=True):
        return {
            "ontology": self.ontology,
            "sources": self.sources,
            "triples": len(self.graph),
            "graph_digest": self.digest() if with_digest else None,
            "digest_policy": "rdflib isomorphic digest" if with_digest
            else "skipped (--fast); rely on per-source sha256",
            "import_policy": "explicit-local-documents-only",
            "unresolved_imports": self.unresolved_imports,
            "reasoning": "none; asserted RDF only",
        }


def graph_digest(graph):
    return format(to_isomorphic(graph).graph_digest(), "x")


def owner(iri, ontology="SAREF"):
    """Lobe that owns an IRI by namespace, or 'external'.

    Note: IOF puts all modules in one namespace, so namespace ownership cannot
    separate IOF lobes; file-based ownership (see profile_ontologies.py) is
    needed there and is not implemented in this module yet.
    """
    if ontology not in SUPPORTED_ONTOLOGIES:
        raise ValueError(f"Unsupported ontology {ontology!r}; choose from {SUPPORTED_ONTOLOGIES}")
    return lobe_of(iri, ontology) or "external"


def select_files(inputs, recursive=False):
    files = set()
    for supplied in inputs:
        path = Path(supplied)
        if path.is_dir():
            children = path.rglob("*") if recursive else path.iterdir()
            files.update(child for child in children if child.is_file() and child.suffix.lower() in FORMATS)
        elif path.is_file() and path.suffix.lower() in FORMATS:
            files.add(path)
        else:
            raise ValueError(f"Expected an ontology file ({', '.join(FORMATS)}) or directory: {path}")
    # Ablation artifacts must never be loaded as ontology content.
    files = {path for path in files if not path.name.endswith((".removed.ttl", ".removed.nt"))}
    if not files:
        raise ValueError("No ontology documents selected")
    return sorted(files, key=lambda item: str(item.resolve()))


def load_ontology(inputs, ontology="SAREF", recursive=False):
    if ontology not in SUPPORTED_ONTOLOGIES:
        raise ValueError(f"Unsupported ontology {ontology!r}; choose from {SUPPORTED_ONTOLOGIES}")
    graph = Graph()
    sources = []
    supplied_iris = set()
    for path in select_files(inputs, recursive):
        document = Graph()
        try:
            document.parse(path.resolve().as_uri(), format=FORMATS[path.suffix.lower()])
        except Exception as error:
            raise ValueError(f"Cannot parse {path}: {error}") from error
        ontologies = sorted(
            str(subject) for subject in document.subjects(RDF.type, OWL.Ontology)
            if isinstance(subject, URIRef)
        )
        versions = sorted(str(value) for value in document.objects(None, OWL.versionIRI))
        supplied_iris.update(ontologies)
        supplied_iris.update(versions)
        sources.append({
            "path": str(path.resolve()),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "triples": len(document),
            "ontology_iris": ontologies,
            "version_iris": versions,
            "version_info": sorted(str(value) for value in document.objects(None, OWL.versionInfo)),
            "imports": sorted(str(value) for value in document.objects(None, OWL.imports)),
        })
        for prefix, namespace in document.namespaces():
            graph.bind(prefix, namespace)
        graph += document

    imports = {str(value) for value in graph.objects(None, OWL.imports)}
    return LoadedOntology(graph, sources, sorted(imports - supplied_iris), ontology)
