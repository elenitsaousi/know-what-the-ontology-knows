"""IOF production files and file-based lobe ownership (benchmark v2).

Two gaps in the frozen code (verifier-v1) for IOF, closed here without editing it:

* Production files. IOF Release 202603 imports its modules by version IRI
  (``.../ontology/202603/core/Core/``), while each file's owl:Ontology IRI is
  unversioned. ``profile_ontologies.production_files`` indexes only the
  owl:Ontology IRI, so it finds no IOF file; ``production_files`` below also
  indexes owl:versionIRI. Cached third-party copies (``cache/``, e.g. BFO) are
  never loaded, as in profile_ontologies.py.
* Ownership. ``src.ontology.owner`` is namespace based. IOF entities are owned by
  the module directory of the production file that defines them (declares a type
  and gives an rdfs:label), as in ``profile_ontologies.file_owner_map``; entities
  defined in no production file fall back to their namespace. The ``construct``
  namespace (declared but never defined in production) is external.

``file_ownership`` installs this owner into the modules that imported ``owner`` by
name (src.ontology, src.ablate, src.candidates, src.registry, src.offline_eval)
for the duration of a with-block, so deletion, candidate ranking, registries and
the ANALOGICAL evaluation run unchanged with IOF lobes.
"""

from contextlib import contextmanager
import os
from pathlib import Path
import re

from profile_ontologies import file_owner_map, lobe_of


ABOUT = "AboutIOFProd.rdf"
EXTERNAL_LOBES = {"construct"}
PATCHED_MODULES = ("src.ontology", "src.ablate", "src.candidates", "src.registry", "src.offline_eval")


def ontology_index(root):
    """{ontology IRI or version IRI (with trailing slash): file} for every RDF/XML file outside cache/."""
    index = {}
    for path in sorted(Path(root).rglob("*.rdf")):
        relative = path.relative_to(root).parts
        if relative[0] in ("cache", ".git"):
            continue
        head = path.read_text(encoding="utf-8", errors="ignore")[:30000]
        found = re.search(r'<owl:Ontology rdf:about="([^"]+)"', head)
        if not found:
            continue
        iris = [found.group(1)] + re.findall(r'<owl:versionIRI rdf:resource="([^"]+)"', head)
        for iri in iris:
            index[iri.rstrip("/") + "/"] = str(path)
    return index


def production_files(root, about=ABOUT):
    """Files reachable from the About file via owl:imports (About/Metadata files themselves excluded)."""
    index = ontology_index(root)
    pending, seen, files = [str(Path(root) / about)], set(), set()
    while pending:
        path = pending.pop()
        if path in seen:
            continue
        seen.add(path)
        text = Path(path).read_text(encoding="utf-8", errors="ignore")
        for iri in re.findall(r'owl:imports rdf:resource="([^"]+)"', text):
            target = index.get(iri.rstrip("/") + "/")
            if target:
                pending.append(target)
        if not os.path.basename(path).startswith(("About", "Metadata")):
            files.add(path)
    return sorted(files)


class FileOwner:
    """owner(iri, ontology) with IOF file-based lobes; other ontologies keep the frozen owner."""

    def __init__(self, files, root, frozen_owner):
        self.lobes = {str(entity): module for entity, module in file_owner_map(files, str(root)).items()}
        self.frozen_owner = frozen_owner

    def iof_lobe(self, iri):
        lobe = self.lobes.get(str(iri)) or lobe_of(iri, "IOF")
        return "external" if lobe is None or lobe in EXTERNAL_LOBES else lobe

    def __call__(self, iri, ontology="SAREF"):
        return self.iof_lobe(iri) if ontology == "IOF" else self.frozen_owner(iri, ontology)


@contextmanager
def file_ownership(files, root):
    """Use IOF file-based ownership in the frozen modules inside the block; restored afterwards."""
    import importlib
    modules = [importlib.import_module(name) for name in PATCHED_MODULES]
    originals = [module.owner for module in modules]
    frozen = importlib.import_module("src.ontology").owner
    if isinstance(frozen, FileOwner):
        frozen = frozen.frozen_owner
    owner = FileOwner(files, root, frozen)
    for module in modules:
        module.owner = owner
    try:
        yield owner
    finally:
        for module, original in zip(modules, originals):
            module.owner = original


_INSTALLED = []


def install(files, root):
    """Permanent variant of file_ownership for worker processes (never restored). The manager is
    kept alive: a collected generator would run its finally block and restore the frozen owner."""
    manager = file_ownership(files, root)
    owner = manager.__enter__()
    _INSTALLED.append(manager)
    return owner


def retag_english(graph):
    """IOF tags English literals as en-US; the frozen question generator (src.questions.is_english)
    accepts only "en" or no tag. Retag every en-* literal as "en" in place; returns the count."""
    from rdflib import Literal
    changed = [(s, p, o) for s, p, o in graph if isinstance(o, Literal) and o.language
               and o.language.lower().startswith("en-")]
    for s, p, o in changed:
        graph.remove((s, p, o))
        graph.add((s, p, Literal(str(o), lang="en")))
    return len(changed)
