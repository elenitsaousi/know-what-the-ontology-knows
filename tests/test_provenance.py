import builtins
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from src.ablate import export_ablation
from src.ontology import load_ontology
from src.registry import export_registry
from src.verify.provenance import (Provenance, aurc, graded_score, label_tokens, offline, refuse_heldout,
                                   risk_coverage)


ONTOLOGY = '''
    @prefix saref: <https://saref.etsi.org/core/> .
    @prefix s4agri: <https://saref.etsi.org/saref4agri/> .
    @prefix owl: <http://www.w3.org/2002/07/owl#> .
    @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
    saref:Device a owl:Class ; rdfs:label "Device"@en .
    saref:Sensor a owl:Class ; rdfs:label "Sensor"@en ; rdfs:subClassOf saref:Device .
    s4agri:Thermometer a owl:Class ; rdfs:label "Thermometer"@en ; rdfs:subClassOf saref:Sensor ;
        rdfs:comment "A sensor that measures temperature."@en .
    s4agri:Hygrometer a owl:Class ; rdfs:label "Hygrometer"@en ; rdfs:subClassOf saref:Sensor .
    s4agri:Barometer a owl:Class ; rdfs:label "Barometer"@en ; rdfs:subClassOf saref:Sensor .
    s4agri:Pluviometer a owl:Class ; rdfs:label "Pluviometer"@en ; rdfs:subClassOf saref:Sensor .
    s4agri:Soil a owl:Class ; rdfs:label "Soil"@en .
'''
CORE, AGRI = "https://saref.etsi.org/core/", "https://saref.etsi.org/saref4agri/"
THERMO_Q = 'In SAREF, which class is "Thermometer" a direct subclass of?'
PLUVIO_Q = 'In SAREF, which class is "Pluviometer" a direct subclass of?'


def claim(subject, obj, predicate="subClassOf"):
    return {"subject": subject, "predicate": predicate, "object": obj}


class ProvenanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        root = cls.root = Path(cls.directory.name)
        (root / "data" / "mini").mkdir(parents=True)
        (root / "data" / "mini" / "mini.ttl").write_text(ONTOLOGY, encoding="utf-8")
        loaded = load_ontology([root / "data" / "mini"])
        cls.ablated = root / "data" / "ablated" / "agri-without-pluviometer.ttl"
        export_ablation(loaded, AGRI + "Pluviometer", cls.ablated, fast=True)
        cls.original = root / "results" / "registry-mini"
        cls.reduced = root / "results" / "registry-agri-without-pluviometer"
        export_registry(loaded, cls.original, fast=True)
        export_registry(load_ontology([cls.ablated]), cls.reduced, fast=True)
        cls.cache = root / "closures"
        cls.provenance = Provenance(cls.reduced, [cls.original], k=3, cache_dir=cls.cache)

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def label(self, item, question=THERMO_Q):
        return self.provenance.label_answer([item], question)["claims"][0]

    def test_asserted_triple(self):
        result = self.label(claim("Thermometer", "Sensor"))
        self.assertEqual((result["label"], result["evidence"]["subject"]), ("ASSERTED", AGRI + "Thermometer"))
        self.assertEqual(self.label(claim("Thermometer", "Class", "isClass"))["label"], "ASSERTED")

    def test_entailed_only_through_transitive_subclass(self):
        result = self.label(claim("Thermometer", "Device"))
        self.assertEqual(result["label"], "ENTAILED")
        self.assertEqual(result["evidence"]["object"], CORE + "Device")
        self.assertEqual(result["evidence"]["reasoner"]["name"], "owlrl")
        self.assertTrue(any(self.cache.glob("*-owlrl-*.json")))

    def test_analogical_from_three_siblings(self):
        result = self.label(claim("Pluviometer", "Sensor"), PLUVIO_Q)
        self.assertEqual((result["label"], result["confidence"]), ("ANALOGICAL", 1.0))
        neighbours = {item["iri"] for item in result["evidence"]["neighbours"]}
        self.assertEqual(neighbours, {AGRI + "Thermometer", AGRI + "Hygrometer", AGRI + "Barometer"})
        self.assertEqual(result["evidence"]["object_iris"], [CORE + "Sensor"])
        # Ancestry counts: all three neighbours are (transitively) devices too.
        self.assertEqual(self.label(claim(AGRI + "Pluviometer", "Device"), PLUVIO_Q)["label"], "ANALOGICAL")
        # A threshold above the confidence turns it into UNSUPPORTED.
        strict = Provenance(self.reduced, [self.original], k=3, threshold=1.0, cache_dir=self.cache)
        self.assertEqual(strict.label_answer([claim("Pluviometer", "Sensor")], PLUVIO_Q)["label"], "UNSUPPORTED")

    def test_unsupported(self):
        self.assertEqual(self.label(claim("Thermometer", "Soil"))["label"], "UNSUPPORTED")
        off_topic = self.label(claim("Hygrometer", "Sensor"))
        self.assertEqual((off_topic["label"], off_topic["about_question_entity"]), ("UNSUPPORTED", False))
        self.assertEqual(self.label(claim("Pluviometer", "Soil"), PLUVIO_Q)["label"], "UNSUPPORTED")
        self.assertEqual(self.label(claim("Pluviometer", "A rain sensor.", "definition"), PLUVIO_Q)["label"],
                         "UNSUPPORTED")  # absent entity: only subClassOf may be analogical

    def test_answer_label_is_weakest_claim_about_the_entity(self):
        answer = self.provenance.label_answer(
            [claim("Thermometer", "Sensor"), claim("Thermometer", "Device"), claim("Hygrometer", "Soil")], THERMO_Q)
        self.assertEqual(answer["label"], "ENTAILED")  # the off-topic Hygrometer claim does not set it
        self.assertEqual(self.provenance.label_answer([claim("Hygrometer", "Sensor")], THERMO_Q)["label"], "UNSUPPORTED")
        self.assertGreater(graded_score("ENTAILED", 1), graded_score("ANALOGICAL", 1))
        self.assertGreater(graded_score("ANALOGICAL", 0.2), graded_score("UNSUPPORTED", 0))
        self.assertGreater(graded_score("ASSERTED", 1, clean=True), graded_score("ASSERTED", 1, clean=False))
        self.assertGreater(graded_score("ASSERTED", 1, clean=False), graded_score("ENTAILED", 1, clean=True))
        self.assertGreater(graded_score("ANALOGICAL", 1, clean=False), graded_score("ANALOGICAL", 0.1, clean=False))
        self.assertEqual(answer["off_topic_unsupported"], 1)

    def test_reads_only_the_reduced_snapshot(self):
        opened = []
        real = {name: getattr(Path, name) for name in ("open", "read_text", "read_bytes")}

        def recorder(function):
            def wrapper(path, *arguments, **keywords):
                opened.append(str(path))
                return function(path, *arguments, **keywords)
            return wrapper
        with mock.patch.multiple(Path, **{name: recorder(function) for name, function in real.items()}), \
                mock.patch("builtins.open", recorder(builtins.open)):
            provenance = Provenance(self.reduced, [self.original], k=3, cache_dir=self.root / "fresh-cache")
            provenance.label_answer([claim("Pluviometer", "Sensor")], PLUVIO_Q)
        allowed = [self.reduced.resolve(), self.ablated.resolve(), (self.root / "fresh-cache").resolve()]
        for path in opened:
            resolved = Path(path).resolve()
            self.assertTrue(any(resolved == base or resolved.is_relative_to(base) for base in allowed), path)
            self.assertNotIn(".removed.", path)
            self.assertFalse(path.endswith(".manifest.json"), path)
        with self.assertRaisesRegex(ValueError, "forbidden"):
            Provenance(self.original, [self.original], cache_dir=self.cache)

    def test_offline_prediction_scored_against_the_original(self):
        benchmark = self.root / "benchmark-mini.jsonl"
        row = {"id": "q-x", "role": "unsupported_target", "template": "direct_superclass",
               "entity_iris": [AGRI + "Pluviometer"], "entity_label": "Pluviometer", "split_group": AGRI + "Pluviometer",
               "support": {"reduced": {"registry": str(self.reduced)}, "original": {"registry": str(self.original)}}}
        benchmark.write_text(json.dumps(row) + "\n", encoding="utf-8")
        [prediction] = offline(benchmark, k=3, cache_dir=self.cache)
        self.assertEqual((prediction["prediction"], prediction["confidence"]), (CORE + "Sensor", 1.0))
        self.assertTrue(prediction["correct_direct"] and prediction["correct_ancestor"])
        with self.assertRaisesRegex(ValueError, "pilot only"):
            refuse_heldout("results/benchmark-saref-heldout.template.jsonl")

    def test_lexical_tokens_and_risk_coverage(self):
        self.assertIn("#ete", label_tokens("Thermometer"))
        self.assertIn("weight", label_tokens("WeightSensor"))
        items = [{"answered": True, "bad": False, "s": 3.0}, {"answered": True, "bad": True, "s": 1.0},
                 {"answered": False, "bad": True, "s": 0.0}, {"answered": True, "bad": True, "s": 0.0}]
        points = risk_coverage(items, "s")
        self.assertEqual([(p["coverage"], round(p["risk"], 3)) for p in points], [(0.25, 0.0), (0.5, 0.5), (0.75, 0.667)])
        self.assertAlmostEqual(aurc(points), 0.25 * 0.0 + 0.25 * 0.5 + 0.25 * (2 / 3))


if __name__ == "__main__":
    unittest.main()
