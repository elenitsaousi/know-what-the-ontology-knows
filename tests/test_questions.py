import argparse
import csv
import json
from pathlib import Path
import tempfile
import unittest

from rdflib import Graph

from src.ablate import ablate_graph
from src.benchmark import ablation_name, build_benchmark, candidate_problems
from src.candidates import FIELDS, rank_candidates
from src.ontology import load_ontology
from src.questions import build_questions, check_provenance, question_specs, validate_paraphrase
from src.registry import build_registry, export_registry


ONTOLOGY = '''
    @prefix saref: <https://saref.etsi.org/core/> .
    @prefix s4agri: <https://saref.etsi.org/saref4agri/> .
    @prefix s4auto: <https://saref.etsi.org/saref4auto/> .
    @prefix owl: <http://www.w3.org/2002/07/owl#> .
    @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
    saref:Sensor a owl:Class ; rdfs:label "Sensor"@en .
    s4agri:Pluviometer a owl:Class ; rdfs:label "Pluviometer"@en ;
        rdfs:comment "A sensor that measures the rain fall."@en ;
        rdfs:subClassOf saref:Sensor .
    s4agri:Soil a owl:Class ; rdfs:label "Soil"@en ;
        rdfs:comment "Upper layer of the earth in which plants grow."@en .
    s4agri:WeightSensor a owl:Class ; rdfs:label "Weight sensor"@en ;
        rdfs:comment "A sensor that measures weight."@en ;
        rdfs:subClassOf saref:Sensor .
    s4auto:LidarSensor a owl:Class ; rdfs:label "Lidar sensor"@en ;
        rdfs:comment "A sensor that uses laser light."@en ;
        rdfs:subClassOf saref:Sensor .
'''
PLUVIOMETER = "https://saref.etsi.org/saref4agri/Pluviometer"
SENSOR = "https://saref.etsi.org/core/Sensor"


def registry(graph):
    index = {record["iri"]: record for records in build_registry(graph).values() for record in records}
    return {"path": "memory", "manifest_sha256": "none", "index": index}


def fixture():
    graph = Graph().parse(data=ONTOLOGY, format="turtle")
    reduced, _, audit = ablate_graph(graph, PLUVIOMETER)
    return registry(graph), registry(reduced), audit


class QuestionTests(unittest.TestCase):
    def test_targets_unsupported_with_gold_from_triples(self):
        original, reduced, audit = fixture()
        rows = build_questions(original, reduced, audit)
        targets = {row["template"]: row for row in rows if row["role"] == "unsupported_target"}
        self.assertEqual(set(targets), {"class_existence", "definition", "direct_superclass"})
        for row in targets.values():
            self.assertEqual(row["entity_iris"], [PLUVIOMETER])
            self.assertEqual({k: v["supported"] for k, v in row["support"].items()},
                             {"original": True, "reduced": False})
            self.assertEqual(row["selection"]["rule"], "deleted_class")
        existence = targets["class_existence"]
        self.assertEqual(existence["question"], 'Does SAREF define a class called "Pluviometer"?')
        self.assertEqual(existence["gold_answer_by_snapshot"], {"original": "yes", "reduced": "no"})
        self.assertEqual(existence["gold_triples"][0]["object"]["value"], "http://www.w3.org/2002/07/owl#Class")
        superclass = targets["direct_superclass"]
        self.assertEqual(superclass["gold_answer"], "Sensor")
        self.assertEqual(superclass["gold_answer_by_snapshot"], {"original": "Sensor", "reduced": None})
        self.assertEqual(superclass["gold_triples"][0]["object"]["value"], SENSOR)
        self.assertFalse(superclass["guessable_from_name"])
        self.assertTrue(all(row["split_group"] == PLUVIOMETER for row in rows))
        self.assertTrue(all(row["review_status"] == "unreviewed" and row["wording"] == "template" for row in rows))
        # IDs depend only on template and entity, so they are stable across runs and models.
        self.assertEqual([row["id"] for row in rows], [row["id"] for row in build_questions(original, reduced, audit)])

    def test_controls_are_neighbours_about_one_per_target_question(self):
        original, reduced, audit = fixture()
        rows = build_questions(original, reduced, audit)
        targets = [row for row in rows if row["role"] == "unsupported_target"]
        controls = [row for row in rows if row["role"] == "supported_control"]
        self.assertEqual(len(controls), len(targets))
        self.assertEqual({row["entity_label"] for row in controls}, {"Weight sensor"})
        selection = controls[0]["selection"]
        self.assertEqual((selection["rule"], selection["shared_superclasses"], selection["target_classes"]),
                         ("sibling_same_lobe", [SENSOR], [PLUVIOMETER]))
        self.assertTrue(all(row["gold_answer_by_snapshot"]["reduced"] == row["gold_answer"] for row in controls))
        weight = next(row for row in controls if row["template"] == "direct_superclass")
        self.assertTrue(weight["guessable_from_name"])

        # Explicit class count: siblings in the same lobe, then other lobes, then the same lobe.
        rows = build_questions(original, reduced, audit, controls=3)
        order = []
        for row in rows:
            if row["role"] == "supported_control" and (row["entity_label"], row["selection"]["rule"]) not in order:
                order.append((row["entity_label"], row["selection"]["rule"]))
        self.assertEqual(order, [("Weight sensor", "sibling_same_lobe"), ("Lidar sensor", "sibling_other_lobe"),
                                 ("Soil", "same_lobe")])

    def test_rejected_paraphrase_falls_back_to_template(self):
        original, reduced, audit = fixture()
        candidates = {"definition": "What does SAREF say Pluviometer means?",
                      "direct_superclass": "In SAREF, is Pluviometer a kind of Sensor?"}

        def fake(spec, ontology):
            return {"candidate": candidates.get(spec["template"], spec["question"])}

        rows = {row["template"]: row for row in build_questions(original, reduced, audit, controls=0, paraphraser=fake)}
        self.assertEqual(rows["definition"]["wording"], "paraphrase")
        self.assertEqual(rows["direct_superclass"]["question"], rows["direct_superclass"]["question_template"])
        self.assertIn("reveals the answer", rows["direct_superclass"]["paraphrase"]["rejection_reasons"])

    def test_validator(self):
        original, _, _ = fixture()
        specs = {spec["template"]: spec for spec in
                 question_specs(original["index"][PLUVIOMETER], original["index"], "SAREF", set())}
        definition, superclass = specs["definition"], specs["direct_superclass"]
        self.assertEqual(validate_paraphrase("What is the definition of Pluviometer in SAREF?", definition), [])
        self.assertEqual(validate_paraphrase("In SAREF, what is Pluviometer a subclass of?", superclass), [])
        self.assertEqual(validate_paraphrase("Is there a class named Pluviometer in SAREF?", specs["class_existence"]), [])
        self.assertIn("reveals part of the definition",
                      validate_paraphrase("In SAREF, is a Pluviometer a sensor that measures the rain?", definition))
        self.assertIn("asks for subclasses instead of the superclass",
                      validate_paraphrase("What is the direct subclass of 'Pluviometer' in SAREF?", superclass))
        self.assertIn("entity term changed or missing",
                      validate_paraphrase("In SAREF, what is a rain gauge a subclass of?", superclass))
        self.assertIn("ontology or lobe name missing",
                      validate_paraphrase("What is Pluviometer a subclass of?", superclass))
        self.assertIn("not a single question", validate_paraphrase("Pluviometer in SAREF.", definition))

    def test_provenance_mismatch_is_refused(self):
        original = {"manifest": {"sources": [{"sha256": "a"}]}}
        reduced = {"manifest": {"sources": [{"sha256": "b"}]}}
        ablation = {"source": {"sources": [{"sha256": "c"}]}, "reduced_path": "missing.ttl"}
        with self.assertRaisesRegex(ValueError, "Original registry"):
            check_provenance(original, reduced, ablation)


class BenchmarkTests(unittest.TestCase):
    def test_ablation_name_and_candidate_checks(self):
        self.assertEqual(ablation_name(PLUVIOMETER), "agri-without-pluviometer")
        self.assertEqual(ablation_name("https://saref.etsi.org/core/Sensor"), "core-without-sensor")
        row = {"subtree_size": "1", "collateral_subjects": "0", "residual_identifier": "0", "residual_phrase": "0"}
        self.assertEqual(candidate_problems(row), [])
        self.assertEqual(candidate_problems({**row, "residual_phrase": "2"}),
                         ["residual mentions identifier/phrase 0/2"])
        self.assertEqual(candidate_problems(None), ["not in the candidates file"])

    def test_batch_skips_unclean_roots_reuses_snapshots_and_merges(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "data" / "mini"
            source.mkdir(parents=True)
            (source / "mini.ttl").write_text(ONTOLOGY, encoding="utf-8")
            loaded = load_ontology([source])
            candidates = root / "candidates.csv"
            with candidates.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerows(rank_candidates(loaded))
            export_registry(loaded, root / "results" / "registry-mini", fast=True)
            roots = root / "roots.txt"
            roots.write_text(f"# pilot\n{PLUVIOMETER}\n{SENSOR}\nhttps://saref.etsi.org/saref4agri/Missing\n",
                             encoding="utf-8")
            arguments = argparse.Namespace(
                input=[source], candidates=candidates, roots=roots,
                original_registry=root / "results" / "registry-mini",
                output=root / "results" / "benchmark-mini.template.jsonl", ontology="SAREF", recursive=False,
                seed=0, ablated=root / "data" / "ablated", results=root / "results")
            log = []
            rows, meta = build_benchmark(arguments, log.append)

            self.assertEqual([item["root"] for item in meta["rejected_roots"]],
                             [SENSOR, "https://saref.etsi.org/saref4agri/Missing"])
            self.assertIn("subtree size 4 (need 1)", meta["rejected_roots"][0]["problems"])
            self.assertEqual(sorted(path.name for path in (root / "data" / "ablated").iterdir()),
                             ["agri-without-pluviometer.manifest.json", "agri-without-pluviometer.removed.ttl",
                              "agri-without-pluviometer.ttl"])
            self.assertTrue(all(row["split_group"] == PLUVIOMETER for row in rows))
            written = [json.loads(line) for line in arguments.output.read_text(encoding="utf-8").splitlines()]
            self.assertEqual([row["id"] for row in written], [row["id"] for row in rows])
            self.assertEqual(meta["counts"]["unsupported_target"], 3)
            self.assertEqual(meta["counts"]["supported_control"], 3)

            # Never overwrites; a second run reuses the snapshot and registry.
            with self.assertRaises(FileExistsError):
                build_benchmark(arguments, log.append)
            arguments.output = root / "results" / "benchmark-mini-2.template.jsonl"
            log.clear()
            build_benchmark(arguments, log.append)
            self.assertTrue(any("snapshot exists" in line for line in log))
            self.assertTrue(any("registry exists" in line for line in log))


if __name__ == "__main__":
    unittest.main()
