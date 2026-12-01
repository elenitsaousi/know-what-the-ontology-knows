import tempfile
from pathlib import Path
import unittest

from rdflib import Graph

import profile_ontologies
import src.ablate as ablate
import src.registry as registry
from src.iof import file_ownership, production_files
from src.ontology import load_ontology, owner


BASE = "https://spec.industrialontologies.org/ontology"
CONSTRUCT = f"{BASE}/construct/"
HEADER = '''<?xml version="1.0"?>
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
    xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#" xmlns:owl="http://www.w3.org/2002/07/owl#">
'''


def ontology(about, version, imports=(), body=""):
    lines = [HEADER, f'<owl:Ontology rdf:about="{about}">']
    lines += [f'<owl:imports rdf:resource="{iri}"/>' for iri in imports]
    lines += [f'<owl:versionIRI rdf:resource="{version}"/>', "</owl:Ontology>", body, "</rdf:RDF>"]
    return "\n".join(lines)


def cls(name, label=None, parent=None):
    parts = [f'<owl:Class rdf:about="{CONSTRUCT}{name}">']
    if label:
        parts.append(f"<rdfs:label>{label}</rdfs:label>")
    if parent:
        parts.append(f'<rdfs:subClassOf rdf:resource="{CONSTRUCT}{parent}"/>')
    return "\n".join(parts + ["</owl:Class>"])


def iof_release(root):
    """Two modules in one namespace, imported by version IRI, plus a cached BFO that must not load."""
    root = Path(root)
    for folder in ("core", "maint", "cache"):
        (root / folder).mkdir()
    (root / "AboutIOFProd.rdf").write_text(ontology(
        f"{BASE}/AboutIOFProd/", f"{BASE}/202603/AboutIOFProd/",
        [f"{BASE}/202603/core/Core/", f"{BASE}/202603/maint/Maint/", f"{BASE}/202603/cache/bfo.rdf"]))
    (root / "core" / "Core.rdf").write_text(ontology(
        f"{BASE}/core/Core/", f"{BASE}/202603/core/Core/",
        body=cls("Process", "process") + cls("Undefined")))
    (root / "maint" / "Maint.rdf").write_text(ontology(
        f"{BASE}/maint/Maint/", f"{BASE}/202603/maint/Maint/", [f"{BASE}/202603/core/Core/"],
        body=cls("MaintenanceProcess", "maintenance process", "Process")
        + cls("Inspection", "inspection", "MaintenanceProcess")))
    (root / "cache" / "bfo.rdf").write_text(ontology(f"{BASE}/202603/cache/bfo.rdf", f"{BASE}/202603/cache/bfo.rdf"))
    return root


class IOFTests(unittest.TestCase):
    def test_production_files_resolve_version_iri_imports_and_skip_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            root = iof_release(directory)
            files = [Path(path).relative_to(root).as_posix() for path in production_files(root)]
            self.assertEqual(files, ["core/Core.rdf", "maint/Maint.rdf"])
            # the frozen resolver indexes only owl:Ontology IRIs, so it finds nothing here
            self.assertEqual(profile_ontologies.production_files(str(root), "AboutIOFProd.rdf"), [])

    def test_file_ownership_is_installed_and_restored(self):
        with tempfile.TemporaryDirectory() as directory:
            root = iof_release(directory)
            files = production_files(root)
            self.assertEqual(owner(f"{CONSTRUCT}Inspection", "IOF"), "construct")  # namespace: one lobe
            with file_ownership(files, root) as iof_owner:
                self.assertEqual(ablate.owner(f"{CONSTRUCT}Inspection", "IOF"), "maint")
                self.assertEqual(registry.owner(f"{CONSTRUCT}Process", "IOF"), "core")
                self.assertEqual(iof_owner(f"{CONSTRUCT}Undefined", "IOF"), "external")  # no defining file
                self.assertEqual(iof_owner("https://saref.etsi.org/core/Device", "SAREF"), "CORE")
            self.assertIs(ablate.owner, owner)
            self.assertIs(registry.owner, owner)

    def test_install_survives_garbage_collection(self):
        import gc
        import src.iof as iof
        with tempfile.TemporaryDirectory() as directory:
            root = iof_release(directory)
            try:
                iof.install(production_files(root), root)
                gc.collect()
                self.assertEqual(ablate.owner(f"{CONSTRUCT}Inspection", "IOF"), "maint")
            finally:
                while iof._INSTALLED:
                    iof._INSTALLED.pop().__exit__(None, None, None)
            self.assertIs(ablate.owner, owner)

    def test_retag_english(self):
        from rdflib import Literal, URIRef
        from src.iof import retag_english
        graph = Graph()
        subject = URIRef(f"{CONSTRUCT}Process")
        graph.add((subject, URIRef("urn:def"), Literal("a process", lang="en-US")))
        graph.add((subject, URIRef("urn:fr"), Literal("un processus", lang="fr")))
        self.assertEqual(retag_english(graph), 1)
        self.assertEqual({o.language for o in graph.objects(subject, None)}, {"en", "fr"})

    def test_registry_lobes_and_deletion_use_defining_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = iof_release(directory)
            files = production_files(root)
            loaded = load_ontology(files, "IOF")
            with file_ownership(files, root):
                lobes = registry.build_registry(loaded.graph, ontology="IOF", canonical=False)
                self.assertEqual(sorted(lobes), ["core", "maint"])
                self.assertEqual({record["iri"].rsplit("/", 1)[-1] for record in lobes["maint"]},
                                 {"MaintenanceProcess", "Inspection"})
                subtree = ablate.class_subtree(loaded.graph, f"{CONSTRUCT}MaintenanceProcess", "IOF")
                self.assertEqual(len(subtree), 2)
                reduced, _, audit = ablate.ablate_graph(loaded.graph, f"{CONSTRUCT}MaintenanceProcess", "IOF")
                self.assertEqual(audit["removed_class_lobes"], {"maint": 2})
                self.assertIsInstance(reduced, Graph)


if __name__ == "__main__":
    unittest.main()
