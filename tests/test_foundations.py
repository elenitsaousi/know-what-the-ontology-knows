import tempfile
from pathlib import Path
import unittest

from rdflib import BNode, Graph, OWL, RDF, RDFS, URIRef
from rdflib.compare import isomorphic

from src.ablate import ablate_graph, class_subtree, export_ablation, split_camel
from src.candidates import rank_candidates
from src.ontology import graph_digest, load_ontology, owner
from src.registry import build_registry


class LoaderTests(unittest.TestCase):
    def test_load_records_versions_and_never_fetches_imports(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "core.ttl"
            path.write_text('''
                @prefix owl: <http://www.w3.org/2002/07/owl#> .
                <https://saref.etsi.org/core/> a owl:Ontology ;
                    owl:versionIRI <https://saref.etsi.org/core/v4.1.1/> ;
                    owl:imports <https://invalid.example/missing/> .
            ''', encoding="utf-8")
            loaded = load_ontology([path])
            self.assertEqual(loaded.unresolved_imports, ["https://invalid.example/missing/"])
            self.assertEqual(loaded.sources[0]["version_iris"], ["https://saref.etsi.org/core/v4.1.1/"])
            self.assertEqual(len(loaded.sources[0]["sha256"]), 64)

    def test_invalid_inputs_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                load_ontology([directory])
            path = Path(directory) / "broken.ttl"
            path.write_text("not turtle", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Cannot parse"):
                load_ontology([path])

    def test_digest_ignores_blank_node_ids(self):
        first = Graph().parse(data="<urn:entity> <urn:relation> _:first .", format="turtle")
        second = Graph().parse(data="<urn:entity> <urn:relation> _:second .", format="turtle")
        self.assertEqual(graph_digest(first), graph_digest(second))

    def test_namespace_ownership(self):
        self.assertEqual(owner("https://saref.etsi.org/core/Device"), "CORE")
        self.assertEqual(owner("https://saref.etsi.org/saref4wear/Wearer"), "SAREF4WEAR")
        self.assertEqual(owner("http://schema.org/Person"), "external")


class RegistryTests(unittest.TestCase):
    def test_implicit_individuals_punning_and_nested_evidence(self):
        graph = Graph().parse(data='''
            @prefix saref: <https://saref.etsi.org/core/> .
            @prefix owl: <http://www.w3.org/2002/07/owl#> .
            @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
            saref:Property a owl:Class .
            saref:Temperature a saref:Property ; rdfs:label "Temperature"@en .
            saref:Device a owl:Class, saref:Property ;
                rdfs:label "Device"@en, "Appareil"@fr ;
                rdfs:comment "A physical device."@en ;
                rdfs:subClassOf [ a owl:Class ; owl:intersectionOf (
                    saref:Property [ a owl:Restriction ; owl:onProperty saref:observes ;
                        owl:someValuesFrom saref:Temperature ] ) ] .
            <http://schema.org/Person> a owl:Class .
        ''', format="turtle")
        registry = build_registry(graph)
        records = {record["iri"]: record for record in registry["CORE"]}
        temperature = records["https://saref.etsi.org/core/Temperature"]
        device = records["https://saref.etsi.org/core/Device"]
        self.assertEqual(temperature["kinds"], ["individual"])
        self.assertEqual(device["kinds"], ["class", "individual"])
        self.assertEqual(len(device["labels"]), 2)
        self.assertEqual(device["definitions"][0]["value"], "A physical device.")
        self.assertTrue(device["expression_triples"])
        self.assertNotIn("external", registry)
        self.assertIn("external", build_registry(graph, include_external=True))
        round_trip = Graph().parse(data=graph.serialize(format="turtle"), format="turtle")
        self.assertEqual(registry, build_registry(round_trip))


class AblationTests(unittest.TestCase):
    def make_graph(self):
        return Graph().parse(data='''
            @prefix saref: <https://saref.etsi.org/core/> .
            @prefix s4wear: <https://saref.etsi.org/saref4wear/> .
            @prefix owl: <http://www.w3.org/2002/07/owl#> .
            @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
            saref: a owl:Ontology ; owl:imports <https://invalid.example/source/> .
            saref:Device a owl:Class ; rdfs:subClassOf saref:FeatureOfInterest .
            saref:Sensor a owl:Class ; rdfs:subClassOf saref:Device .
            s4wear:WearableDevice a owl:Class ; rdfs:subClassOf saref:Device .
            saref:FeatureOfInterest a owl:Class .
            saref:Safe a owl:Class ; rdfs:label "Safe"@en ;
                rdfs:subClassOf _:shared .
            saref:Device rdfs:subClassOf _:shared .
            _:shared a owl:Restriction ; owl:onProperty saref:relates ;
                owl:someValuesFrom saref:FeatureOfInterest .
            saref:Unsafe a owl:Class ; rdfs:subClassOf [ a owl:Class ;
                owl:unionOf (saref:Device saref:FeatureOfInterest) ] .
            saref:deviceInstance a saref:Sensor .
            saref:property a owl:ObjectProperty ; rdfs:range saref:Sensor .
            [] a owl:AllDisjointClasses ; owl:members (saref:Safe saref:FeatureOfInterest) .
            [] a owl:Axiom ; owl:annotatedSource saref:Safe ;
                owl:annotatedProperty rdfs:subClassOf ; owl:annotatedTarget saref:Device .
        ''', format="turtle")

    def test_removes_cross_lobe_descendants_and_all_references(self):
        original = self.make_graph()
        reduced, removed, audit = ablate_graph(original, "https://saref.etsi.org/core/Device")
        selected = {URIRef(iri) for iri in audit["removed_class_iris"]}
        self.assertEqual(audit["removed_class_count"], 3)
        self.assertFalse(any(term in selected for triple in reduced for term in triple))
        self.assertFalse(list(reduced.objects(None, OWL.imports)))
        self.assertFalse(audit["unanswerability_certified"])
        self.assertEqual(len(original), len(reduced) + len(removed))
        self.assertEqual(set(original), set(reduced) | set(removed))
        self.assertTrue(isomorphic(reduced, Graph().parse(data=reduced.serialize(format="turtle"), format="turtle")))

    def test_preserves_shared_expressions_and_unrelated_anonymous_axioms(self):
        original = self.make_graph()
        reduced, _, _ = ablate_graph(original, "https://saref.etsi.org/core/Device")
        safe = URIRef("https://saref.etsi.org/core/Safe")
        shared = next(original.objects(safe, RDFS.subClassOf))
        self.assertEqual(set(original.triples((shared, None, None))), set(reduced.triples((shared, None, None))))
        self.assertTrue(list(reduced.subjects(RDF.type, OWL.AllDisjointClasses)))
        self.assertFalse(list(reduced.subjects(RDF.type, OWL.Axiom)))
        unsafe = URIRef("https://saref.etsi.org/core/Unsafe")
        self.assertFalse(list(reduced.objects(unsafe, RDFS.subClassOf)))

    def test_cleans_orphans_and_handles_subclass_cycles(self):
        graph = self.make_graph()
        device = URIRef("https://saref.etsi.org/core/Device")
        sensor = URIRef("https://saref.etsi.org/core/Sensor")
        graph.add((device, RDFS.subClassOf, sensor))
        orphan = BNode()
        graph.add((device, RDFS.subClassOf, orphan))
        graph.add((orphan, OWL.someValuesFrom, URIRef("urn:Unrelated")))
        reduced, _, _ = ablate_graph(graph, device)
        self.assertFalse(list(reduced.triples((orphan, None, None))))
        self.assertEqual(len(class_subtree(graph, device)), 3)

    def test_invalidates_expressions_using_deleted_iris_as_predicates(self):
        graph = self.make_graph()
        anonymous = BNode()
        safe = URIRef("https://saref.etsi.org/core/Safe")
        device = URIRef("https://saref.etsi.org/core/Device")
        graph.add((safe, RDFS.subClassOf, anonymous))
        graph.add((anonymous, device, URIRef("urn:Value")))
        graph.add((anonymous, RDF.type, OWL.Class))
        reduced, _, _ = ablate_graph(graph, device)
        self.assertNotIn((safe, RDFS.subClassOf, anonymous), reduced)
        self.assertFalse(list(reduced.triples((anonymous, None, None))))

    def test_rejects_missing_roots_and_external_descendants(self):
        graph = self.make_graph()
        with self.assertRaises(ValueError):
            class_subtree(graph, "https://saref.etsi.org/core/Missing")
        graph.add((URIRef("urn:External"), RDFS.subClassOf, URIRef("https://saref.etsi.org/core/Device")))
        with self.assertRaisesRegex(ValueError, "external class"):
            class_subtree(graph, "https://saref.etsi.org/core/Device")

    def test_audited_export_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.ttl"
            source.write_text(self.make_graph().serialize(format="turtle"), encoding="utf-8")
            loaded = load_ontology([source])
            output = Path(directory) / "reduced.ttl"
            audit = export_ablation(loaded, "https://saref.etsi.org/core/Device", output)
            self.assertTrue(audit["round_trip_validated"])
            self.assertTrue(output.with_suffix(".manifest.json").exists())
            self.assertTrue(output.with_suffix(".removed.ttl").exists())
            with self.assertRaises(FileExistsError):
                export_ablation(loaded, "https://saref.etsi.org/core/Device", output)


LEAKY = '''
    @prefix saref: <https://saref.etsi.org/core/> .
    @prefix owl: <http://www.w3.org/2002/07/owl#> .
    @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
    @prefix skos: <http://www.w3.org/2004/02/skos/core#> .
    saref: a owl:Ontology ; skos:historyNote "Reworded definition of saref:Sensor."@en .
    saref:Device a owl:Class ; rdfs:comment "Examples are a temperature sensor and a meter."@en .
    saref:Sensor a owl:Class ; rdfs:label "Sensor"@en ; rdfs:subClassOf saref:Device .
    saref:HealthSensor a owl:Class ; rdfs:subClassOf saref:Sensor .
    saref:Function a owl:Class ; rdfs:comment "A function, e.g. of a health sensor."@en .
    saref:Meter a owl:Class ; rdfs:subClassOf saref:Device ; rdfs:comment "Measures things."@en .
    saref:observes a owl:ObjectProperty ;
        rdfs:domain [ a owl:Class ; owl:unionOf (saref:Sensor saref:Function) ] .
'''


class ValidityAuditTests(unittest.TestCase):
    def test_camel_case_split(self):
        self.assertEqual(split_camel("HealthSensor"), "health sensor")
        self.assertEqual(split_camel("Sensor"), "sensor")

    def test_reports_residual_textual_mentions(self):
        graph = Graph().parse(data=LEAKY, format="turtle")
        _, _, audit = ablate_graph(graph, "https://saref.etsi.org/core/Sensor")
        mentions = audit["residual_textual_mentions"]
        sensor = mentions["https://saref.etsi.org/core/Sensor"]
        subjects = {record["subject"] for record in sensor}
        self.assertIn("https://saref.etsi.org/core/Device", subjects)   # "temperature sensor"
        self.assertIn("https://saref.etsi.org/core/", subjects)          # changelog
        self.assertTrue(any(record["in_ontology_header"] for record in sensor))
        health = mentions["https://saref.etsi.org/core/HealthSensor"]
        self.assertEqual({record["subject"] for record in health}, {"https://saref.etsi.org/core/Function"})
        self.assertEqual(audit["residual_summary"]["in_ontology_header"], 1)
        self.assertNotIn("https://saref.etsi.org/core/Meter", subjects)  # unrelated text untouched
        strengths = {record["subject"]: record["strength"] for record in sensor}
        self.assertEqual(strengths["https://saref.etsi.org/core/"], "identifier")  # "saref:Sensor"
        self.assertEqual(strengths["https://saref.etsi.org/core/Device"], "word")  # "temperature sensor"
        self.assertEqual(health[0]["strength"], "phrase")                          # "health sensor"

    def test_reports_collateral_lost_predicates(self):
        graph = Graph().parse(data=LEAKY, format="turtle")
        _, _, audit = ablate_graph(graph, "https://saref.etsi.org/core/Sensor")
        lost = audit["collateral"]["lost_predicates"]
        self.assertEqual(lost["https://saref.etsi.org/core/observes"],
                         ["http://www.w3.org/2000/01/rdf-schema#domain"])
        self.assertEqual(audit["removed_class_lobes"], {"CORE": 2})

    def test_max_classes_guard_and_fast_export(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.ttl"
            source.write_text(LEAKY, encoding="utf-8")
            loaded = load_ontology([source])
            with self.assertRaisesRegex(ValueError, "limit 2"):
                export_ablation(loaded, "https://saref.etsi.org/core/Device", Path(directory) / "big.ttl",
                                max_classes=2)
            audit = export_ablation(loaded, "https://saref.etsi.org/core/Sensor", Path(directory) / "fast.ttl",
                                    fast=True)
            self.assertTrue(audit["fast_mode"])
            self.assertIsNone(audit["reduced_graph_digest"])
            self.assertIsNone(audit["source"]["graph_digest"])
            reduced = Graph().parse(Path(directory) / "fast.ttl")
            self.assertFalse(list(reduced.triples((URIRef("https://saref.etsi.org/core/Sensor"), None, None))))

    def test_directory_load_skips_removed_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / "a.ttl").write_text(LEAKY, encoding="utf-8")
            (folder / "a.removed.ttl").write_text("<urn:x> <urn:y> <urn:z> .", encoding="utf-8")
            loaded = load_ontology([folder])
            self.assertEqual(len(loaded.sources), 1)

    def test_candidates_prefer_clean_small_roots(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.ttl"
            source.write_text(LEAKY, encoding="utf-8")
            rows = rank_candidates(load_ontology([source]), max_classes=2)
            roots = [row["root"] for row in rows]
            self.assertNotIn("https://saref.etsi.org/core/Device", roots)  # subtree too large
            by_root = {row["root"]: row for row in rows}
            # "a meter" survives in Device's comment, so Meter is a leaky target.
            self.assertEqual(by_root["https://saref.etsi.org/core/Meter"]["residual_literals"], 1)
            self.assertEqual(by_root["https://saref.etsi.org/core/Meter"]["residual_word"], 1)
            # The best root has no identifier/phrase leaks and no collateral damage.
            self.assertEqual((rows[0]["residual_identifier"], rows[0]["residual_phrase"],
                              rows[0]["collateral_subjects"]), (0, 0, 0))
            self.assertEqual(rows, sorted(rows, key=lambda row: row["score"]))


class MultiOntologyTests(unittest.TestCase):
    def test_fibo_and_iof_ownership(self):
        self.assertEqual(owner("https://spec.edmcouncil.org/fibo/ontology/SEC/Debt/Bonds/Bond", "FIBO"), "SEC")
        self.assertEqual(owner("http://purl.obolibrary.org/obo/BFO_0000001", "IOF"), "external")
        with self.assertRaises(ValueError):
            owner("https://example.org/x", "UNKNOWN")

    def test_recursive_directory_loading(self):
        with tempfile.TemporaryDirectory() as directory:
            nested = Path(directory) / "LOAN" / "LoansGeneral"
            nested.mkdir(parents=True)
            (nested / "Loans.ttl").write_text(LEAKY, encoding="utf-8")
            with self.assertRaises(ValueError):
                load_ontology([Path(directory) / "LOAN"], "FIBO")
            self.assertEqual(len(load_ontology([Path(directory) / "LOAN"], "FIBO", recursive=True).sources), 1)

    def test_loads_rdf_xml(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "module.rdf"
            path.write_text(Graph().parse(data=LEAKY, format="turtle").serialize(format="xml"), encoding="utf-8")
            loaded = load_ontology([path], "FIBO")
            self.assertEqual(loaded.ontology, "FIBO")
            self.assertGreater(len(loaded.graph), 10)


if __name__ == "__main__":
    unittest.main()