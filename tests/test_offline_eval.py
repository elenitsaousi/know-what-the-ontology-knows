import csv
import json
from pathlib import Path
import tempfile
import unittest

from src.candidates import FIELDS, rank_candidates
from src.offline_eval import (FROZEN, ancestors_in, confidence_bins, criteria, evaluate_root, input_files,
                              lobe_majority, paired_bootstrap, random_parent, select)
from src.ontology import load_ontology
from src.registry import export_registry
from src.evaluate import registry_records


ONTOLOGY = '''
    @prefix saref: <https://saref.etsi.org/core/> .
    @prefix s4agri: <https://saref.etsi.org/saref4agri/> .
    @prefix owl: <http://www.w3.org/2002/07/owl#> .
    @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
    saref:Device a owl:Class ; rdfs:label "Device"@en .
    saref:Sensor a owl:Class ; rdfs:label "Sensor"@en ; rdfs:subClassOf saref:Device .
    s4agri:Thermometer a owl:Class ; rdfs:label "Thermometer"@en ; rdfs:subClassOf saref:Sensor .
    s4agri:Hygrometer a owl:Class ; rdfs:label "Hygrometer"@en ; rdfs:subClassOf saref:Sensor .
    s4agri:Barometer a owl:Class ; rdfs:label "Barometer"@en ; rdfs:subClassOf saref:Sensor .
    s4agri:Pluviometer a owl:Class ; rdfs:label "Pluviometer"@en ; rdfs:subClassOf saref:Sensor .
    s4agri:Soil a owl:Class ; rdfs:label "Soil"@en .
'''
CORE, AGRI = "https://saref.etsi.org/core/", "https://saref.etsi.org/saref4agri/"


def row(confidence, correct, baseline_correct=False, ontology="SAREF"):
    scored = lambda ok: {"prediction": "x", "correct_direct": ok, "correct_ancestor": ok}
    return {"ontology": ontology, "lobe": "L", "root": f"r{confidence}{correct}",
            "analogical": {**scored(correct), "confidence": confidence},
            "baselines": {name: scored(baseline_correct) for name in ("lobe_majority", "nearest_k1", "random_parent")}}


class OfflineEvalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        root = cls.root = Path(cls.directory.name)
        (root / "saref").mkdir()
        (root / "saref" / "mini.ttl").write_text(ONTOLOGY, encoding="utf-8")
        loaded = load_ontology([root / "saref"])
        cls.original = root / "registry-mini"
        export_registry(loaded, cls.original, fast=True)
        cls.candidates = root / "candidates.csv"
        with cls.candidates.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rank_candidates(loaded))
        cls.source = {"name": "mini", "ontology": "SAREF", "root": str(root / "saref"),
                      "candidates": str(cls.candidates), "original_registry": str(cls.original)}

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def test_frozen_settings(self):
        self.assertEqual(FROZEN, {"k": 3, "threshold": 0.0})

    def test_selection_excludes_pilot_classes_and_parentless_roots(self):
        roots, dropped = select([self.source], {AGRI + "Barometer"}, log=lambda line: None)
        kept = {item["root"] for item in roots}
        self.assertIn(AGRI + "Pluviometer", kept)
        self.assertNotIn(AGRI + "Barometer", kept)          # excluded class
        self.assertNotIn(CORE + "Sensor", kept)             # its subtree contains Barometer
        reasons = {item["root"]: item["reason"] for item in dropped}
        self.assertEqual(reasons[AGRI + "Soil"], "no named direct superclass in the original registry")
        self.assertEqual(reasons[AGRI + "Barometer"], "subtree contains a pilot or held-out class")

    def test_one_root_end_to_end(self):
        item = {"ontology": "SAREF", "lobe": "SAREF4AGRI", "root": AGRI + "Pluviometer", "label": "Pluviometer",
                "subtree_size": 1}
        result = evaluate_root(item, self.source)
        self.assertEqual(result["gold_direct"], [CORE + "Sensor"])
        analogical = result["analogical"]
        self.assertEqual((analogical["prediction"], analogical["correct_direct"], analogical["confidence"]),
                         (CORE + "Sensor", True, 1.0))
        self.assertEqual({n["iri"] for n in analogical["neighbours"]},
                         {AGRI + "Thermometer", AGRI + "Hygrometer", AGRI + "Barometer"})
        self.assertTrue(result["baselines"]["nearest_k1"]["correct_direct"])
        self.assertEqual(result["baselines"]["lobe_majority"]["prediction"], CORE + "Sensor")

    def test_baselines_and_ancestors(self):
        records = registry_records(self.original)
        self.assertEqual(lobe_majority(records, "SAREF4AGRI", "SAREF"), CORE + "Sensor")
        self.assertIsNone(random_parent(records, "SAREF4AGRI", "SAREF", "x"))   # no agri class has children
        self.assertEqual(random_parent(records, "CORE", "SAREF", "x"), random_parent(records, "CORE", "SAREF", "x"))
        self.assertEqual(ancestors_in(records, AGRI + "Thermometer"), {CORE + "Sensor", CORE + "Device"})

    def test_bins_merge_until_thirty(self):
        # 20 / 40 / 10: the 10 merges into the 40 (its only neighbour), then the 20 into the 50.
        rows = [row(1 / 3, i < 5) for i in range(20)] + [row(2 / 3, i < 20) for i in range(40)] + \
               [row(1.0, i < 9) for i in range(10)]
        self.assertEqual([item["n"] for item in confidence_bins(rows)], [70])
        # 35 / 40 / 10: only the 10 merges, into the 40.
        rows = [row(1 / 3, i < 5) for i in range(35)] + [row(2 / 3, i < 20) for i in range(40)] + \
               [row(1.0, i < 9) for i in range(10)]
        bins = confidence_bins(rows)
        self.assertEqual([item["n"] for item in bins], [35, 50])
        self.assertEqual((round(bins[1]["min_confidence"], 3), bins[1]["max_confidence"]), (0.667, 1.0))
        self.assertAlmostEqual(bins[1]["precision"], 29 / 50)

    def test_criteria_and_paired_bootstrap(self):
        good = [row(1 / 3, i < 15, baseline_correct=i < 5) for i in range(40)] + \
               [row(1.0, i < 35, baseline_correct=i < 10) for i in range(40)]
        outcome = criteria(good)
        self.assertTrue(outcome["i_beats_baselines"]["passed"])
        self.assertTrue(outcome["ii_monotone_bins"]["passed"])
        self.assertEqual(outcome["verdict"], "positive")
        test = paired_bootstrap(good, "analogical", "nearest_k1", samples=500)
        self.assertGreater(test["ci_low"], 0)
        reversed_bins = [row(1 / 3, i < 35) for i in range(40)] + [row(1.0, i < 15) for i in range(40)]
        self.assertEqual(criteria(reversed_bins)["verdict"], "negative result")
        too_few = [row(1.0, True, baseline_correct=False) for _ in range(10)]
        self.assertFalse(criteria(too_few)["ii_monotone_bins"]["testable"])
        self.assertEqual(criteria(too_few)["verdict"], "negative result")

    def test_fibo_production_files_of_one_domain(self):
        fibo = self.root / "fibo"
        for path, iri, imports in [
            ("AboutFIBOProd.rdf", "https://spec.edmcouncil.org/fibo/ontology/AboutFIBOProd/", ["LOAN/A/", "FND/B/"]),
            ("LOAN/A.rdf", "https://spec.edmcouncil.org/fibo/ontology/LOAN/A/", []),
            ("LOAN/Dev.rdf", "https://spec.edmcouncil.org/fibo/ontology/LOAN/Dev/", []),
            ("FND/B.rdf", "https://spec.edmcouncil.org/fibo/ontology/FND/B/", [])]:
            target = fibo / path
            target.parent.mkdir(parents=True, exist_ok=True)
            body = "".join(f'<owl:imports rdf:resource="https://spec.edmcouncil.org/fibo/ontology/{i}"/>' for i in imports)
            target.write_text(f'<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" '
                              f'xmlns:owl="http://www.w3.org/2002/07/owl#"><owl:Ontology rdf:about="{iri}">{body}'
                              f'</owl:Ontology></rdf:RDF>', encoding="utf-8")
        files = input_files({"ontology": "FIBO", "root": str(fibo), "domain": "LOAN"})
        self.assertEqual([Path(f).name for f in files], ["A.rdf"])  # production and in LOAN; not Dev, not FND


if __name__ == "__main__":
    unittest.main()
